#!/usr/bin/env python3
"""Repair the rare UDP packet losses of a uPic capture so its timeline is complete.

The C64U stream occasionally loses a single UDP packet before it reaches the host (measured on
2026-12-03: socket drop counter 0 while the capture missed a packet). A lost video packet makes
its frame incomplete, and capture_video.py discards incomplete frames. A lost audio packet is
written as 192 zero samples. Both shift or interrupt the recording, so a selected cycle with a
loss cannot be exported as it is.

The repair follows c64stream: the timeline advances by the number of missing frames and the
last complete frame stays on screen. Each missing frame is an exact repeat of the frame before
it, with the same palette. Each zero-filled audio packet is replaced by a crossfade from the
audio before it to the audio after it, as c64stream conceals audio gaps.

A captured frame that the strict check reports as bad (`bad_frames`, listed in `first_bad`) is
treated like a lost frame: it is replaced by a repeat of the frame before it, with that frame's
palette. Release 1.0.2 needed this for two frames in which the player drew the picture one raster
line late from some row on (a black line, then the rest of the picture one line lower; counted by
the player's render_late). Palette-index images cannot be blended, so the repeat is the only
concealment. The check refuses a capture whose bad-frame list is truncated.

The positions of the missing frames come from the strict check of the original capture
(capture/upic_check.py --report check.json), whose fire replay gives the work counter of every
captured frame. The output is a new capture directory: frames are hard links (a repeated frame
links the previous file), palettes.npy holds one palette per output frame, check.json carries
the original alignment and the list of repeated frames, and report.json records every repair.
The repaired directory is not checked strictly again: a repeated frame is by design a step out
of the fire replay.
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

PACKET = 192            # stereo samples per audio packet


def missing_frames(alignment):
    """[(capture index of the next captured frame, count)] from the strict check alignment."""
    if alignment.get("offset") is None or alignment.get("mismatches", 1):
        raise ValueError("the strict check alignment is missing or has mismatches")
    return [(g["frame"], g["skipped"]) for g in alignment["gaps"]]


def bad_frames(check):
    """Sorted capture indexes of the frames the strict check reports as bad."""
    listed = sorted({int(b["frame"]) for b in check.get("first_bad", [])})
    if len(listed) != check.get("bad_frames", 0):
        raise ValueError(f"the check reports {check.get('bad_frames')} bad frames but lists {len(listed)}")
    return listed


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
    import upic_build as ub
    from upic_check import frame_palettes
    check = json.loads((src / "check.json").read_text())
    gaps = dict(missing_frames(check["alignment"]))
    bad = set(bad_frames(check))
    work = check["work_counters"]
    fire_count = len(np.load(scene / "fire.indices.npy", mmap_mode="r"))
    replay = ub.fire_sequence([tuple(j) if j else None for j in meta["jumps"]], fire_count, max(work) + 2,
                              start=meta.get("fire_start", 0))
    pals = frame_palettes(meta, work, replay)

    files = sorted((src / "frames").glob("*.png"))
    if len(files) != len(work):
        raise ValueError(f"{len(files)} frames but {len(work)} work counters")
    (dst / "frames").mkdir(parents=True)
    out, repeated, replaced, out_pals = 0, [], [], []
    for i, f in enumerate(files):
        for _ in range(gaps.get(i, 0)):
            if i == 0:
                raise ValueError("a frame is missing before the first captured frame")
            os.link(files[i - 1], dst / "frames" / f"{out:06d}.png")
            out_pals.append(pals[i - 1])
            repeated.append(dict(frame=out, repeats=out - 1))
            out += 1
        if i in bad:
            if out == 0:
                raise ValueError("the first captured frame is bad, there is no frame to repeat")
            os.link(dst / "frames" / f"{out - 1:06d}.png", dst / "frames" / f"{out:06d}.png")
            out_pals.append(out_pals[-1])
            replaced.append(dict(frame=out, capture_frame=i, work_counter=work[i], repeats=out - 1))
        else:
            os.link(f, dst / "frames" / f"{out:06d}.png")
            out_pals.append(pals[i])
        out += 1
    np.save(dst / "palettes.npy", np.asarray(out_pals, np.uint8))
    (dst / "check.json").write_text(json.dumps(dict(
        alignment=dict(offset=check["alignment"]["offset"], mismatches=0,
                       source=f"strict check of {src}"),
        repeated_frames=repeated, replaced_bad_frames=replaced), indent=2) + "\n")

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
        source=str(src), repeated_frames=repeated, replaced_bad_frames=replaced, concealed_audio_samples=zeros,
        original_video={k: video.get(k) for k in ("missing", "gaps", "incomplete", "complete", "line_order")},
        original_audio={k: audio.get(k) for k in ("missing", "gaps")})
    if len(zeros) != audio.get("missing", 0):
        raise ValueError(f"found {len(zeros)} zero audio packets, the capture reported {audio.get('missing')}")
    # Packets after a hole in a frame count as out of line order, so the losses also set line_order.
    video.update(missing=0, gaps=[], incomplete=0, complete=out, line_order=0)
    audio.update(missing=0, gaps=[])
    (dst / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return dict(frames=out, repeated=len(repeated), replaced=len(replaced), concealed_audio_packets=len(zeros))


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
