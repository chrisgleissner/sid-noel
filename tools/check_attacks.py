#!/usr/bin/env python3
"""Harsh note starts in a rendered register stream.

A note start is harsh when the voice's attack is 0 (2 ms), its waveform at the gate rise is bright (sawtooth,
noise, or a pulse narrower than 0x500 of 4096), the voice is not routed through its SID's filter, and the SID's
master volume is at least 8. Such starts sounded like loud, distorted chirps on the UltiSIDs (2026-12-05); a
filtered or quiet voice, a triangle, a wider pulse or an attack of 1 or more is accepted.

Usage: .venv/bin/python tools/check_attacks.py build/cycle.reu [--score build/master.yaml]
Prints the findings per voice (count and the minutes in which they occur) and exits 1 when there are any.
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decode_stream import PAL_FPS, decode, voice_regs  # noqa: E402

NARROW = 0x500


def harsh_attacks(state: np.ndarray) -> list[tuple[int, int]]:
    """(voice, frame) of every harsh note start in a decoded register state (frames x 250)."""
    st = state.astype(int)
    out = []
    for v in range(1, 31):
        r = voice_regs(v)
        sid, ch = (v - 1) // 3, (v - 1) % 3
        ctl, ad = st[:, r["ctl"]], st[:, r["ad"]]
        pw = st[:, r["pwlo"]] | (st[:, r["pwhi"]] & 15) << 8
        routed = st[:, sid * 25 + 23] & (1 << ch)
        vol = st[:, sid * 25 + 24] & 15
        gate = ctl & 1
        for f in np.nonzero((gate[1:] == 1) & (gate[:-1] == 0))[0] + 1:
            w = ctl[f]
            narrow = bool(w & 0x40) and min(pw[f], 4096 - pw[f]) < NARROW
            bright = narrow or bool(w & 0x20) or bool(w & 0x80)
            if (ad[f] >> 4) == 0 and bright and not routed[f] and vol[f] >= 8:
                out.append((v, int(f)))
    return out


def voice_names(score: Path | None) -> dict:
    if not score or not score.exists():
        return {}
    return {int(a): b for a, b in re.findall(r"- id: (\d+)\n  name: (\S+)", score.read_text())}


def report(found, names) -> list[str]:
    per = collections.defaultdict(list)
    for v, f in found:
        per[v].append(int(f / PAL_FPS // 60))
    lines = []
    for v, mins in sorted(per.items(), key=lambda kv: -len(kv[1])):
        lines.append(f"v{v:2d} {names.get(v, '?'):10} {len(mins):5d} minutes {min(mins)}-{max(mins)}"
                     f" ({len(set(mins))} distinct)")
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("reu")
    ap.add_argument("--score", type=Path, default=Path("build/master.yaml"))
    a = ap.parse_args(argv)
    found = harsh_attacks(decode(a.reu).state)
    for line in report(found, voice_names(a.score)):
        print(line)
    print(f"{len(found)} harsh note starts")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
