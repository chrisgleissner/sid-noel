#!/usr/bin/env python3
"""Musical metrics of a SIDWave score (one region or the whole cycle), for comparing compositions.

Usage: .venv/bin/python tools/region_metrics.py build/region-04.yaml [more.yaml ...] [--json out.json]

Per score:
- minutes, mean and maximum number of sounding voices (scored voices; echo/unison copies excluded),
- chords: every beat is labelled with the best-matching chord (root and quality: triads, sevenths, sus4,
  dim7, aug) of the pitch classes sounding in it, weighted by duration; `distinct_chords` counts the labels that
  last at least one beat in total, `chord_changes_per_min` the label changes from beat to beat,
- share of time in which at least one voice plays a chord arpeggio (ARP entry or a looping wavetable with note
  offsets), pulse-width modulation (pulse wave with a moving pulse table), filter motion (a voice routed through
  a filter whose owner's table moves or whose section cutoff ramps), hard sync or ring modulation, vibrato,
- `share_sub_c2`: share of time with a note at or below C2 (65 Hz); `lowest_note`,
- `repeated_bar_share`: share of non-empty bars whose notes (voice, onset, pitch, length, instrument) equal an
  earlier bar of the same score.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_fidelity as R  # noqa: E402

QUALITIES = {
    "": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10),
    "m7b5": (0, 3, 6, 10), "dim7": (0, 3, 6, 9), "sus4": (0, 5, 7), "aug": (0, 4, 8), "6": (0, 4, 7, 9),
    "m6": (0, 3, 7, 9),
}
NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def label_chord(weights: np.ndarray, bass: int | None):
    """Best (root, quality) for a 12-element pitch-class weight vector; None when fewer than 3 classes sound."""
    if np.count_nonzero(weights > 1e-9) < 3:
        return None
    total = weights.sum()
    best, best_score = None, -1e9
    for root in range(12):
        for q, ivs in QUALITIES.items():
            pcs = [(root + i) % 12 for i in ivs]
            inside = sum(weights[p] for p in pcs)
            missing = sum(1 for p in pcs if weights[p] <= 1e-9)
            score = inside - 0.35 * (total - inside) - 0.4 * missing * total / len(pcs) - 0.02 * len(pcs) * total
            if bass is not None and bass == root:
                score += 0.15 * total
            if score > best_score:
                best, best_score = (root, q), score
    return best


def instrument_flags(inst: dict) -> set:
    flags = set()
    wave = str(inst.get("waveform", inst.get("wave", "pulse")))
    wt = inst.get("wavetable") or []
    if isinstance(wt, dict):
        wt = wt.get("steps", [])
    pt = inst.get("pulsetable")
    psteps = pt.get("steps", []) if isinstance(pt, dict) else (pt or [])
    if ("pulse" in wave or any(str(s.get("wave", "")) == "pulse" for s in wt)) and any("add" in s for s in psteps):
        flags.add("pwm")
    if any(s.get("sync") for s in wt):
        flags.add("sync")
    if any(s.get("ring") for s in wt):
        flags.add("ring")
    offs = {str(s.get("note")) for s in wt if str(s.get("note", "")).lstrip("+-").isdigit()}
    if len(offs) >= 2 and inst.get("loop") is not None:
        flags.add("arp")
    if inst.get("vibrato"):
        flags.add("vibrato")
    ft = inst.get("filtertable")
    fsteps = ft.get("steps", []) if isinstance(ft, dict) else (ft or [])
    if any("add" in s for s in fsteps):
        flags.add("filtermove")
    return flags


def sid_filters(doc):
    """sid index (0-based) -> (owner voice id, routed voice ids)."""
    ov = (doc.get("sids") or {}).get("overrides") or {}
    out = {}
    for k, s in ov.items():
        f = s.get("filter")
        if not f:
            continue
        i = int(k[3:]) - 1
        owner = int(str(f["owner"])[1:])
        out[i] = (owner, [3 * i + c for c in f.get("route", [])])
    return out


def metrics(doc: dict) -> dict:
    notes, sec, total, voices = R.expected_notes(doc)
    insts = doc.get("instruments", {})
    fpb = 60 / doc["tempo"] * R.PAL_FPS     # harmony is sampled in bins of one beat at the piece's base tempo
    n = int(round(total)) + 1
    followers = {v["id"] for v in doc["voices"] if "echo" in v or "unison" in v}
    drums = {v["id"] for v in doc["voices"] if v.get("role") == "drums"}
    kit = set((doc.get("kit") or {}).values())
    sounding = np.zeros(n, int)
    sub = np.zeros(n, bool)
    lowest = 999
    eff = {k: np.zeros(n, bool) for k in ("arp", "pwm", "filter", "syncring", "vibrato")}
    beats_total = int(np.ceil(total / fpb))
    pcw = np.zeros((beats_total + 1, 12))
    bass = [None] * (beats_total + 1)
    filters = sid_filters(doc)
    moving_owner = np.zeros((10, n), bool)
    # filter motion from the owner's tables and from section cutoff ramps
    for i, name, s0, s1, _b in sec:
        f = doc["timeline"][i].get("filter") or {}
        for sid, val in f.items():
            c = val.get("cutoff") if isinstance(val, dict) else None
            if isinstance(c, dict) and c.get("from") != c.get("to"):
                moving_owner[int(sid[3:]) - 1, int(s0):int(s1)] = True
    for vid, nl in notes.items():
        if vid in followers:
            continue
        for nt in nl:
            inst = insts.get(nt.inst) or {}
            if nt.inst in kit or (vid in drums and not (inst.get("adsr") or [0, 0, 0])[2]):
                continue                    # percussion (a sustained pedal on a drum voice still counts)
            a, b = int(round(nt.start)), min(int(round(nt.end)), n)
            if b <= a:
                continue
            fl = instrument_flags(inst)
            sounding[a:b] += 1
            if min(nt.pitches) <= 36:
                sub[a:b] = True
            lowest = min(lowest, min(nt.pitches))
            if nt.arp or "arp" in fl:
                eff["arp"][a:b] = True
            if "pwm" in fl:
                eff["pwm"][a:b] = True
            if fl & {"sync", "ring"}:
                eff["syncring"][a:b] = True
            if "vibrato" in fl:
                eff["vibrato"][a:b] = True
            sid = (vid - 1) // 3
            if sid in filters:
                owner, routed = filters[sid]
                if vid in routed:
                    if owner == vid and "filtermove" in fl:
                        moving_owner[sid, a:b] = True
            for bt in range(int(nt.start // fpb), int(np.ceil(nt.end / fpb))):
                lo, hi = max(nt.start, bt * fpb), min(nt.end, (bt + 1) * fpb)
                if hi <= lo or bt > beats_total:
                    continue
                w = (hi - lo) / fpb / len(nt.pitches)
                for p in nt.pitches:
                    pcw[bt, p % 12] += w
                    low = min(nt.pitches)
                    if bass[bt] is None or low < bass[bt]:
                        bass[bt] = low
    for sid, (owner, routed) in filters.items():
        routed_sounding = np.zeros(n, bool)
        for vid in routed:
            for nt in notes.get(vid, []):
                routed_sounding[int(round(nt.start)):int(round(nt.end))] = True
        eff["filter"] |= moving_owner[sid] & routed_sounding
    labels = [label_chord(pcw[i], None if bass[i] is None else bass[i] % 12) for i in range(beats_total)]
    run = [x for x in labels if x is not None]
    changes = sum(1 for a, b in zip(run, run[1:]) if a != b)
    counts = {}
    for x in run:
        counts[x] = counts.get(x, 0) + 1
    minutes = total / R.PAL_FPS / 60
    active = sounding > 0
    act = max(1, int(active.sum()))
    return {
        "minutes": round(minutes, 2),
        "voices_mean": round(float(sounding[active].mean()) if active.any() else 0.0, 1),
        "voices_max": int(sounding.max()),
        "distinct_chords": sum(1 for c in counts.values() if c >= 1),
        "chord_changes_per_min": round(changes / minutes, 1) if minutes else 0.0,
        **{f"share_{k}": round(float((v & active).sum()) / act, 2) for k, v in eff.items()},
        "share_sub_c2": round(float((sub & active).sum()) / act, 2),
        "lowest_note": NAMES[lowest % 12] + str(lowest // 12 - 1) if lowest < 999 else None,
        "repeated_bar_share": repeated_bar_share(doc, notes, sec, fpb, followers),
        "top_chords": [NAMES[r] + q for (r, q), _ in sorted(counts.items(), key=lambda kv: -kv[1])[:6]],
    }


def repeated_bar_share(doc, notes, sec, fpb, followers):
    bars = []  # (start frame, end frame)
    for i, name, s0, s1, beats in sec:
        bb = float(R.beats_per_bar(doc["timeline"][i].get("meter", doc.get("meter"))))
        k = int(round(float(beats) / bb))
        for j in range(k):
            w = (s1 - s0) / k                       # the section's own bar length (sections may carry their own tempo)
            bars.append((s0 + j * w, s0 + (j + 1) * w))
    starts = np.array([b[0] for b in bars])
    sig = [[] for _ in bars]
    for vid, nl in notes.items():
        if vid in followers:
            continue
        for nt in nl:
            k = int(np.searchsorted(starts, nt.start + 0.5, side="right")) - 1
            if k < 0:
                continue
            sig[k].append((vid, round(nt.start - bars[k][0]), tuple(nt.pitches), round(nt.end - nt.start), nt.inst))
    seen, rep, nonempty = set(), 0, 0
    for s in sig:
        if not s:
            continue
        key = tuple(sorted(s, key=str))
        nonempty += 1
        if key in seen:
            rep += 1
        seen.add(key)
    return round(rep / nonempty, 2) if nonempty else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scores", nargs="+")
    ap.add_argument("--json")
    a = ap.parse_args()
    out = {}
    for p in a.scores:
        out[Path(p).stem] = metrics(yaml.safe_load(open(p)))
        print(Path(p).stem, json.dumps(out[Path(p).stem]))
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
