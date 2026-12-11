#!/usr/bin/env python3
"""Hardware calibration scene: reference SID tones and reference sampler samples in one silent stream.

  .venv/bin/python tools/digi_calibrate.py --music build/cycle.reu --out build/calibrate   (builds the scene; slow)
  .venv/bin/python tools/digi_calibrate.py --music build/cycle.reu --out build/calibrate --stream-only

Timeline: every segment is SEG_ON frames of sound followed by SEG_OFF frames of silence, starting at FIRST.
- SID segments: one voice (voice 1) of UltiSID 1 (stream SID index 0, $D400), UltiSID 2 (index 4, $D420) and the first
  socket SID (index 8, $D440): $18 = 15, filter off, attack 0, sustain 15, 440 Hz (PAL), triangle, sawtooth and pulse
  50 %. Only the SID being measured sounds.
- Sampler segments: full-scale sine (exact peak 127 or 32767) and square waves of 440 Hz at the playback rate of
  divider 280, 8 and 16 bit, at sampler volume 63, 32 and 16, pan 0, 4, 8, 12 and 15, on voices 0 and 3.
Writes OUT/segments.json (what plays when), music.reu, digi.json, the bank files and, unless --stream-only, the
scene image and PRG inputs (scene.reu, scene_tables.s). tools/calibrate_levels.py measures a capture against segments.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "music")]
import digi as D  # noqa: E402
import digi_merge  # noqa: E402
import digi_scene  # noqa: E402

SEG_ON, SEG_OFF, FIRST = 100, 35, 450      # frames of sound, of silence, and of leading silence (the capture starts about 5.5 s,
                                           # 275 frames, after the stream: every segment must start after that)
SECONDS = 2.0
SID_FREQ = round(440 * 2 ** 24 / 985248)   # PAL
SIDS = {"ultisid1": 0, "ultisid2": 4, "socket1": 8}
WAVES = {"triangle": 0x10, "sawtooth": 0x20, "pulse": 0x40}
DIVIDER = 280


def _sine(bits):
    r = D.rate(DIVIDER, bits)
    return lambda: np.sin(2 * np.pi * 440.0 * np.arange(int(SECONDS * r)) / r)


def _square(bits):
    f = _sine(bits)
    return lambda: np.where(f() >= 0, 1.0, -1.0)


def library():
    """The reference samples. gain 1.0: the PCM peak is exactly 127 (8 bit) or 32767 (16 bit)."""
    D.SYNTH.update({"cal_sine8": _sine(8), "cal_sine16": _sine(16), "cal_sq8": _square(8), "cal_sq16": _square(16)})
    return {n: D.Sample(None, bits=int(n[-2:]) if n.endswith("16") else 8, rate=D.rate(DIVIDER, 16 if n.endswith("16") else 8),
                        root=None, gain=1.0, synth=n)
            for n in ("cal_sine8", "cal_sine16", "cal_sq8", "cal_sq16")}


def plan():
    """[(kind, name, params)] in playing order."""
    out = [("idle", "idle-start", {})]
    for sid, idx in SIDS.items():
        for wave in WAVES:
            out.append(("sid", f"{sid}-{wave}", {"sid": sid, "index": idx, "wave": wave}))
    for bits in (8, 16):
        s = f"cal_sine{bits}"
        out.append(("sampler", f"{s}-v63-p8-voice0", {"sample": s, "vol": 63, "pan": 8, "voice": 0}))
        out.append(("sampler", f"{s}-v63-p8-voice3", {"sample": s, "vol": 63, "pan": 8, "voice": 3}))
        for vol in (32, 16):
            out.append(("sampler", f"{s}-v{vol}-p8-voice0", {"sample": s, "vol": vol, "pan": 8, "voice": 0}))
        for pan in (0, 4, 12, 15):
            out.append(("sampler", f"{s}-v63-p{pan}-voice0", {"sample": s, "vol": 63, "pan": pan, "voice": 0}))
    for s in ("cal_sq8", "cal_sq16"):
        out.append(("sampler", f"{s}-v63-p8-voice0", {"sample": s, "vol": 63, "pan": 8, "voice": 0}))
    return out


def segments():
    """The plan with frames: [{kind, name, frame, frames, ...params}] and the total frame count."""
    segs, frame = [], FIRST
    for kind, name, params in plan():
        segs.append({"kind": kind, "name": name, "frame": frame, "frames": SEG_ON, **params})
        frame += SEG_ON + SEG_OFF
    return segs, frame + 20


def sid_frames(segs, total):
    """SID writes per frame: a keyframe of all 250 registers, then a gate on and off per SID segment."""
    regs = [0] * 250
    for idx in SIDS.values():
        regs[idx * 25 + 24] = 15
    key = [(i, regs[i]) for i in range(250) if i % 25 not in (4, 11, 18)] + [(i, regs[i]) for i in range(250) if i % 25 in (4, 11, 18)]
    frames = [key] + [[] for _ in range(total - 1)]
    for sg in segs:
        if sg["kind"] != "sid":
            continue
        b = sg["index"] * 25
        wave = WAVES[sg["wave"]]
        frames[sg["frame"] - 1] += [(b + 0, SID_FREQ & 255), (b + 1, SID_FREQ >> 8), (b + 2, 0), (b + 3, 8), (b + 5, 0x00), (b + 6, 0xF0)]
        frames[sg["frame"]] += [(b + 4, wave | 1)]
        frames[sg["frame"] + sg["frames"]] += [(b + 4, wave)]
    return frames


def build_stream(template, segs, total):
    """A version 1 image of the template's header with the calibration SID frames."""
    header, offset, _, _ = digi_merge.read_image(template)
    stream = digi_merge.encode_stream(sid_frames(segs, total))
    h = bytearray(digi_merge.header_fields(stream, total, header))
    h[8] = 1
    return bytes(h) + bytes(template[256:offset]) + stream


def build(template, out, full=True):
    out.mkdir(parents=True, exist_ok=True)
    segs, total = segments()
    sched = D.Schedule(library())
    for sg in segs:
        if sg["kind"] == "sampler":
            sched.add(sg["frame"], sg["sample"], vol=sg["vol"], pan=sg["pan"], voice=sg["voice"])
    doc = D.emit_harness(out, "calibration", digi_scene._Piece(total), [0], sched)
    merged = digi_merge.merge(build_stream(Path(template).read_bytes(), segs, total), doc["events"])
    (out / "music.reu").write_bytes(merged)
    (out / "segments.json").write_text(json.dumps({"fps": digi_scene.FPS, "total": total, "seconds": SECONDS,
                                                   "sid_freq": SID_FREQ, "segments": segs}, indent=1) + "\n")
    if full:
        digi_scene.build_full_scene(out / "music.reu", out, total)
    return segs, total, doc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--music", type=Path, required=True, help="any rendered cycle image (its header is the template)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--stream-only", action="store_true")
    args = ap.parse_args(argv)
    segs, total, doc = build(args.music, args.out, full=not args.stream_only)
    print(json.dumps({"segments": len(segs), "frames": total, "seconds": round(total / digi_scene.FPS, 1), "hits": len(doc["hits"])}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
