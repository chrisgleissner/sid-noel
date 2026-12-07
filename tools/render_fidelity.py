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
    # Grid lengths such as 1/7 beat (swung eighths at 28 frames per beat) are written as floats: recover the exact
    # fraction, or a pattern that fills its section exactly looks a hair short and repeats one extra entry.
    length = F(str(p.get("length", 1))).limit_denominator(4096)
    g = p["groove"]
    toks = g.split() if isinstance(g, str) else g
    out = []
    for t in toks:
        if isinstance(t, dict):
            if "chord" in t:
                offs = [int(x) for x in str(t["arp"]).split(",")]
                root = ROOT[t["chord"]]
                out.append(("arp", (tuple(48 + root + o for o in offs), int(t.get("speed", 1)), t.get("inst")), length))
            else:
                ln = F(str(t["len"])).limit_denominator(4096) if "len" in t else length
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
            fpb = 60 / e.get("tempo", d["tempo"]) * PAL_FPS     # each section may carry its own tempo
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
                            cur = Note(vid, t, s1, name, i, pl[0], True, pl[2] or v.get("instrument"), pl[1])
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
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decode_stream as D  # noqa: E402

WAVECODE = {"none": 0, "triangle": 1, "tri": 1, "sawtooth": 2, "saw": 2, "pulse": 4, "noise": 8}
# followers: voice -> (source voice, extra delay in frames); `unison` copies with no delay
ROLE_NAMES = {}


def parse_delays(path):
    t = Path(path).read_text().strip()
    return {int(a): int(b) for a, b in (x.split(":") for x in t.split(","))} if t else {}


RETRIGGER_REASON = "one-frame retrigger that replaces a sustain raise under a held gate (renderer rewrite)"


def allowlist_reason(kind, inst):
    """Reason a discrepancy is inaudible and therefore accepted, or None.

    A gate that stays on in a rest (or an extra gate) on a voice whose instrument has sustain 0 is inaudible: the
    envelope has decayed to silence, and the next note retriggers through the hard restart. The oracle models gate
    state, not the envelope level, so it reports this case.
    """
    if kind in ("stuck-on", "extra-gate") and inst is not None:
        adsr = inst.get("adsr")
        if adsr and adsr[2] == 0:
            return "gate held with sustain 0 (inaudible)"
    return None


def _wavetable_steps(inst):
    wt = (inst or {}).get("wavetable") or []
    return wt.get("steps", []) if isinstance(wt, dict) else wt


def table_pitches(inst, pitches):
    """Pitches a note may take while its instrument's wavetable runs: the written pitches, each relative step
    offset (`note: "+12"`) added to them, and absolute step notes (`note: C5`). A looping wavetable (an
    instrument arpeggio, trill or octave flip) holds such pitches for the whole note."""
    out = set(pitches)
    for st in _wavetable_steps(inst):
        note = st.get("note")
        if note is None or note == "hold":
            continue
        note = str(note)
        if note.lstrip("+-").isdigit():
            out |= {p + int(note) for p in pitches}
        else:
            try:
                out.add(midi(note))
            except ValueError:
                pass
    return tuple(sorted(out))


def table_waves(inst):
    """Waveform codes ($D4x4 bits 4-7) that the instrument's wavetable steps select."""
    out = []
    for st in _wavetable_steps(inst):
        w = st.get("wave")
        if w is None:
            continue
        code = 0
        for name in str(w).split("+"):
            code |= WAVECODE.get(name.strip(), 0)
        out.append(code)
    return out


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
    return compare_stream(s, d, notes, sec, total, voices, delays, [x["splice"] for x in stats["splices"]])


def compare_stream(s, d, notes, sec, total, voices, delays, splices, f0=0, keep=None):
    """Compare a decoded register stream with the oracle.

    `s` covers global frames f0 .. f0 + s.nframes (a whole stream has f0 = 0). With `keep` = (k0, k1), only
    discrepancies that start at a global frame in [k0, k1) are reported (the rest of `s` is context for notes that
    straddle the edges of a rendered window).
    """
    N = s.nframes
    insts = d["instruments"]
    fol = followers(d)
    secs = {i: (a, b) for (i, _n, a, b, _bt) in sec}
    sp_arr = np.array(splices)
    res = {"frames": N, "oracle_frames": round(total), "disc": [], "per_voice": {}}

    def near_splice(f, w=6):
        return bool(len(sp_arr) and np.min(np.abs(sp_arr - f)) <= w)

    def where(f):
        i = int(np.searchsorted([x[2] for x in sec], f, side="right")) - 1
        return sec[max(i, 0)][1]

    def add(kind, voice, frame, detail, span=1, held_inst=None, reason=None):
        frame = frame + f0
        if keep is not None and (frame >= keep[1] or frame + span <= keep[0]):
            return
        reason = reason or allowlist_reason(kind, held_inst)
        res["disc"].append(dict(allowed=reason, kind=kind, voice=voice, frame=int(frame), time=D.fmt_time(frame), section=where(frame),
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
            nl = notes.get(vid, [])
            vdl = dl
        pv = {"expected_notes": len(nl), "gate_rises": int((g[1:] & ~g[:-1]).sum())}
        exp = np.zeros(N, bool)
        bounds = []
        ends = []
        for n in nl:
            a = round(n.start) + vdl - f0
            b = min(round(n.end) + vdl - f0, N)
            if a >= N or b <= 0:
                continue
            a = max(a, 0)
            exp[a:b] = True
            bounds += [a, b]
            ends.append((b, n))
        bounds = np.array(sorted(set(bounds))) if bounds else np.array([], int)

        def at_bound(a, b, tol=3):
            return len(bounds) and bool(np.any((bounds >= a - tol) & (bounds <= b + tol)))
        # gate dropouts and stuck gates
        st, en = runs(exp & ~g)
        for a, b in zip(st, en):
            if (b - a) <= 4 and at_bound(a, b):
                continue
            # renderer rewrite of a sustain raise under a held gate: one gate-off frame, sustain higher afterwards
            rt = (b - a == 1 and 0 < a and b < N and (sr[b] >> 4) > (sr[a - 1] >> 4))
            add("dropout" if b - a < 40 else "silent-in-note", vid, a, f"gate off {b - a} frames inside an expected note", b - a,
                reason=RETRIGGER_REASON if rt else None)
        st, en = runs(g & ~exp)
        for a, b in zip(st, en):
            if (b - a) <= 4 and at_bound(a, b):
                continue
            held = [x for x in ends if x[0] <= a + 4]
            iname = (held[-1][1].inst if held else None) or voices[vid].get("instrument") or voices[fol[vid][0] if vid in fol else vid].get("instrument")
            hi = insts.get(iname, {})
            add("stuck-on" if b - a >= 40 else "extra-gate", vid, a, f"gate on {b - a} frames where the score has a rest/no note", b - a, hi)
        # per note: onset, pitch, waveform, ADSR
        rises = np.nonzero(g[1:] & ~g[:-1])[0] + 1
        prev = None
        n_ok_onset = 0
        for n in nl:
            o = round(n.start) + vdl - f0
            e = min(round(n.end) + vdl - f0, N)
            if o >= N or e <= 0:
                continue
            cut = o < 0     # note began before this excerpt: only the part inside is checked for pitch and waveform
            o_real = o
            o = max(o, 0)
            inst = insts.get(n.inst or voices[vid].get("instrument") or voices[src if vid in fol else vid].get("instrument"), {})
            legato = bool(inst.get("legato")) and prev is not None and abs(prev - n.start) < 1
            prev = n.end
            if not legato and not cut:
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
            a, b = (o if cut else o + skip), e
            if b > a:
                seg = midi_[a:b]
                gs = g[a:b]
                alw = np.array(table_pitches(inst, n.pitches) if not n.arp else n.pitches, float)
                dev = np.min(np.abs(seg[:, None] - alw[None, :]), axis=1)
                tol = 0.6 if vid not in fol or fol[vid][2] != "echo" else 0.6
                bad = gs & ~(dev <= tol)
                st, en = runs(bad)
                for x, y in zip(st, en):
                    if y - x >= 3:
                        add("wrong-pitch", vid, a + x, f"pitch {np.nanmedian(seg[x:y]):.2f} vs score {sorted(set(n.pitches))} ({y - x} frames)", y - x)
                if vid not in fol:
                    wave = inst.get("waveform", inst.get("wave", "pulse")).lower()
                    wc = 0
                    for name in wave.split("+"):
                        wc |= WAVECODE[name.strip()]
                    codes = [wc] + ([] if n.arp else table_waves(inst))
                    bw = gs & ~np.isin(ser["wave"][a:b], codes)
                    st, en = runs(bw)
                    for x, y in zip(st, en):
                        if y - x >= 3:
                            add("wrong-waveform", vid, a + x, f"waveform code {int(ser['wave'][a + x])} vs {wc} ({y - x} frames)", y - x)
        res["per_voice"][vid] = pv
    return res, s, d, notes, sec


MODE_BITS = {"lowpass": 0x10, "bandpass": 0x20, "highpass": 0x40, "all": 0x70}


def mode_of(name):
    """$D418 filter-mode nibble (bits 4-6) of a SIDWave filter type name such as 'bandpass+highpass'."""
    return sum(MODE_BITS[x.strip()] for x in str(name).split("+"))


def table_modes(inst):
    """Filter modes an instrument's filtertable asks for (a table starts as lowpass until a step sets `type`)."""
    steps = (inst or {}).get("filtertable") or []
    if isinstance(steps, dict):                 # a looping table: {"steps": [...], "loop": n}
        steps = steps.get("steps") or []
    if not steps:
        return set()
    out = {0x10}
    for st in steps:
        if isinstance(st, dict) and st.get("type"):
            out.add(mode_of(st["type"]))
    return out


def voice_ids_of_sid(sid):
    return range((sid - 1) * 3 + 1, (sid - 1) * 3 + 4)


def sid_uses_filter(d, sid):
    """True when the score can ask for a filter on a SID without a configured filter owner: a voice of the SID uses an
    instrument with a filtertable, or has filter_mod/filter_env in its patterns. (SIDWave then lets the most recent
    table win and the filter registers are whatever the score asks for.)"""
    names = {k for k, v in (d.get("instruments") or {}).items() if v.get("filtertable")}
    vs = {v["id"]: v for v in d["voices"]}
    for vid in voice_ids_of_sid(sid):
        v = vs.get(vid)
        if not v:
            continue
        text = json.dumps(v)
        if "filter_mod" in text or "filter_env" in text:
            return True
        if names & set(re.split(r"[^A-Za-z0-9_]+", text)):
            return True
    return False


def expected_modes(d, notes, sec, sid):
    """Allowed $D418 mode nibbles (as ints) of one SID for each section: the filter types of the instruments that
    the filter owner plays in the section, those of the last section in which it played (the filter holds its last
    setting while the owner is silent), the types of any filter_env of the SID, and 0 and lowpass (table start)."""
    ov = d["sids"]["overrides"][f"sid{sid}"]
    owner = (ov.get("filter") or {}).get("owner")
    base = {0, 0x10}
    flt = ov.get("filter") or {}
    envs = [flt.get("filter_env")] + ([(d.get("global_fx") or {}).get("filter_env")] if sid == 1 else [])
    for e in envs:
        if isinstance(e, dict) and e.get("type"):
            base.add(mode_of(e["type"]))
    for tl in d["timeline"]:
        f = (tl.get("filter") or {}).get(f"sid{sid}")
        if isinstance(f, dict) and f.get("type"):
            base.add(mode_of(f["type"]))
    if not owner:
        return [base | {0x10, 0x20, 0x40, 0x50, 0x60, 0x70} if sid_uses_filter(d, sid) else {0}] * len(sec)
    ovid = int(str(owner).lstrip("v"))
    insts = d.get("instruments") or {}
    per = {}
    for n in notes.get(ovid, []):
        per.setdefault(n.section_index, set()).update(table_modes(insts.get(n.inst)))
    out, last = [], set()
    for (i, _n, _a, _b, _bt) in sec:
        # the filter keeps the previous setting until the owner's first note in this section
        out.append(base | per.get(i, set()) | last)
        if per.get(i):
            last = per[i]
    return out


def routing_checks(s, d, notes, roles, sids, sec):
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
    sec_starts = np.array([round(x[2]) for x in sec])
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
        free = not owner and sid_uses_filter(d, i)      # no owner: the score's own filter tables decide the routing
        bad_route = ((r23 & 7) != route) & (not free)
        bad_vol = (r24 & 15) != vol
        modes = r24 & 0xF0
        allowed = expected_modes(d, notes, sec, i)
        sec_of = np.maximum(np.searchsorted(sec_starts, np.arange(s.nframes), side="right") - 1, 0)
        bad_mode = np.zeros(s.nframes, bool)
        for si, al in enumerate(allowed):
            m = sec_of == si
            if m.any():
                bad_mode[m] = ~np.isin(modes[m], sorted(al))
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
            rv[ch + 1] = 0 if free else int((gch & (have != want)).sum())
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


def routing_problems(routing, stream):
    """Count of configuration problems in the routing/filter/volume registers and the stream framing."""
    n = len(routing["bad_index"]) + (0 if stream["wrap_marker"] else 1) + (1 if stream["trailing"] else 0)
    for r in routing["sid_regs"]:
        # an owner SID drops the routing bit of its filtered voice while that voice is silent; only gated voices count
        n += sum(r["gated_frames_wrong_route_by_channel"].values()) + r["frames_volume_wrong"] + r["frames_mode_bits"]
    return n


def summarize(res):
    """Discrepancy summary: total, allowlisted (with reasons), failing, and routing problems."""
    import collections
    allowed = [x for x in res["disc"] if x["allowed"]]
    failing = [x for x in res["disc"] if not x["allowed"]]
    out = {"frames": res["frames"], "discrepancies_total": len(res["disc"]), "discrepancies_allowlisted": len(allowed),
           "allowlist_reasons": dict(collections.Counter(x["allowed"] for x in allowed)),
           "discrepancies": len(failing),
           "by_kind_voice": {f"{k}:v{v}": n for (k, v), n in sorted(collections.Counter((x["kind"], x["voice"]) for x in failing).items())}}
    out["sustain_raises"] = len(res.get("sustain_raises", []))
    out["sustain_raise_examples"] = res.get("sustain_raises", [])[:10]
    if "routing" in res:
        out["routing_problems"] = routing_problems(res["routing"], res["stream"])
        out["routing_sids_wrong"] = [r["sid"] for r in res["routing"]["sid_regs"]
                                     if sum(r["gated_frames_wrong_route_by_channel"].values()) + r["frames_volume_wrong"] + r["frames_mode_bits"]]
    return out


def tie_origins(oracle):
    """For each timeline entry, the first entry whose notes are still sounding at its start (notes tied across section
    boundaries). A rendered window must start its pre-roll at or before this entry, or the player has no note to
    continue and the tie turns into silence."""
    _d, notes, sec, _total, _voices = oracle
    starts = [x[2] for x in sec]
    origin = list(range(len(sec)))
    for lst in notes.values():
        for n in lst:
            for i in range(n.section_index + 1, len(sec)):
                if n.end > starts[i] + 0.5:
                    origin[i] = min(origin[i], n.section_index)
                else:
                    break
    return origin


def cached_oracle(yamlp):
    """Parsed score and expected notes; cached in the temp directory (keyed by path, size and mtime) because every
    window verification of one render needs the same oracle and parsing the YAML takes several seconds."""
    import hashlib
    import pickle
    import tempfile
    st = Path(yamlp).stat()
    key = hashlib.sha1(f"{Path(yamlp).resolve()}:{st.st_size}:{st.st_mtime_ns}".encode()).hexdigest()[:16]
    cache = Path(tempfile.gettempdir()) / f"sidnoel-oracle-{key}.pkl"
    try:
        return pickle.loads(cache.read_bytes())
    except Exception:
        pass
    d = load(yamlp)
    oracle = (d,) + expected_notes(d)
    try:
        tmp = cache.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_bytes(pickle.dumps(oracle))
        tmp.replace(cache)
    except OSError:
        pass
    return oracle


def verify_window(yamlp, state_file, f0, keep, oracle=None):
    """Compare one rendered window against the oracle.

    `state_file` holds nframes x 250 register bytes (the register file after each frame, undelayed) for global frames
    f0 ...; only discrepancies that start inside `keep` = (k0, k1) are returned.
    """
    if oracle is None:
        oracle = cached_oracle(yamlp)
    d, notes, sec, total, voices = oracle
    raw = np.fromfile(state_file, dtype=np.uint8)
    state = raw.reshape(-1, D.NREG)
    n = state.shape[0]
    s = D.Stream(n, state, np.zeros((n, D.NREG), bool), np.zeros(n, np.int32), True, [], 0)
    res = compare_stream(s, d, notes, sec, total, voices, {}, [], f0=f0, keep=keep)[0]
    return res["disc"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--reu", default="build/cycle.reu")
    ap.add_argument("--yaml", default="build/cycle.yaml")
    ap.add_argument("--delays", default="build/voice-delay.txt")
    ap.add_argument("--delay-spec", default=None, help="voice delays as 'v:d,v:d' (instead of --delays)")
    ap.add_argument("--stats", default="build/cycle-stats.json")
    ap.add_argument("--json", default=None)
    ap.add_argument("--summary", default=None, help="write the summary JSON (gate mode used by render_stream.mjs)")
    ap.add_argument("--window-state", default=None, help="verify one rendered window from a raw nframes x 250 state file")
    ap.add_argument("--tie-origins", action="store_true", help="print, per timeline entry, the first entry of a note sounding at its start")
    ap.add_argument("--note-onsets", action="store_true", help="print scored note starts per SID voice")
    ap.add_argument("--f0", type=int, default=0)
    ap.add_argument("--keep", type=int, nargs=2, default=None)
    a = ap.parse_args(argv)
    if a.note_onsets:
        document, notes, *_ = cached_oracle(a.yaml)
        derived = followers(document)
        onsets = {}
        for voice in range(1, 31):
            source, delay, _ = derived.get(voice, (voice, 0, None))
            onsets[voice] = [round(n.start) + delay for n in notes.get(source, [])]
        print(json.dumps(onsets))
        return 0
    if a.tie_origins:
        print(json.dumps(tie_origins(cached_oracle(a.yaml))))
        return 0
    if a.window_state:
        disc = verify_window(a.yaml, a.window_state, a.f0, tuple(a.keep) if a.keep else None)
        print(json.dumps(disc))
        return 0
    stats = json.load(open(a.stats))
    delays = parse_delays(a.delays) if a.delay_spec is None else {int(x): int(y) for x, y in (t.split(":") for t in a.delay_spec.split(",") if t)}
    res, s, d, notes, sec = compare(a.reu, a.yaml, delays, stats)
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "music"))
    try:
        import instruments as I
        roles = I.ROLES
    except Exception:  # music package unavailable: derive from the YAML voice names
        roles = {v["name"]: v["id"] for v in d["voices"]}
    res["routing"] = routing_checks(s, d, notes, roles, d["sids"], sec)
    res["wrap"] = wrap_check(s)
    res["stream"] = dict(frames=s.nframes, wrap_marker=s.wrap_marker, trailing=s.trailing, writes=int(s.nwrites.sum()), max_writes_frame=int(s.nwrites.max()))
    import stream_checks as SC
    raises = SC.sustain_raises(SC.parse_stream(SC.parse_image(Path(a.reu).read_bytes()).stream).frames)
    res["sustain_raises"] = [dict(voice=v, frame=f, old=o, new=n) for v, f, o, n in raises]
    summ = summarize(res)
    print(json.dumps(summ, indent=1))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    if a.summary:
        json.dump(summ, open(a.summary, "w"), indent=1)
    return 0 if not summ["discrepancies"] and not summ.get("routing_problems") and not summ["sustain_raises"] else 1


def to_csv(res, path):
    import csv
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "frame", "voice", "section", "kind", "frames", "near_splice", "detail"])
        for x in sorted(res["disc"], key=lambda x: (x["frame"], x["voice"])):
            w.writerow([x["time"], x["frame"], x["voice"], x["section"], x["kind"], x["frames"], int(x["at_splice"]), x["detail"]])


if __name__ == "__main__":
    sys.exit(main())
