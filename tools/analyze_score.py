#!/usr/bin/env python3
"""Symbolic analysis of a SIDWave master score: note events per voice, clashes, activity per SID, ranges.

Usage: .venv/bin/python tools/analyze_score.py build/master.yaml [--clashes N] [--section NAME]
Kit tokens and follower/unison/echo voices are ignored. Times are in beats from the start of the cycle.
"""
import argparse
import collections
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrange import midi, name  # noqa: E402

NOTE = re.compile(r"^/?([A-G][#b]?-?\d)!?(?:@\S+)?$")


def bar_beats(meter):
    if isinstance(meter, int):
        return meter
    n, d = str(meter if not isinstance(meter, dict) else meter["sig"]).split("/")
    return int(n) * 4 / int(d)


def silent_instruments(doc):
    """Instruments that never sound (ring or sync modulators whose every wavetable step has no waveform) or whose
    pitch does not follow the written note (unpitched drums)."""
    out = set()
    for key, ins in (doc.get("instruments") or {}).items():
        wt = ins.get("wavetable")
        steps = wt.get("steps", []) if isinstance(wt, dict) else (wt or [])
        if steps and all(st.get("wave") == "none" for st in steps):
            out.add(key)
        elif unpitched(ins, steps):
            out.add(key)
    return out


def unpitched(ins, steps):
    """A drum whose sound ignores the written note: noise without a wavetable, or a wavetable whose every step is
    noise or sets an absolute pitch (music/regions/r01_embers.py brushes, kick, snare). Its written note is only a
    trigger, so it takes no part in the harmony checks."""
    if not steps:
        return str(ins.get("waveform", "")) == "noise"
    def fixed(st):
        n = st.get("note")
        return st.get("wave") == "noise" or (n is not None and str(n)[:1] not in "+-")
    return all(fixed(st) for st in steps)


def events(doc):
    voices = {v["id"]: v for v in doc["voices"]}
    mute = silent_instruments(doc)
    out = []  # (start, end, midi, voice, section)
    t0 = 0.0
    for sec in doc["timeline"]:
        bb = bar_beats(sec.get("meter", doc.get("meter", 4)))
        length = sec["bars"] * bb
        for layer, pname in sec.get("layers", {}).items():
            if layer.startswith("u"):
                continue    # sampler voice (music/digi.py): no SID notes
            vid = int(layer[1:])
            pat = voices[vid]["patterns"][pname]
            step = pat.get("length", 1)
            if not isinstance(pat["groove"], str):
                continue  # chord-arpeggio grooves: chord tones of the written progression
            toks = pat["groove"].replace("(", " ").replace(")", " ").split()
            pos, cur = 0.0, None
            while pos < length - 1e-9:
                for tok in toks:
                    if pos >= length - 1e-9:
                        break
                    if tok == "~":
                        if cur:
                            cur[1] = min(pos + step, length) + t0
                    elif tok in ("-", "."):
                        cur = None
                    else:
                        m = NOTE.match(tok)
                        ins = tok.split("@", 1)[1] if "@" in tok else voices[vid].get("instrument")
                        if m and ins in mute:
                            cur = None          # a silent modulator: not heard, not counted
                        elif m:
                            cur = [t0 + pos, t0 + min(pos + step, length), midi(m.group(1)), vid, sec.get("section", "?")]
                            out.append(cur)
                        else:
                            cur = None
                    pos += step
        t0 += length
    return out, t0


def find_clashes(ev, names, max_examples=0):
    """Minor-second/ninth overlaps of at least half a beat. `ev` must be sorted.

    Returns (Counter of voice-name pairs, list of example descriptions)."""
    clashes = collections.Counter()
    examples = []
    active = []
    for e in ev:
        active = [a for a in active if a[1] > e[0] + 1e-9]
        for a in active:
            iv = abs(a[2] - e[2])
            if iv % 12 == 1 and min(a[1], e[1]) - e[0] >= 0.5:
                key = tuple(sorted((names[a[3]], names[e[3]])))
                clashes[key] += 1
                if len(examples) < max_examples:
                    examples.append(f"beat {e[0]:.1f} {e[4]}: {names[a[3]]} {name(a[2])} vs {names[e[3]]} {name(e[2])}")
        active.append(e)
    return clashes, examples


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("score")
    ap.add_argument("--clashes", type=int, default=15)
    args = ap.parse_args()
    doc = yaml.safe_load(open(args.score))
    ev, total = events(doc)
    names = {v["id"]: v.get("name", str(v["id"])) for v in doc["voices"]}
    ev.sort()
    clashes, examples = find_clashes(ev, names, args.clashes)
    print(f"total {total:.0f} beats, {len(ev)} notes")
    print("clash pairs:", clashes.most_common(12))
    print("\n".join(examples))
    # activity per SID
    sid_busy = collections.defaultdict(float)
    for s, t, m, v, _ in ev:
        sid_busy[(v - 1) // 3 + 1] += t - s
    print("SID sounding beats (sum over voices):", {k: round(v) for k, v in sorted(sid_busy.items())})


if __name__ == "__main__":
    main()
