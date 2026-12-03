#!/usr/bin/env python3
"""Repair the rare UDP packet losses of a uPic capture so its timeline is complete.

The C64U stream occasionally loses a single UDP packet before it reaches the host (measured on
2026-12-03: socket drop counter 0 while the capture missed a packet). A lost video packet makes
its frame incomplete, and capture_video.py discards incomplete frames. A lost audio packet is
written as 192 zero samples. Both shift or interrupt the recording, so a selected cycle with a
loss cannot be exported as it is.

The repair uses the strict check report (capture/upic_check.py --report check.json), whose fire
replay alignment gives the work counter of every captured frame and the position of every missing
one:

  - each missing video frame is rebuilt from the frame before it, with the fire area replaced by
    the packaged fire frame the replay prescribes for its work counter. The static picture, the
    fire and (through the work counter) the palette are therefore exact; snow, candles and lamps
    hold their previous state for that one frame (20 ms);
  - each zero-filled audio packet is replaced by a crossfade from the audio before it to the
    audio after it.

The output is a new capture directory: captured frames are hard links, rebuilt frames are new
files, and report.json records every repair. Run the strict check on the output again.
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import wave

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art"))

ROW0 = 9
PACKET = 192            # stereo samples per audio packet


def missing_frames(alignment):
    """[(capture index of the next captured frame, count)] from the strict check alignment."""
    if alignment.get("offset") is None or alignment.get("mismatches", 1):
        raise ValueError("the strict check alignment is missing or has mismatches")
    return [(g["frame"], g["skipped"]) for g in alignment["gaps"]]


def rebuild_frame(previous, fire_frame, fire_mask, firebox):
    """Previous captured frame (indices, full height) with the fire area of the packaged frame."""
    bx0, fy0, bx1, fy1 = firebox
    out = previous.copy()
    pic = out[ROW0:ROW0 + 256]
    region = pic[fy0:fy1, bx0:bx1]
    region[fire_mask] = fire_frame[fire_mask]
    return out


def zero_packets(pcm):
    """Start sample of every packet-aligned block of PACKET stereo samples that is exactly zero."""
    n = len(pcm) // PACKET
    blocks = pcm[:n * PACKET].reshape(n, PACKET * pcm.shape[1])
    return [int(i) * PACKET for i in np.flatnonzero(~blocks.any(axis=1))]


def conceal(pcm, start):
    """Crossfade over a zero block: the preceding block fades out while the following fades in."""
    end = start + PACKET
    if start < PACKET or end + PACKET > len(pcm):
        raise ValueError(f"audio gap at sample {start} is too close to the edge to conceal")
    before = pcm[start - PACKET:start].astype(np.float64)
    after = pcm[end:end + PACKET].astype(np.float64)
    w = (np.arange(PACKET) + 0.5)[:, None] / PACKET
    pcm[start:end] = np.round(before * (1 - w) + after * w).astype(pcm.dtype)


def repair(src, dst, scene):
    meta = json.loads((scene / "scene.json").read_text())
    fire = np.load(scene / "fire.indices.npy")
    import upic_build as ub
    check = json.loads((src / "check.json").read_text())
    gaps = dict(missing_frames(check["alignment"]))
    work = check["work_counters"]
    replay = ub.fire_sequence([tuple(j) if j else None for j in meta["jumps"]], len(fire), 400000,
                              start=meta.get("fire_start", 0))
    bx0, fy0, bx1, fy1 = meta["firebox"]
    still = np.load(scene / "scene.indices.npy")
    mask = np.zeros_like(still, bool)
    for col, y, n in meta["fire_columns"]:
        mask[y:y + n, 2 * col:2 * col + 2] = True
    fire_mask = mask[fy0:fy1, bx0:bx1]

    files = sorted((src / "frames").glob("*.png"))
    if len(files) != len(work):
        raise ValueError(f"{len(files)} frames but {len(work)} work counters")
    (dst / "frames").mkdir(parents=True)
    out, rebuilt = 0, []
    for i, f in enumerate(files):
        for k in range(gaps.get(i, 0)):
            if i == 0:
                raise ValueError("a frame is missing before the first captured frame")
            w = work[i] - gaps[i] + k
            prev = Image.open(files[i - 1] if k == 0 else dst / "frames" / f"{out - 1:06d}.png")
            idx = rebuild_frame(np.array(prev), fire[replay[w]], fire_mask, meta["firebox"])
            img = Image.fromarray(idx, mode="P")
            img.putpalette(prev.getpalette())
            img.save(dst / "frames" / f"{out:06d}.png", optimize=False)
            rebuilt.append(dict(frame=out, work=int(w), fire=int(replay[w])))
            out += 1
        os.link(f, dst / "frames" / f"{out:06d}.png")
        out += 1

    with wave.open(str(src / "audio.wav")) as r:
        params = r.getparams()
        pcm = np.frombuffer(r.readframes(r.getnframes()), "<i2").reshape(-1, params.nchannels).copy()
    zeros = zero_packets(pcm)
    for start in zeros:
        conceal(pcm, start)
    with wave.open(str(dst / "audio.wav"), "wb") as w_:
        w_.setparams(params)
        w_.writeframes(pcm.tobytes())

    report = json.loads((src / "report.json").read_text())
    video, audio = report["video"], report["audio"]
    report["repair"] = dict(
        source=str(src), rebuilt_frames=rebuilt, concealed_audio_samples=zeros,
        original_video={k: video.get(k) for k in ("missing", "gaps", "incomplete", "complete", "line_order")},
        original_audio={k: audio.get(k) for k in ("missing", "gaps")})
    if len(zeros) != audio.get("missing", 0):
        raise ValueError(f"found {len(zeros)} zero audio packets, the capture reported {audio.get('missing')}")
    # Packets after a hole in a frame count as out of line order, so the losses also set line_order.
    video.update(missing=0, gaps=[], incomplete=0, complete=out, line_order=0)
    audio.update(missing=0, gaps=[])
    (dst / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return dict(frames=out, rebuilt=len(rebuilt), concealed_audio_packets=len(zeros))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path, help="capture directory with frames/, audio.wav, report.json, check.json")
    ap.add_argument("output", type=Path, help="new capture directory (must not exist)")
    ap.add_argument("--scene", type=Path, default=Path(__file__).resolve().parents[1] / "art/out/upic")
    args = ap.parse_args(argv)
    if args.output.exists():
        ap.error(f"{args.output} exists")
    try:
        print(json.dumps(repair(args.source, args.output, args.scene)))
    except ValueError as error:
        shutil.rmtree(args.output, ignore_errors=True)
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
