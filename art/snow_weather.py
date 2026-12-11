#!/usr/bin/env python3
"""Derive the snow's mood table from the music: one value 0-15 per 1,024 engine frames (20.4 s) of the cycle.

The value is the music's energy at that point, from the emulation of one cycle (tools/preview.py output,
build/final102/full-cycle-reference.wav): loudness and onset activity (spectral flux in six bands), each ranked
over the cycle, averaged, and smoothed with a Gaussian of 75 s, so it follows sections, not phrases. The
engine indexes the table by frames_left >> 10 (frames left in the cycle), so entry b covers cycle frames
N - 1024 (b + 1) .. N - 1024 b. The snow uses it only as a small bias on the density target
(art/snow_model.py), so quiet, slow passages lean towards light snow and full ones towards heavier snow.
Writes art/out/upic/snow-mood.bin (one byte per 1,024 frames, 133 bytes) and a JSON summary.
"""

import argparse
import json
from pathlib import Path
import wave

import numpy as np
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[1]
FPS = 985248 / 19656
CYCLE_FRAMES = 137292                  # frames of build/cycle.reu (release 1.0.2, 2026-12-10)
BLOCK = 1024
OUT = ROOT / "art/out/upic/snow-mood.bin"


def features(path):
    """Per engine frame: loudness (dB) and spectral flux."""
    with wave.open(str(path)) as w:
        rate = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels())
    x = x.astype(np.float32).mean(axis=1) / 32768
    hop = rate / FPS
    n = int(len(x) / hop) - 1
    idx = (np.arange(n)[:, None] * hop + np.arange(int(hop))[None, :]).astype(int)
    f = x[idx]
    db = 10 * np.log10((f ** 2).mean(axis=1) + 1e-10)
    spec = np.abs(np.fft.rfft(f * np.hanning(f.shape[1]), axis=1))
    bands = np.stack([np.log(spec[:, b].sum(axis=1) + 1e-6) for b in np.array_split(np.arange(spec.shape[1]), 6)], 1)
    flux = np.concatenate([[0], np.clip(np.diff(bands, axis=0), 0, None).sum(axis=1)])
    return db, flux


def rank(v):
    return np.argsort(np.argsort(v)) / max(1, len(v) - 1)


def mood_table(db, flux, cycle=CYCLE_FRAMES, smooth_s=75.0):
    n = min(len(db), cycle)
    energy = (rank(db[:n]) + rank(flux[:n])) / 2
    energy = gaussian_filter1d(energy, smooth_s * FPS, mode="wrap")
    lo, hi = np.percentile(energy, [5, 95])
    energy = np.clip((energy - lo) / (hi - lo), 0, 1)
    table = []
    for b in range(cycle // BLOCK + 1):
        f1 = cycle - BLOCK * b
        f0 = max(0, f1 - BLOCK)
        table.append(int(round(15 * energy[f0:min(f1, n)].mean())) if f0 < n else table[-1])
    return bytes(table)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("reference", type=Path, nargs="?", default=ROOT / "build/final102/full-cycle-reference.wav")
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    table = mood_table(*features(args.reference))
    args.out.write_bytes(table)
    by_minute = [table[(CYCLE_FRAMES - int(m * 60 * FPS)) // BLOCK] for m in range(45)]
    args.out.with_suffix(".json").write_text(json.dumps(dict(entries=len(table), mood_by_minute=by_minute)) + "\n")
    print(json.dumps(dict(entries=len(table), mood_by_minute=by_minute)))


if __name__ == "__main__":
    main()
