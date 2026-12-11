#!/usr/bin/env python3
"""Shared toolkit for the full cycle: score setup and the SID idiom helpers.

Every region module in music/regions/ imports this, defines its own instruments (music/instruments.py builders,
names `rNN_*`), adds its blocks to P in order with P.block(...) and fills them with lines. The master
(music/cycle.py) emits them into one Score. Melodies are note strings "Note:beats ..." (quarter = 1 beat); chords
are "Symbol:beats ..." progressions. Each block may have its own grid tempo (`fpb`, frames per beat).

Idiom helpers (all return note strings or event lists that Block.line accepts):
- arp_line(): voice-led chord arpeggios on one gate per chord (`speed` frames per step): 1 frame is a timbre,
  2-4 a shimmer, fpb/4 a sixteenth figure, fpb/2 an eighth-note accompaniment;
- held_arp(): one arpeggio table for a whole span (a pedal chord, a drone, an organ mixture);
- delayed(), canon(): a line shifted in time (and pitch) for stereo doubles and real canons;
- hocket(): one line distributed over several voices, note by note;
- augment(), sequence(), transpose(), octave(), place(), pedal(), split_at().
"""
import os
import re
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml  # noqa: E402
from arrange import Score, grid_tempo, progression, voice_progression, midi, name, bass_of, parse_chord, arp_token  # noqa: E402,F401
from instruments import ROLES, SIDS, INSTRUMENTS, LEVELS, FILTERED_VOICES, QUIET_SIDS, harsh  # noqa: E402
from expr import Piece, to_abs, from_abs, sounding_per_chord  # noqa: E402,F401
from arrange import parse_line  # noqa: E402

FPB = 44
S = Score("Christmas After Dark", "sid-noel", grid_tempo(FPB), ROLES, INSTRUMENTS, SIDS)
for role in ROLES:
    if role in ("percL", "percR", "kick"):
        S.voice_opts(role, instrument="plain", level=LEVELS[role], role="drums")
    else:
        S.voice_opts(role, instrument="plain", level=LEVELS.get(role, 10))
# Socket SID 9 (padR1-3) is no longer a detuned unison of SID 8 (release 1.0.2, docs/reviews/multisid-1.0.1.md: it
# added nothing independent); regions score it with optional lines of its own.
# No automatic echo voices (2026-12-05, docs/reviews/timbre-lab.md): delayed, detuned copies of a vibrato lead beat
# against it. Regions write echoes as ordinary delayed lines where they want them (kit.delayed).

P = Piece(FPB, seed=1225)
st = {}
SONG_BLOCKS = []   # index (in P.blocks) of the first block of every song; the cycle loop marks it (mark_song)


def mark_song():
    """Called before a region (song) adds its blocks: its first block is a song start, which sampler hits may
    not sound across (music/digi.py) and the song skip seeks to (tools/seek_table.py)."""
    SONG_BLOCKS.append(len(P.blocks))


# ---------------------------------------------------------------------------------------------------------------------
# Lines

def beats_of(line):
    return sum(F(t.rsplit(":", 1)[1]) for t in line.split())


def place(total, *items):
    """A line of `total` beats with phrases at given beat positions: place(48, (12, "G4:3 F4:3"), (36, ...))."""
    out, pos = [], F(0)
    for start, line in sorted(items, key=lambda it: F(it[0])):
        start = F(start)
        if start < pos:
            raise ValueError(f"phrase at beat {start} overlaps the previous one (ends {pos})")
        if start > pos:
            out.append(f"r:{start - pos}")
        if line:
            out.append(line)
        pos = start + (beats_of(line) if line else 0)
    if pos > total:
        raise ValueError(f"line ends at beat {pos}, block has {total}")
    if pos < total:
        out.append(f"r:{total - pos}")
    return " ".join(out)


def split_at(line, beats):
    """Split a note string at a beat position that falls on a note boundary."""
    toks, pos = line.split(), F(0)
    for i, tok in enumerate(toks):
        if pos == beats:
            return " ".join(toks[:i]), " ".join(toks[i:])
        pos += F(tok.rsplit(":", 1)[1])
    if pos == beats:
        return line, ""
    raise ValueError("no note boundary at that beat")


def _map_notes(line, fn):
    out = []
    for tok in line.split():
        if ":" not in tok:              # slur marks "(" and ")" (resolved by idiom.slur)
            out.append(tok)
            continue
        n, d = tok.rsplit(":", 1)
        if n in ("r", "~", "-"):
            out.append(tok)
            continue
        base, _, inst = n.partition("@")
        out.append(f"{fn(base)}{'@' + inst if inst else ''}:{d}")
    return " ".join(out)


def transpose(line, k):
    """Transpose a note string by k semitones (rests and ties unchanged)."""
    return _map_notes(line, lambda n: name(midi(n) + k))


def octave(line, k):
    return transpose(line, 12 * k)


def with_inst(line, inst):
    return _map_notes(line, lambda n: f"{n}@{inst}")


def augment(line, k):
    """All durations multiplied by k (k = 2: augmentation, k = 1/2: diminution)."""
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        out.append(f"{n}:{F(d) * F(k)}")
    return " ".join(out)


def sequence(line, steps):
    """The line repeated at each transposition in `steps` (semitones), one after the other."""
    return " ".join(transpose(line, s) for s in steps)


def delayed(line, beats, k=0, total=None):
    """The line `beats` later (and k semitones away), cut to the original length (or `total`)."""
    total = F(total) if total is not None else beats_of(line)
    body = transpose(line, k) if k else line
    return cut(place(F(beats) + beats_of(body), (beats, body)), total) if F(beats) + beats_of(body) >= total \
        else place(total, (beats, body))


def _cut(line, beats):
    """Cut a line at `beats` (shortening a note that crosses it)."""
    out, pos = [], F(0)
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        d = F(d)
        if pos >= beats:
            break
        if pos + d > beats:
            d = beats - pos
        out.append(f"{n}:{d}")
        pos += d
    return " ".join(out), pos


def cut(line, beats):
    return _cut(line, F(beats))[0]


def canon(line, delays, intervals, total=None):
    """Canon voices: the line entering after each delay (beats) at each interval (semitones)."""
    return [delayed(line, d, k, total) for d, k in zip(delays, intervals)]


def hocket(line, n, order=None):
    """Distribute the notes of a line over n voices: note i goes to voice order[i % len(order)]; each voice holds
    its note for its written length and rests otherwise."""
    order = order or list(range(n))
    outs = [[] for _ in range(n)]
    k = 0
    for tok in line.split():
        nm, d = tok.rsplit(":", 1)
        if nm in ("r", "~"):
            for o in outs:
                o.append(f"r:{d}")
            continue
        v = order[k % len(order)]
        for j, o in enumerate(outs):
            o.append(tok if j == v else f"r:{d}")
        k += 1
    return [" ".join(o) for o in outs]


def pedal(note, beats, every=None, inst=None):
    """A held pedal note, re-struck every `every` beats if given."""
    tag = f"@{inst}" if inst else ""
    if not every:
        return f"{note}{tag}:{beats}"
    beats, every = F(beats), F(every)
    out, pos = [], F(0)
    while pos < beats:
        d = min(every, beats - pos)
        out.append(f"{note}{tag}:{d}")
        pos += d
    return " ".join(out)


def rest(beats):
    return f"r:{beats}"


# ---------------------------------------------------------------------------------------------------------------------
# Arpeggios: the SID's way to sound a chord on one oscillator

SHAPES = {
    "up": lambda n: list(range(n)),
    "down": lambda n: list(range(n))[::-1],
    "updown": lambda n: list(range(n)) + list(range(n - 2, 0, -1)),
    "outside": lambda n: [0, n - 1] + list(range(1, n - 1)),          # low, high, then the inner tones
    "inner": lambda n: list(range(1, n)) + [0],
}


def voiced(prog, n, lo, hi, key=None, drop_root=True, avoid=None):
    """Voice-led voicings (low to high) of a progression; consecutive chords keep common tones and move the rest
    by the smallest steps, so the same slot carries the same voice. `key` keeps the voicing state across calls."""
    items = progression(prog)
    prev = st.get(key) if key else None
    v = []
    for k, (sym, d) in enumerate(items):
        if sym == "r":
            v.append((sym, d, None))
            continue
        for widen in (0, 3, 6, 12):     # a chord with few tones may need a wider range for n distinct notes
            try:
                notes = voice_progression([(sym, d)], n, midi(lo) - widen // 2, midi(hi) + widen, start=prev,
                                          drop_root=drop_root, avoid=[avoid[k]] if avoid else None)[0][2]
                break
            except ValueError:
                if widen == 12:
                    raise
        v.append((sym, d, notes))
        prev = notes
    last = [x[2] for x in v if x[2] is not None]
    if key and last:
        st[key] = last[-1]
    return v


def arp_line(prog, n=3, lo="C4", hi="C6", speed=3, inst=None, shape="up", key=None, drop_root=True,
             pattern=None, extra=(), avoid=None):
    """A chord arpeggio per chord of `prog`: the voiced tones in `shape` order (or `pattern`, indices into the
    voicing; -1 = the bass note an octave below the lowest tone), `speed` frames per step. `extra` adds fixed
    offsets in semitones above the top tone (e.g. (12,) for a sparkle). Rests in prog give rests."""
    out = []
    for sym, beats, notes in voiced(prog, n, lo, hi, key=key, drop_root=drop_root, avoid=avoid):
        if notes is None:
            out.append(f"r:{beats}")
            continue
        tones = list(notes) + [notes[-1] + e for e in extra]
        idx = pattern or SHAPES[shape](len(tones))
        seq = []
        for i in idx:
            if i < 0:                       # -1: the bass note (C2-B2), -2: an octave lower
                seq.append(bass_of(sym, 36) + 12 * (i + 1))
            else:
                seq.append(tones[i % len(tones)])
        seq = [m - 12 if m > 96 else m for m in seq]      # arpeggio tables reach C7 at most (offset 48 from C3)
        tok = arp_token(0, [m - 48 for m in seq], speed)
        out.append(f"{tok}{'@' + inst if inst else ''}:{beats}")
    return " ".join(out)


def held_arp(notes, beats, speed=1, inst=None):
    """One arpeggio over explicit notes for `beats`: a drone chord, an organ mixture, a frozen cluster."""
    tok = arp_token(0, [midi(x) - 48 for x in notes], speed)
    return f"{tok}{'@' + inst if inst else ''}:{beats}"


def counter_line(prog, lo, hi, against=(), rhythm=None, prefer=(3, 4, 10, 11, 2), start=None, inst=None,
                 leap=7):
    """A counter-melody from the chord tones: per chord, notes on `rhythm` (list of durations per chord, or one
    note per chord), each the chord tone nearest the previous note (guide tones and ninths first), never a
    unison or semitone against a note of the `against` lines sounding at its start, at most `leap` semitones
    from the previous note when possible."""
    items = progression(prog)
    mel = []
    for a in against:
        mel += to_abs(parse_line(a))[0]
    prev = midi(start) if start else (midi(lo) + midi(hi)) // 2
    t, out = F(0), []
    tag = f"@{inst}" if inst else ""
    for k, (sym, beats) in enumerate(items):
        if sym == "r":
            out.append(f"r:{beats}")
            t += beats
            continue
        root, ivs, _ = parse_chord(sym)
        durs = rhythm[k % len(rhythm)] if rhythm else [beats]
        if sum(F(x) for x in durs) != beats:
            durs = [beats]
        for d in durs:
            d = F(d)
            sounding = {midi(tok.split("@")[0].lstrip("/").rstrip("!")) for s0, dd, tok in mel
                        if s0 < t + d and t < s0 + dd and not tok.startswith("ARP")}
            good = [(root + i) % 12 for i in ivs if i % 12 in prefer] or [(root + i) % 12 for i in ivs]
            alln = [(root + i) % 12 for i in ivs]

            def ok(n):
                return all(abs(n - m) % 12 not in (1, 11) and n != m for m in sounding)
            cands = [n for n in range(midi(lo), midi(hi) + 1) if n % 12 in good and ok(n) and n != prev]
            cands = cands or [n for n in range(midi(lo), midi(hi) + 1) if n % 12 in alln and ok(n)]
            if not cands:
                out.append(f"r:{d}")        # nothing fits against the other lines: breathe
                t += d
                continue
            near = [n for n in cands if abs(n - prev) <= leap] or cands
            n = min(near, key=lambda c: (abs(c - prev), c))
            out.append(f"{name(n)}{tag}:{d}")
            prev = n
            t += d
    return " ".join(out)


def inner_voices(prog, n, lo, hi, against=(), key=None, inst=None, rhythm=None):
    """n held inner voices (low to high) for a progression, voice-led, avoiding semitones against the given lines.
    Returns n note strings. `rhythm` (durations per chord) re-strikes the chord within it."""
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    v = voiced(prog, n, lo, hi, key=key, avoid=avoid)
    tag = f"@{inst}" if inst else ""
    lines = [[] for _ in range(n)]
    for k, (sym, beats, notes) in enumerate(v):
        durs = [F(x) for x in rhythm[k % len(rhythm)]] if rhythm else [beats]
        if sum(durs) != beats:
            durs = [beats]
        for j in range(n):
            for d in durs:
                lines[j].append(f"r:{d}" if notes is None else f"{name(notes[j])}{tag}:{d}")
    return [" ".join(x) for x in lines]


def chord_tones(sym):
    root, ivs, bass = parse_chord(sym)
    return root, [(root + i) % 12 for i in ivs], bass


def bass_line(prog, octave_lo=31, inst=None):
    """The bass note of each chord (slash bass if given), held for the chord."""
    tag = f"@{inst}" if inst else ""
    out = []
    for sym, d in progression(prog):
        out.append(f"r:{d}" if sym == "r" else f"{name(bass_of(sym, octave_lo))}{tag}:{d}")
    return " ".join(out)


# ---------------------------------------------------------------------------------------------------------------------
# Emit, with the instrument lint

VOICE_DELAY = {"lead2": 1}   # the second lead sits a frame behind the beat

# True once the SIDWave player handles padL1-3 (unison sources) and the lead's echo followers in dense blocks
# (docs/reviews/sidwave-player-bug.md, fixed in SIDWave 0.11.1). Regions 4, 5, 9 and 10 then use their fuller
# original textures; with False they use the workarounds that verified with SIDWave 0.11.0.
FULL_TEXTURES = True


def lint_instruments(doc):
    """Refuse instruments that would start harshly on an unfiltered voice of a loud SID (see instruments.harsh)."""
    insts = doc["instruments"]
    bad = set()
    for v in doc["voices"]:
        vid = v["id"]
        if vid in FILTERED_VOICES or (vid - 1) // 3 in QUIET_SIDS or "patterns" not in v:
            continue
        for p in v["patterns"].values():
            g = p["groove"]
            toks = g if isinstance(g, list) else g.split()
            for t in toks:
                name_ = t.get("inst") if isinstance(t, dict) else (t.split("@", 1)[1] if "@" in str(t) else None)
                name_ = name_ or v.get("instrument")
                if name_ and harsh(insts.get(name_, {})):
                    bad.add((v["name"], name_))
    if bad:
        raise ValueError(f"harsh attack on an unfiltered voice: {sorted(bad)}")


def _instruments_in_region_order(instruments: dict) -> dict:
    """Shared instruments first, then each region's own ("rNN_...") in region order, each group in definition order.

    Region modules register their instruments when they are imported, so the plain dictionary order depended on which
    module a process imported first (a test that reads a melody constant imports Region 10 before Region 2). The
    score must not depend on that."""
    def region(key):
        m = re.match(r"r(\d\d)_", key)
        return int(m.group(1)) if m else 0
    return dict(sorted(instruments.items(), key=lambda kv: region(kv[0])))


def emit(out_name="master.yaml", header=""):
    P.emit(S)
    build_dir = os.environ.get("SIDNOEL_BUILD_DIR") or Path(__file__).resolve().parent.parent / "build"
    out = Path(build_dir) / out_name
    out.parent.mkdir(exist_ok=True)
    doc = S.document()
    doc["instruments"] = _instruments_in_region_order(doc["instruments"])
    lint_instruments(doc)
    import digi
    digi.add_to_score(doc, P, SONG_BLOCKS)
    out.write_text(header + yaml.safe_dump(doc, sort_keys=False, width=200, allow_unicode=True))
    seconds = sum(float(b.frames) for b in P.blocks) / (985248 / 19656)
    delays = {ROLES[r]: d for r, d in VOICE_DELAY.items()}
    (out.parent / "voice-delay.txt").write_text(",".join(f"{v}:{d}" for v, d in sorted(delays.items())) + "\n")
    print(f"{out}: {len(S.timeline)} sections, ~{seconds:.0f} s")
    digi.emit(out.parent, out_name, P, SONG_BLOCKS)
