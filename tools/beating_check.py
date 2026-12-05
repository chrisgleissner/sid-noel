#!/usr/bin/env python3
"""Find near-unison beating between voice pairs in a SIDNOEL1 register stream (host only).

Two gated voices whose fundamentals are 3 to 60 cents apart (after reducing octave multiples) beat audibly. The
Region 7 lead sounded rough for this reason (docs/reviews/timbre-lab.md). Exact unisons (under 3 cents) do not beat.

Usage: python tools/beating_check.py IMAGE.reu [--from S --to S] [--min-frames 12] [--json OUT] [--max-seconds X]
Exit code 0 always, except 1 when --max-seconds is given and the total beating seconds exceed it.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys

import numpy as np
from decode_stream import PAL_FPS, decode, voice_series

NVOICES = 30
MIN_FREQ = 20.0 * 16777216.0 / 985248  # register value of 20 Hz; lower is inaudible (modulator voices)
MIN_CENTS = 3.0
MAX_CENTS = 60.0


def fmt_time(sec: float) -> str:
    return f"{int(sec // 60):02d}:{sec % 60:04.1f}"


def reduced_cents(fa, fb):
    """Pitch difference in cents with the nearest octave multiple removed (arrays of frequency registers)."""
    cents = 1200.0 * np.log2(fa / fb)
    return cents - np.round(cents / 1200.0) * 1200.0


def find_episodes(stream, first=0, last=None, min_frames=12, nvoices=NVOICES):
    """Episodes of near-unison beating. first/last are a frame range (last exclusive)."""
    last = stream.nframes if last is None else min(last, stream.nframes)
    series = {}
    for v in range(1, nvoices + 1):
        if (v - 1) // 3 * 25 + 24 >= stream.state.shape[1]:
            break
        s = voice_series(stream, v)
        freq = s["freq"][first:last]
        live = s["gate"][first:last] & (s["wave"][first:last] != 0) & (freq >= MIN_FREQ)
        if live.any():
            series[v] = (freq, live)
    episodes = []
    for a, b in itertools.combinations(sorted(series), 2):
        (fa, la), (fb, lb) = series[a], series[b]
        both = la & lb
        if not both.any():
            continue
        with np.errstate(divide="ignore", invalid="ignore"):
            d = reduced_cents(np.where(both, fa, 1), np.where(both, fb, 1))
        beat = both & (np.abs(d) >= MIN_CENTS) & (np.abs(d) <= MAX_CENTS)
        edges = np.diff(np.concatenate(([0], beat.view(np.int8), [0])))
        for s0, s1 in zip(np.nonzero(edges == 1)[0], np.nonzero(edges == -1)[0]):
            if s1 - s0 < min_frames:
                continue
            sl = slice(s0, s1)
            pa, pb = fa[sl], fb[sl]
            episodes.append(dict(
                start_s=float((first + s0) / PAL_FPS), start=fmt_time((first + s0) / PAL_FPS),
                frames=int(s1 - s0), seconds=float((s1 - s0) / PAL_FPS),
                voices=[a, b],
                midi=[float(np.median(69 + 12 * np.log2(p.astype(np.float64) * 985248 / 16777216.0 / 440.0))) for p in (pa, pb)],
                median_cents=float(np.median(d[sl])),
                vibrato=bool(pa.min() != pa.max() or pb.min() != pb.max())))
    episodes.sort(key=lambda e: e["start_s"])
    return episodes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("reu")
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=None)
    ap.add_argument("--min-frames", type=int, default=12)
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--max-seconds", type=float)
    a = ap.parse_args(argv)
    stream = decode(a.reu)
    first = int(a.t0 * PAL_FPS)
    last = None if a.t1 is None else int(a.t1 * PAL_FPS)
    eps = find_episodes(stream, first, last, a.min_frames)
    total = sum(e["seconds"] for e in eps)
    print(f"{len(eps)} beating episodes, {total:.1f} s total (>= {a.min_frames} frames, "
          f"{MIN_CENTS:g}-{MAX_CENTS:g} cents)")
    for e in sorted(eps, key=lambda e: -e["frames"])[:20]:
        print(f"{e['start']}  {e['seconds']:5.2f}s  v{e['voices'][0]}/v{e['voices'][1]}  "
              f"midi {e['midi'][0]:.1f}/{e['midi'][1]:.1f}  {e['median_cents']:+.1f} cents  "
              f"{'vibrato' if e['vibrato'] else 'static'}")
    if a.json_out:
        with open(a.json_out, "w") as fh:
            json.dump(dict(episodes=eps, total_seconds=total), fh, indent=1)
    return 1 if a.max_seconds is not None and total > a.max_seconds else 0


if __name__ == "__main__":
    sys.exit(main())
