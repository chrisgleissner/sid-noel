#!/usr/bin/env python3
"""Independent oracle for build/cycle.yaml: expected note events per voice, from the YAML groove text only.

Semantics follow sidwave/data/sound/sidwave.md ("Patterns", "Timeline", "Articulation"): each entry lasts `length`
beats (a note object with `len` lasts `len` beats); the pattern repeats until the section ends and restarts at every
section; `~` ties, `-` rests; a tie at a section start continues the last note; a tie after a rest is a rest.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction as F

import yaml

PAL_FPS = 985248 / 19656
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
ROOT = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}


def midi(n: str) -> int:
    m = re.fullmatch(r"([A-G])([#b]?)(-?\d)", n)
    if not m:
        raise ValueError(n)
    return 12 * (int(m.group(3)) + 1) + NOTE[m.group(1)] + {"#": 1, "b": -1, "": 0}[m.group(2)]


@dataclass
class Note:
    voice: int
    start: float            # frame (float, before rounding) of the first entry
    end: float              # frame where the note stops (end of its last tied entry, or cut by the section end)
    section: str
    section_index: int
    pitches: tuple          # MIDI numbers the pitch may take (arpeggio: all tones)
    arp: bool
    inst: str | None
    speed: int = 0


def beats_per_bar(meter) -> F:
    if meter is None:
        return F(4)
    sig = meter["sig"] if isinstance(meter, dict) else meter
    if isinstance(sig, (int, float)):
        return F(sig)
    n, d = str(sig).split("/")
    return F(int(n) * 4, int(d))


def parse_entries(p: dict):
    """Yield (kind, payload, beats) for each entry of a pattern; kind in note/arp/tie/rest."""
    length = F(str(p.get("length", 1)))
    g = p["groove"]
    toks = g.split() if isinstance(g, str) else g
    out = []
    for t in toks:
        if isinstance(t, dict):
            if "chord" in t:
                offs = [int(x) for x in str(t["arp"]).split(",")]
                root = ROOT[t["chord"]]
                out.append(("arp", (tuple(48 + root + o for o in offs), int(t.get("speed", 1))), length))
            else:
                ln = F(str(t["len"])) if "len" in t else length
                out.append(("note", (midi(t["note"]), t.get("inst")), ln))
            continue
        t = str(t)
        if t in ("-", "."):
            out.append(("rest", None, length))
        elif t == "~":
            out.append(("tie", None, length))
        elif t in ("(", ")", "|"):
            continue
        else:
            inst = None
            if "@" in t:
                t, inst = t.split("@", 1)
            t = t.lstrip("/").rstrip("!")
            out.append(("note", (midi(t), inst), length))
    return out


def load(path):
    return yaml.safe_load(open(path))


def section_frames(d, e):
    tempo = e.get("tempo", d["tempo"])
    beats = e["bars"] * beats_per_bar(e.get("meter", d.get("meter")))
    return float(beats) * 60 / tempo * PAL_FPS, beats


def expected_notes(d):
    """Return (notes by voice, rests-section list, section table). Frames are float; sections start on whole frames."""
    fpb = 60 / d["tempo"] * PAL_FPS
    sec = []
    start = 0.0
    for i, e in enumerate(d["timeline"]):
        fr, beats = section_frames(d, e)
        sec.append((i, e.get("section", str(i)), start, start + fr, beats))
        start += fr
    total = start
    notes = {}
    voices = {v["id"]: v for v in d["voices"]}
    for vid, v in voices.items():
        pats = v.get("patterns", {})
        cur = None          # note being extended
        out = []
        for (i, name, s0, s1, beats) in sec:
            e = d["timeline"][i]
            ref = e["layers"].get(f"v{vid}")
            pat = pats.get(ref) if ref else None
            if pat is None or ref == "rest":
                if cur:
                    cur.end = s0
                    cur = None
                continue
            entries = parse_entries(pat)
            plen = sum((b for _, _, b in entries), F(0))
            if plen == 0:
                raise ValueError(f"empty pattern {ref}")
            pos = F(0)
            first = True
            while pos < beats:
                for kind, pl, b in entries:
                    if pos >= beats:
                        break
                    t = s0 + float(pos) * fpb
                    if kind == "tie":
                        if cur is None:
                            pass   # tie after rest or at the start of the song is a rest
                    elif kind == "rest":
                        if cur:
                            cur.end = t
                            cur = None
                    else:
                        if cur:
                            cur.end = t
                        if kind == "arp":
                            cur = Note(vid, t, s1, name, i, pl[0], True, v.get("instrument"), pl[1])
                        else:
                            cur = Note(vid, t, s1, name, i, (pl[0],), False, pl[1] or v.get("instrument"))
                        out.append(cur)
                    pos += b
                first = False
            if cur:
                cur.end = s1    # provisional: extended by a tie at the next section start
            # the tie at a section start continues; otherwise a new note starts at s0 and sets cur.end
        notes[vid] = out
    return notes, sec, total, voices


# ---------------------------------------------------------------------------------------------------------------------
# Comparison of the decoded stream against the oracle

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decode_stream as D  # noqa: E402

WAVECODE = {"triangle": 1, "tri": 1, "sawtooth": 2, "saw": 2, "pulse": 4, "noise": 8}
# followers: voice -> (source voice, extra delay in frames); `unison` copies with no delay
ROLE_NAMES = {}


def parse_delays(path):
    t = Path(path).read_text().strip()
    return {int(a): int(b) for a, b in (x.split(":") for x in t.split(","))} if t else {}


def runs(mask):
    x = np.concatenate(([0], mask.astype(np.int8), [0]))
    dx = np.diff(x)
    return np.nonzero(dx == 1)[0], np.nonzero(dx == -1)[0]


def level_at(e, vid, t, s0, s1):
    lv = (e.get("levels") or {}).get(f"v{vid}")
    if lv is None:
        return 15, False
    if isinstance(lv, dict):
        fr = lv["from"]; to = lv["to"]
        return fr + (to - fr) * (t - s0) / max(1.0, (s1 - s0)), True
    return lv, False


def followers(d):
    """voice -> (source, extra delay, kind) from the voice definitions."""
    out = {}
    for v in d["voices"]:
        if "echo" in v:
            out[v["id"]] = (v["echo"]["voice"], v["echo"]["delay"], "echo")
        if "unison" in v:
            out[v["id"]] = (v["unison"]["voice"], 0, "unison")
    return out


def compare(reu, yamlp, delays, stats):
    d = load(yamlp)
    notes, sec, total, voices = expected_notes(d)
    s = D.decode(reu)
    N = s.nframes
    insts = d["instruments"]
    fol = followers(d)
    secs = {i: (a, b) for (i, _n, a, b, _bt) in sec}
    splices = [x["splice"] for x in stats["splices"]]
    sp_arr = np.array(splices)
    res = {"frames": N, "oracle_frames": round(total), "disc": [], "per_voice": {}}

    def near_splice(f, w=6):
        return bool(len(sp_arr) and np.min(np.abs(sp_arr - f)) <= w)

    def where(f):
        i = int(np.searchsorted([x[2] for x in sec], f, side="right")) - 1
        return sec[max(i, 0)][1]

    def add(kind, voice, frame, detail, span=1):
        res["disc"].append(dict(kind=kind, voice=voice, frame=int(frame), time=D.fmt_time(frame), section=where(frame),
                                 detail=detail, frames=int(span), at_splice=near_splice(frame), at_wrap=bool(frame < 4 or frame > N - 4)))

    for vid in range(1, 31):
        ser = D.voice_series(s, vid)
        g, midi_, ctl, ad, sr = ser["gate"], ser["midi"], ser["ctl"], ser["ad"], ser["sr"]
        dl = delays.get(vid, 0)
        if vid in fol:
            src, ed, kind = fol[vid]
            nl = []
            for n in notes[src]:
                m = Note(vid, n.start + ed, n.end + ed, n.section, n.section_index, n.pitches, n.arp, n.inst, n.speed)
                nl.append(m)
            # a follower is driven by the source voice's own writes (before its voice delay)
            vdl = dl
        else:
            nl = notes[vid]
            vdl = dl
        pv = {"expected_notes": len(nl), "gate_rises": int((g[1:] & ~g[:-1]).sum())}
        exp = np.zeros(N, bool)
        bounds = []
        for n in nl:
            a = round(n.start) + vdl
            b = min(round(n.end) + vdl, N)
            if a >= N:
                continue
            exp[a:b] = True
            bounds += [a, b]
        bounds = np.array(sorted(set(bounds))) if bounds else np.array([], int)

        def at_bound(a, b, tol=3):
            return len(bounds) and bool(np.any((bounds >= a - tol) & (bounds <= b + tol)))
        # gate dropouts and stuck gates
        st, en = runs(exp & ~g)
        for a, b in zip(st, en):
            if (b - a) <= 4 and at_bound(a, b):
                continue
            add("dropout" if b - a < 40 else "silent-in-note", vid, a, f"gate off {b - a} frames inside an expected note", b - a)
        st, en = runs(g & ~exp)
        for a, b in zip(st, en):
            if (b - a) <= 4 and at_bound(a, b):
                continue
            add("stuck-on" if b - a >= 40 else "extra-gate", vid, a, f"gate on {b - a} frames where the score has a rest/no note", b - a)
        # per note: onset, pitch, waveform, ADSR
        rises = np.nonzero(g[1:] & ~g[:-1])[0] + 1
        prev = None
        n_ok_onset = 0
        for n in nl:
            o = round(n.start) + vdl
            e = min(round(n.end) + vdl, N)
            if o >= N:
                continue
            inst = insts.get(n.inst or voices[vid].get("instrument") or voices[src if vid in fol else vid].get("instrument"), {})
            legato = bool(inst.get("legato")) and prev is not None and abs(prev - n.start) < 1
            prev = n.end
            if not legato:
                i = np.searchsorted(rises, o - 6)
                near = [int(r - o) for r in rises[i:i + 3] if abs(r - o) <= 40]
                if not near:
                    if g[o:e].any():
                        pass
                    else:
                        add("missing-note", vid, o, f"no gate rise for note {sorted(set(n.pitches))}", e - o)
                else:
                    k = min(near, key=abs)
                    if k != 0:
                        add("timing", vid, o, f"onset {k:+d} frames from the score (delay {dl})", abs(k))
                    else:
                        n_ok_onset += 1
                        if vid not in fol:
                            a_, d_ = inst.get("adsr", [0, 0, 0, 0])[0:2]
                            rel = inst.get("adsr", [0, 0, 0, 0])[3]
                            if int(ad[o]) != (a_ << 4 | d_) or (int(sr[o]) & 15) != rel:
                                add("wrong-adsr", vid, o, f"AD/SR {int(ad[o]):02x}/{int(sr[o]):02x} vs instrument {inst.get('adsr')}", 1)
            skip = 4 if n.arp else 8
            a, b = o + skip, e
            if b > a:
                seg = midi_[a:b]
                gs = g[a:b]
                alw = np.array(n.pitches, float)
                dev = np.min(np.abs(seg[:, None] - alw[None, :]), axis=1)
                tol = 0.6 if vid not in fol or fol[vid][2] != "echo" else 0.6
                bad = gs & ~(dev <= tol)
                st, en = runs(bad)
                for x, y in zip(st, en):
                    if y - x >= 3:
                        add("wrong-pitch", vid, a + x, f"pitch {np.nanmedian(seg[x:y]):.2f} vs score {sorted(set(n.pitches))} ({y - x} frames)", y - x)
                if vid not in fol:
                    wc = WAVECODE.get(inst.get("waveform", "pulse"), 4)
                    bw = gs & ~(ser["wave"][a:b] == wc)
                    st, en = runs(bw)
                    for x, y in zip(st, en):
                        if y - x >= 3:
                            add("wrong-waveform", vid, a + x, f"waveform code {int(ser['wave'][a + x])} vs {wc} ({y - x} frames)", y - x)
        res["per_voice"][vid] = pv
    return res, s, d, notes, sec


def routing_checks(s, d, notes, roles, sids):
    """Voice to SID routing, index range, and the filter/volume registers (r21..r24) of every SID against its configuration."""
    out = {"bad_index": s.bad_index, "roles": [], "sid_regs": []}
    # highest register index written anywhere in the stream (decoder rejects >= 250; none expected beyond SID 10 = index 249)
    out["max_index_written"] = int(np.nonzero(s.written.any(axis=0))[0].max())
    for role, v in sorted(roles.items(), key=lambda kv: kv[1]):
        ser = D.voice_series(s, v)
        sid = (v - 1) // 3 + 1
        other = []
        # writes to the voice's registers happen only at the voice's own register offsets by construction; report activity
        out["roles"].append(dict(role=role, voice=v, sid=sid, channel=(v - 1) % 3 + 1, expected_notes=len(notes.get(v, [])),
                                 gate_rises=int((ser["gate"][1:] & ~ser["gate"][:-1]).sum()),
                                 gated_frames=int(ser["gate"].sum()), register_writes=int(s.written[:, (sid - 1) * 25 + ((v - 1) % 3) * 7:(sid - 1) * 25 + ((v - 1) % 3) * 7 + 7].sum())))
    ov = sids["overrides"]
    for i in range(1, 11):
        o = ov[f"sid{i}"]
        route = 0
        owner = o.get("filter")
        if owner:
            for c in owner["route"]:
                route |= 1 << (c - 1)
        b = (i - 1) * 25
        r23 = s.state[:, b + 23]; r24 = s.state[:, b + 24]
        vol = o["volume"]
        # frames where routing bits, volume nibble or filter mode/3-off differ from the configuration
        # (modes: SIDWave writes LP (0x10) for owned filters; unowned SIDs must have mode 0 and no routing)
        bad_route = (r23 & 7) != route
        bad_vol = (r24 & 15) != vol
        modes = r24 & 0xF0
        bad_mode = (modes & 0xE0) != 0 if not owner else (modes & 0xE0) != 0
        any_bad = bad_route | bad_vol | bad_mode
        gated = np.zeros(s.nframes, bool)
        for ch in range(3):
            gated |= D.voice_series(s, (i - 1) * 3 + ch + 1)["gate"]
        both = any_bad & gated
        # a gated voice whose configured routing bit is clear (or set, when not configured) is a routing error for that voice
        rv = {}
        for ch in range(3):
            gch = D.voice_series(s, (i - 1) * 3 + ch + 1)["gate"]
            want = bool(route >> ch & 1)
            have = (r23 >> ch & 1).astype(bool)
            rv[ch + 1] = int((gch & (have != want)).sum())
        first = int(np.nonzero(any_bad)[0][0]) if any_bad.any() else None
        out["sid_regs"].append(dict(sid=i, owner=bool(owner), route=route, volume=vol, frames_route_wrong=int(bad_route.sum()), frames_volume_wrong=int(bad_vol.sum()),
                                    frames_mode_bits=int(bad_mode.sum()), frames_any_wrong=int(any_bad.sum()), frames_any_wrong_while_gated=int(both.sum()), gated_frames_wrong_route_by_channel=rv,
                                    first=D.fmt_time(first) if first is not None else None, route_values=sorted({int(x) for x in np.unique(r23 & 7)}),
                                    vol_values=sorted({int(x) for x in np.unique(r24 & 15)}), mode_values=sorted({int(x) for x in np.unique(modes)})))
    return out


def wrap_check(s):
    """State across the wrap: frame N-1 to frame 0 (the player re-reads frame 0, a keyframe that writes every register)."""
    rows = []
    for v in range(1, 31):
        ser = D.voice_series(s, v)
        g_end, g_start = bool(ser["gate"][-1]), bool(ser["gate"][0])
        rows.append(dict(voice=v, gate_end=g_end, gate_start=g_start, midi_end=float(ser["midi"][-1]) if ser["freq"][-1] else None,
                         midi_start=float(ser["midi"][0]) if ser["freq"][0] else None))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--reu", default="build/cycle.reu")
    ap.add_argument("--yaml", default="build/cycle.yaml")
    ap.add_argument("--delays", default="build/voice-delay.txt")
    ap.add_argument("--stats", default="build/cycle-stats.json")
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    stats = json.load(open(a.stats))
    res, s, d, notes, sec = compare(a.reu, a.yaml, parse_delays(a.delays), stats)
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "music"))
    try:
        import instruments as I
        roles = I.ROLES
    except Exception:  # music package unavailable: derive from the YAML voice names
        roles = {v["name"]: v["id"] for v in d["voices"]}
    res["routing"] = routing_checks(s, d, notes, roles, d["sids"])
    res["wrap"] = wrap_check(s)
    res["stream"] = dict(frames=s.nframes, wrap_marker=s.wrap_marker, trailing=s.trailing, writes=int(s.nwrites.sum()), max_writes_frame=int(s.nwrites.max()))
    import collections
    c = collections.Counter((x["kind"], x["voice"]) for x in res["disc"])
    print(json.dumps({"frames": res["frames"], "discrepancies": len(res["disc"]), "by_kind_voice": {f"{k}:v{v}": n for (k, v), n in sorted(c.items())}}, indent=1))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    return 0 if not res["disc"] else 1


def to_csv(res, path):
    import csv
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "frame", "voice", "section", "kind", "frames", "near_splice", "detail"])
        for x in sorted(res["disc"], key=lambda x: (x["frame"], x["voice"])):
            w.writerow([x["time"], x["frame"], x["voice"], x["section"], x["kind"], x["frames"], int(x["at_splice"]), x["detail"]])


if __name__ == "__main__":
    sys.exit(main())
