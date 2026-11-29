#!/usr/bin/env python3
"""Per-SID RMS levels (dBFS of one SID's output) over time windows of a SIDNOEL1 stream, host reSIDfp.
Usage: .venv/bin/python tools/sid_levels.py build/ref.reu --start 100 --seconds 30 [--step 10]"""
import argparse
from datetime import timedelta
import numpy as np
from pyresidfp import SoundInterfaceDevice
from pyresidfp._pyresidfp import ChipModel
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from preview import frames, PAL_CLOCK, CYCLES_PER_FRAME, RATE

ap = argparse.ArgumentParser(); ap.add_argument("image"); ap.add_argument("--start", type=float, default=0)
ap.add_argument("--seconds", type=float, default=30); ap.add_argument("--step", type=float, default=10)
a = ap.parse_args()
d = open(a.image, "rb").read(); off = int.from_bytes(d[12:15], "little"); ln = int.from_bytes(d[15:18], "little")
fps = PAL_CLOCK / CYCLES_PER_FRAME; f0, f1 = int(a.start * fps), int((a.start + a.seconds) * fps); per = int(a.step * fps)
sids = [SoundInterfaceDevice(model=ChipModel.MOS8580, clock_frequency=PAL_CLOCK, sampling_frequency=RATE) for _ in range(10)]
acc = np.zeros(10); cnt = 0
td = timedelta(seconds=CYCLES_PER_FRAME / PAL_CLOCK)
for n, fr in enumerate(frames(d[off:off + ln])):
    if n >= f1: break
    for i, v in fr: sids[i // 25].write_register(i % 25, v)
    outs = [np.asarray(s.clock(td), dtype=np.float32) / 32768 for s in sids]
    if n < f0: continue
    acc += [np.mean(o ** 2) for o in outs]; cnt += 1
    if cnt == per:
        print(f"{n / fps - a.step:6.1f}s " + " ".join(f"s{k + 1}:{10 * np.log10(acc[k] / cnt + 1e-12):5.1f}" for k in range(10)))
        acc[:] = 0; cnt = 0
