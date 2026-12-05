#!/usr/bin/env python3
"""Arranging helpers: turn a compact, hand-written composition into a SIDWave 1.5 master score.

The composer writes melodies, bass lines, harmony and textures explicitly (music/score.py). This module only
does the mechanical work: note-duration notation to SIDWave groove text, chord symbols to voice-led voicings,
rhythm templates applied to chosen voicings, unique pattern names, and the YAML document.

Notation: tokens separated by spaces. "F5:3" = F5 for 3 units, "r:1" = rest, "~:2" = tie (continue the
previous note), "|" = bar line (checked). The unit is set per call (default 1 beat). Prefixes/suffixes pass
through to SIDWave: "/G4" glide, "D5!" accent, "C4@inst" instrument; "(" and ")" slur groups.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction as F

NOTE_NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
FLAT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]

# Exact PAL grid tempos: frames per beat = 60 * fps / tempo is an integer multiple of 4 (sixteenth = whole frames)
PAL_FPS = 985248 / 19656


def grid_tempo(frames_per_beat: int) -> float:
    return round(60 * PAL_FPS / frames_per_beat, 6)


def midi(name: str) -> int:
    m = re.fullmatch(r"([A-Ga-g])([#b]?)(-?\d)", name)
    if not m:
        raise ValueError(f"bad note {name}")
    pc = NOTE_NAMES[m.group(1).upper()] + (1 if m.group(2) == "#" else -1 if m.group(2) == "b" else 0)
    return 12 * (int(m.group(3)) + 1) + pc


def name(n: int, flats: bool = True) -> str:
    return (FLAT_NAMES if flats else SHARP_NAMES)[n % 12] + str(n // 12 - 1)


def transpose_token(tok: str, semis: int) -> str:
    m = re.fullmatch(r"(/?)([A-G][#b]?-?\d)(.*)", tok)
    if not m or semis == 0:
        return tok
    return m.group(1) + name(midi(m.group(2)) + semis) + m.group(3)


# ---------------------------------------------------------------------------------------------------------------------
# Line notation -> list of (token, duration Fraction)

def parse_line(text: str, unit=F(1)) -> list[tuple[str, F]]:
    out = []
    for raw in text.split():
        if raw in ("(", ")", "|"):
            out.append((raw, F(0)))
            continue
        if ":" in raw:
            tok, d = raw.rsplit(":", 1)
            dur = F(d) * unit
        else:
            tok, dur = raw, unit
        out.append((tok, dur))
    return out


def line_beats(events) -> F:
    return sum((d for _, d in events), F(0))


def to_groove_frames(events, frame: F, transpose: int = 0) -> tuple[float, list]:
    """Frame-accurate groove: entries of one video frame for rests and ties, notes as {note, len} objects.

    SIDWave checks the hard-restart minimum (3 frames) against a note's own entry, so a fine grid with ties fails;
    a note object with `len` occupies its whole duration as one entry.
    """
    out = []
    for tok, d in events:
        if tok in ("(", ")", "|"):
            continue
        n = d / frame
        if n.denominator != 1:
            raise ValueError(f"duration {d} is not a whole number of frames")
        n = int(n)
        if tok in ("r", "-"):
            out += ["-"] * n
        elif tok == "~":
            out += ["~"] * n
        else:
            t = transpose_token(tok, transpose)
            obj = {}
            if t.startswith("/"):
                obj["portamento"] = 3
                t = t[1:]
            if "@" in t:
                t, obj["inst"] = t.split("@", 1)
            if t.endswith("!"):
                t = t[:-1]  # accents are not available on note objects; levels carry the dynamics
            out.append({"note": t, "len": float(d), **obj})
    return float(frame), out


def arp_token(root_pc: int, offsets, speed: int) -> str:
    """Chord-arpeggio token: SIDWave cycles the chord tones (semitones above the root in octave 3) every `speed` calls."""
    return f"ARP:{root_pc}:{'.'.join(str(o) for o in offsets)}:{speed}"


ROOT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def to_groove_list(events, g: F, transpose: int = 0) -> tuple[float, list]:
    """Groove as a YAML list (needed for chord-arpeggio objects); grid g, notes and arpeggios tied with ~."""
    out = []
    for tok, d in events:
        if tok in ("(", ")", "|"):
            continue
        n = int(d / g)
        if tok in ("r", "-"):
            out += ["-"] * n
        elif tok == "~":
            out += ["~"] * n
        elif tok.startswith("ARP:"):
            tok, _, inst = tok.partition("@")
            _, pc, offs, speed = tok.split(":")
            entry = {"chord": ROOT_NAMES[(int(pc) + transpose) % 12], "arp": offs.replace(".", ","), "speed": int(speed)}
            if inst:
                entry["inst"] = inst
            out.append(entry)
            out += ["~"] * (n - 1)
        else:
            out.append(transpose_token(tok, transpose))
            out += ["~"] * (n - 1)
    return float(g), out


def to_groove(events, bar_beats: F | None = None, transpose: int = 0, frame: F | None = None) -> tuple[float, str]:
    """Events -> (length per entry in beats, SIDWave groove text). Notes longer than the grid become ties."""
    durs = [d for t, d in events if d > 0]
    g = durs[0]
    for d in durs[1:]:
        g = F(math.gcd(g.numerator * d.denominator, d.numerator * g.denominator), g.denominator * d.denominator)
    if frame is not None and g < 3 * frame:
        return to_groove_frames(events, frame, transpose)
    if any(t.startswith("ARP:") for t, _ in events):
        return to_groove_list(events, g, transpose)
    toks = []
    pos = F(0)
    for tok, d in events:
        if tok == "|":
            if bar_beats is not None and pos % bar_beats != 0:
                raise ValueError(f"bar line at beat {pos} is not on a bar boundary ({bar_beats} beats per bar)")
            continue
        if tok in ("(", ")"):
            toks.append(tok)
            continue
        n = int(d / g)
        if tok in ("r", "-"):
            toks += ["-"] * n
        elif tok == "~":
            toks += ["~"] * n
        else:
            toks.append(transpose_token(tok, transpose))
            toks += ["~"] * (n - 1)
        pos += d
    # SIDWave slur groups: attach parens to neighbouring note tokens
    text = " ".join(toks).replace("( ", "(").replace(" )", ")")
    return float(g), text


# ---------------------------------------------------------------------------------------------------------------------
# Chords and voicings

QUALITIES = {
    # name: (intervals of the chord, priority order of tones for voicing; 'r' root may be omitted)
    "maj7": [0, 4, 7, 11], "maj9": [0, 4, 7, 11, 14], "maj7#11": [0, 4, 7, 11, 14, 18], "maj9#11": [0, 4, 11, 14, 18],
    "6": [0, 4, 7, 9], "69": [0, 4, 7, 9, 14], "add9": [0, 4, 7, 14], "": [0, 4, 7],
    "m": [0, 3, 7], "m7": [0, 3, 7, 10], "m9": [0, 3, 7, 10, 14], "m11": [0, 3, 7, 10, 14, 17], "m6": [0, 3, 7, 9],
    "m69": [0, 3, 7, 9, 14], "mmaj7": [0, 3, 7, 11], "mmaj9": [0, 3, 7, 11, 14], "madd9": [0, 3, 7, 14],
    "7": [0, 4, 7, 10], "9": [0, 4, 7, 10, 14], "13": [0, 4, 10, 14, 21], "7b9": [0, 4, 7, 10, 13],
    "7#9": [0, 4, 10, 15], "7#11": [0, 4, 10, 18], "9#11": [0, 4, 10, 14, 18], "13#11": [0, 4, 10, 18, 21],
    "7b13": [0, 4, 10, 20], "7alt": [0, 4, 10, 13, 20], "13b9": [0, 4, 10, 13, 21], "7sus4": [0, 5, 7, 10],
    "9sus4": [0, 5, 10, 14], "13sus4": [0, 5, 10, 14, 21], "sus2": [0, 2, 7], "sus4": [0, 5, 7],
    "m7b5": [0, 3, 6, 10], "m9b5": [0, 3, 6, 10, 14], "dim7": [0, 3, 6, 9], "aug": [0, 4, 8], "maj7#5": [0, 4, 8, 11],
    "q": [0, 5, 10, 15],  # quartal stack on the root
    "5": [0, 7],
}


def parse_chord(sym: str):
    """'Dbmaj9/F' -> (root pc, intervals, bass pc)."""
    m = re.fullmatch(r"([A-G][#b]?)([^/]*)(?:/([A-G][#b]?))?", sym)
    if not m:
        raise ValueError(f"bad chord {sym}")
    root = (NOTE_NAMES[m.group(1)[0]] + (1 if m.group(1)[1:] == "#" else -1 if m.group(1)[1:] == "b" else 0)) % 12
    q = m.group(2)
    if q not in QUALITIES:
        raise ValueError(f"unknown chord quality '{q}' in {sym}")
    bass = root
    if m.group(3):
        b = m.group(3)
        bass = (NOTE_NAMES[b[0]] + (1 if b[1:] == "#" else -1 if b[1:] == "b" else 0)) % 12
    return root, QUALITIES[q], bass


def chord_pcs(sym: str, drop_root=False) -> list[int]:
    root, iv, _ = parse_chord(sym)
    pcs = [(root + i) % 12 for i in iv]
    if drop_root and len(pcs) > 3 and pcs[0] in pcs[1:] is False:
        pass
    if drop_root and len(pcs) >= 4:
        pcs = pcs[1:]
    return pcs


def voice(sym: str, n: int, prev: list[int] | None, lo: int, hi: int, drop_root=True, top: int | None = None, avoid=None) -> list[int]:
    """Choose n MIDI notes for the chord inside [lo, hi], close to prev (voice leading), distinct, sorted.

    Tones are taken by priority: guide tones and colour tones first, the root last when drop_root (the bass has it).
    If top is given, the highest note is forced to that MIDI note (melody-led voicing).
    """
    root, iv, _ = parse_chord(sym)
    order = []
    # priority: 3rd/sus, 7th/6th, extensions, 5th, root
    def cls(i):
        i12 = i % 12
        if i12 in (3, 4) or (i12 in (2, 5) and i < 12):
            return 0
        if i12 in (9, 10, 11) and i < 12:
            return 1
        if i >= 12:
            return 2
        if i12 in (6, 7, 8):
            return 3
        return 4
    for i in sorted(iv, key=cls):
        pc = (root + i) % 12
        if pc not in order:
            order.append(pc)
    if drop_root and len(order) > n and root in order:
        order.remove(root)
    # Candidate tone sets: the priority set, and variants without a tone that is a semitone from a stronger one
    # (5th vs #11, b3 vs 9 in a narrow range ...); the cheapest voicing over all candidates wins.
    pool = order + ([root] if root not in order else [])
    cand_sets = [order[:n]]
    for i, a in enumerate(order[:n]):
        for b in order[:i]:
            if (a - b) % 12 in (1, 11):
                rest = [p for p in pool if p != a and p not in order[:n]]
                alt = [p for p in order[:n] if p != a] + rest[:1]
                if len(alt) == n and alt not in cand_sets:
                    cand_sets.append(alt)
    # Variants without tones a semitone away from notes that sound against the chord (melody, other parts)
    apcs = {a % 12 for a in (avoid or [])}
    clash = lambda p: any((p - q) % 12 in (1, 11) for q in apcs)
    if apcs:
        for base in list(cand_sets):
            bad = [p for p in base if clash(p)]
            if bad:
                good = [p for p in base if not clash(p)]
                extra = [p for p in pool if p not in good and not clash(p)]
                alt = good + extra[: n - len(good)]
                while len(alt) < n and good:
                    alt.append(good[len(alt) % len(good)])  # double a safe tone in another octave
                if len(alt) == n and alt not in cand_sets:
                    cand_sets.append(alt)
    best_all, best_all_cost = None, None
    for cs in cand_sets:
        try:
            v, c = _voice_search(cs, n, prev, lo, hi, top, avoid or [])
        except ValueError:
            continue
        if best_all_cost is None or c < best_all_cost:
            best_all, best_all_cost = v, c
    if best_all is None:
        raise ValueError(f"no voicing for {sym}")
    return best_all


def _voice_search(order, n, prev, lo, hi, top, avoid):
    pcs = order[:n] if len(order) >= n else (order * ((n // len(order)) + 1))[:n]
    fixed = []
    if top is not None:
        fixed = [top]
        if top % 12 in pcs:
            pcs = [p for p in pcs if p != top % 12] or pcs
        pcs = pcs[: n - 1]
        hi = top - 1
    # candidates for each pc: all octaves in range
    cands = [[m for m in range(lo, hi + 1) if m % 12 == pc] for pc in pcs]
    if any(not c for c in cands):
        raise ValueError("range")
    target = sorted(prev) if prev else None
    best, best_cost = None, None

    def rec(i, chosen):
        nonlocal best, best_cost
        if i == len(cands):
            notes = sorted(chosen + fixed)
            if len(set(notes)) != len(notes):
                return
            span = notes[-1] - notes[0]
            gaps = [b - a for a, b in zip(notes, notes[1:])]
            cost = 0.0
            if target and len(target) == len(notes):
                cost += sum(abs(a - b) for a, b in zip(notes, target))
            else:
                cost += abs(sum(notes) / len(notes) - (lo + hi) / 2) * 0.5
            cost += max(0, span - 19) * 2 + sum(1 for g in gaps if g == 2 and notes[0] < 52)
            # minor seconds and minor ninths between any two voices are harsh on SID: avoid
            cost += sum(8 for a in range(len(notes)) for b in range(a + 1, len(notes)) if (notes[b] - notes[a]) in (1, 13, 25)) * 5
            # low-interval limit: avoid thirds below ~E3
            cost += sum(4 for a, g in zip(notes, gaps) if a < 52 and g < 5)
            cost += sum(40 for a in notes for b in avoid if abs(a - b) in (1, 13, 25))
            if best_cost is None or cost < best_cost:
                best, best_cost = notes, cost
            return
        for m in cands[i]:
            rec(i + 1, chosen + [m])

    rec(0, [])
    if best is None:
        raise ValueError("no voicing")
    return best, best_cost


def progression(text: str, unit=F(1)) -> list[tuple[str, F]]:
    """'Dbmaj9:4 Gb13#11:4 | ...' -> [(sym, beats)]."""
    return [(t, d) for t, d in parse_line(text, unit) if t != "|"]


def voice_progression(prog, n, lo, hi, start=None, drop_root=True, tops=None, avoid=None):
    prev = start
    out = []
    for k, (sym, d) in enumerate(prog):
        if sym == "r":
            out.append((sym, d, None))
            continue
        top = tops[k] if tops else None
        v = voice(sym, n, prev, lo, hi, drop_root, top, avoid[k] if avoid else None)
        out.append((sym, d, v))
        prev = v
    return out


def bass_of(sym: str, octave_lo: int = 36) -> int:
    root, iv, bass = parse_chord(sym)
    n = octave_lo + ((bass - octave_lo) % 12)
    return n


# ---------------------------------------------------------------------------------------------------------------------
# Rhythm templates: a rhythm is a line in which "x" marks an attack of the chord, "~" a tie, "r" a rest.

def apply_rhythm(voiced, rhythm: str, unit=F(1, 2), inst: str | None = None, voices=None):
    """voiced: [(sym, beats, notes)]; rhythm: one bar or one chord-length template repeated; returns per-voice lines."""
    tmpl = parse_line(rhythm, unit)
    tlen = line_beats(tmpl)
    nv = next(len(v[2]) for v in voiced if v[2] is not None)
    lines = [[] for _ in range(nv)]
    for sym, beats, notes in voiced:
        if notes is None:
            for k in range(nv):
                lines[k].append(("r", beats))
            continue
        pos = F(0)
        while pos < beats:
            for tok, d in tmpl:
                if pos >= beats:
                    break
                d = min(d, beats - pos)
                for k in range(nv):
                    if tok == "x":
                        t = name(notes[k]) + (f"@{inst}" if inst else "")
                        lines[k].append((t, d))
                    elif tok == "~":
                        lines[k].append(("~", d))
                    else:
                        lines[k].append(("r", d))
                pos += d
    return lines


def events_text(events) -> str:
    return " ".join(f"{t}:{d}" for t, d in events)


# ---------------------------------------------------------------------------------------------------------------------
# The score document

class Score:
    """Collects instruments, voices, sections; writes a SIDWave 1.5 master score with inline timeline entries."""

    def __init__(self, title, author, tempo, voices: dict[str, int], instruments: dict, sids: dict, meter=4):
        self.title, self.author, self.tempo, self.meter = title, author, tempo, meter
        self.role_voice = voices  # role -> voice id 1..30
        self.instruments = instruments
        self.sids = sids
        self.patterns: dict[int, dict] = {v: {} for v in voices.values()}
        self.voice_extra: dict[int, dict] = {}
        self.timeline = []
        self.count = 0

    def voice_opts(self, voice_role, **opts):
        self.voice_extra[self.role_voice[voice_role]] = opts

    def section(self, name, bars, meter=None, tempo=None, level=None, levels=None, volume=None, filt=None, swing=None):
        sec = Section(self, name, bars, meter, tempo, level, levels, volume, filt, swing)
        self.timeline.append(sec)
        return sec

    def document(self):
        voices = []
        for role, vid in sorted(self.role_voice.items(), key=lambda kv: kv[1]):
            v = {"id": vid, "name": role}
            v.update(self.voice_extra.get(vid, {}))
            pats = self.patterns[vid]
            if "follow" in v or "echo" in v or "unison" in v:
                pass
            else:
                v["patterns"] = pats if pats else {"rest": {"groove": "-"}}
            voices.append(v)
        return {
            "sidwave": 1.5, "title": self.title, "author": self.author, "tempo": self.tempo, "mode": "PAL",
            "meter": self.meter, "cpu": "turbo", "sids": self.sids, "instruments": self.instruments,
            **({"kit": self.kit} if getattr(self, "kit", None) else {}),
            "voices": voices, "timeline": [s.entry() for s in self.timeline],
        }


class Section:
    def __init__(self, score, name, bars, meter, tempo, level, levels, volume, filt, swing):
        self.score, self.name, self.bars = score, name, bars
        self.meter = meter if meter is not None else score.meter
        self.tempo, self.level, self.levels, self.volume, self.filt, self.swing = tempo, level, levels, volume, filt, swing
        self.layers = {}

    @property
    def bar_beats(self) -> F:
        m = self.meter
        if isinstance(m, int):
            return F(m)
        n, d = str(m).split("/")
        return F(int(n) * 4, int(d))

    def part(self, role, line, unit=F(1), transpose=0, fx=None, check=True, inst=None):
        """Give a role an explicit line for this section (string notation or event list)."""
        events = parse_line(line, unit) if isinstance(line, str) else line
        if inst:
            events = [(t + "@" + inst if re.fullmatch(r"/?[A-G][#b]?-?\d!?", t) else t, d) for t, d in events]
        total = line_beats(events)
        need = self.bar_beats * self.bars
        if check and total != need:
            raise ValueError(f"section {self.name} role {role}: line lasts {total} beats, section needs {need}")
        length, groove = to_groove(events, self.bar_beats, transpose, frame=getattr(self.score, 'frame', None))
        vid = self.score.role_voice[role]
        self.score.count += 1
        pname = f"p{self.score.count}"
        pat = {"length": length, "groove": groove}
        if fx:
            pat["fx"] = fx
        self.score.patterns[vid][pname] = pat
        self.layers[f"v{vid}"] = pname
        return self

    def entry(self):
        e = {"section": self.name, "bars": self.bars}
        if self.meter != self.score.meter:
            e["meter"] = self.meter
        if self.tempo is not None:
            e["tempo"] = self.tempo
        for k in ("level", "levels", "volume", "swing"):
            v = getattr(self, k)
            if v is not None:
                e[k] = v
        if self.filt is not None:
            e["filter"] = self.filt
        e["layers"] = self.layers if self.layers else {}
        return e
