#!/usr/bin/env python3
"""Host preview of a SIDNOEL1 register stream with ten reSIDfp instances (analysis only, never a release artifact).

Usage: .venv/bin/python tools/preview.py build/music.reu -o build/preview.wav [--start SEC] [--seconds SEC]
       [--model 8580|6581] [--solo 1,9] [--loop]

Pan follows the planned mixer: SIDs 1-4 (UltiSID 1) left 3, SIDs 5-8 (UltiSID 2) right 3, SIDs 9-10 centre.
Writes before --start are applied without rendering so the state is correct.
"""
import argparse, struct, sys, wave
from itertools import chain
import numpy as np
from pyresidfp import SoundInterfaceDevice
from pyresidfp._pyresidfp import ChipModel

PAL_CLOCK = 985248
CYCLES_PER_FRAME = 19656
RATE = 48000
# Ultimate pan steps: Left 5 .. Right 5; Left 3 approximated as gain (L, R)
PAN = {"L3": (1.0, 0.4), "R3": (0.4, 1.0), "C": (0.75, 0.75)}
SID_PAN = ["L3"] * 4 + ["R3"] * 4 + ["C", "C"]


def frames(stream):
    """Yield lists of (index, value) per frame; stops at 0xFE."""
    i, cur = 0, []
    while i < len(stream):
        b = stream[i]
        if b == 0xFE:
            return
        if b == 0xFF:
            yield cur
            cur = []
            i += 1
            continue
        cur.append((b, stream[i + 1]))
        i += 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("-o", "--out", default="build/preview.wav")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--seconds", type=float, default=60.0)
    ap.add_argument("--model", default="8580")
    ap.add_argument("--solo", default="")
    ap.add_argument("--loop", action="store_true", help="continue through the stream wrap")
    args = ap.parse_args()

    data = open(args.image, "rb").read()
    assert data[:8] == b"SIDNOEL1", "not a SIDNOEL1 image"
    nframes = data[9] | data[10] << 8 | data[11] << 16
    off = data[12] | data[13] << 8 | data[14] << 16
    length = data[15] | data[16] << 8 | data[17] << 16
    stream = data[off:off + length]
    fps = PAL_CLOCK / CYCLES_PER_FRAME
    f0, f1 = int(args.start * fps), int((args.start + args.seconds) * fps)
    solo = {int(x) - 1 for x in args.solo.split(",") if x}
    model = ChipModel.MOS8580 if args.model == "8580" else ChipModel.MOS6581
    sids = [SoundInterfaceDevice(model=model, clock_frequency=PAL_CLOCK, sampling_frequency=RATE) for _ in range(10)]
    left, right = [], []
    repeats = (f1 + nframes - 1) // nframes if args.loop and nframes else 1
    for n, fr in enumerate(chain.from_iterable(frames(stream) for _ in range(repeats))):
        if n >= f1:
            break
        for idx, val in fr:
            sids[idx // 25].write_register(idx % 25, val)
        if n < f0:
            # keep envelopes moving: clock without collecting
            for s in sids:
                s.clock(_td(CYCLES_PER_FRAME))
            continue
        L = R = None
        for k, s in enumerate(sids):
            out = np.asarray(s.clock(_td(CYCLES_PER_FRAME)), dtype=np.float32) / 32768.0
            if solo and k not in solo:
                continue
            gl, gr = PAN[SID_PAN[k]]
            L = out * gl if L is None else L[:len(out)] + out[:len(L)] * gl
            R = out * gr if R is None else R[:len(out)] + out[:len(R)] * gr
        left.append(L); right.append(R)
    L = np.concatenate(left); R = np.concatenate(right)
    peak = max(1e-9, float(np.max(np.abs(np.concatenate([L, R])))))
    gain = min(1.0, 0.89 / peak)
    st = (np.stack([L, R], axis=1) * gain * 32767).astype(np.int16)
    with wave.open(args.out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(st.tobytes())
    print(f"{args.out}: {len(L)/RATE:.1f} s, frames {f0}-{min(f1, n)} of {nframes}, peak {peak:.3f}, gain {gain:.2f}")


def _td(cycles):
    from datetime import timedelta
    return timedelta(seconds=cycles / PAL_CLOCK)


if __name__ == "__main__":
    main()
