#!/usr/bin/env python3
"""Shared toolkit for the full cycle: score setup, instrument assignment and the composition helpers.

Every region module in music/regions/ imports this, adds its blocks to P in order with P.block(...), and the
master (music/cycle.py) emits them into one Score. Melodies are note strings "Note:beats ..." (quarter = 1 beat);
chords are "Symbol:beats ..." progressions voiced by tools/arrange.py. Tempo is fixed at 44 frames per beat
(68.35 BPM) for the whole cycle; faster feels come from subdivision, not tempo.
"""
import os
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml  # noqa: E402
from arrange import Score, grid_tempo, progression, voice_progression, midi, name, bass_of, parse_chord, arp_token  # noqa: E402
from instruments import ROLES, SIDS, INSTRUMENTS, KIT, LEVELS  # noqa: E402
from expr import Piece, rolled_keys, to_abs, from_abs, sounding_per_chord
from arrange import parse_line  # noqa: E402

FPB = 44
S = Score("Christmas After Dark", "sid-noel", grid_tempo(FPB), ROLES, INSTRUMENTS, SIDS)
S.kit = KIT
DEFAULT_INST = {
    "keysL1": "shimmer", "keysR1": "shimmer", "keysL3": "shimmer", "keysR3": "shimmer",
    **{f"padL{i}": "pwmpad" for i in (1, 2, 3)},
    "pluckL1": "nylon", "pluckL2": "nylon", "pluckR1": "nylon", "pluckR2": "nylon",
    "wind": "reed", "brass": "brass", "bellL": "bell", "bellR": "bell", "vib": "vibes",
    "bass": "upright", "lead": "chiplead", "lead2": "vox", "atmos": "pwmpad",
}
for role, inst in DEFAULT_INST.items():
    S.voice_opts(role, instrument=inst, level=LEVELS.get(role, 10))
for role in ("percL", "percR", "kick"):
    S.voice_opts(role, level=LEVELS[role], role="drums")
for i in (1, 2, 3):  # optional socket SID 9: detuned doubling of the strings
    S.voice_opts(f"padR{i}", unison={"voice": ROLES[f"padL{i}"], "detune": 7 if i != 2 else -6})
S.voice_opts("echo", echo={"voice": ROLES["lead2"], "delay": 33, "volume": 0.3, "detune": 5})
# Ping-pong echoes of the melody on the keyboard SIDs (filtered there, so they sit behind the melody).
S.voice_opts("keysL2", echo={"voice": ROLES["lead"], "delay": 22, "volume": 0.4, "detune": -4})
S.voice_opts("keysR2", echo={"voice": ROLES["lead"], "delay": 44, "volume": 0.3, "detune": 4})

P = Piece(FPB, seed=1225)
KEYS = ["keysL1", "keysR1", "keysL2", "keysR2", "keysL3", "keysR3"]  # low -> high, alternating sides
PADS = ["padL1", "padL2", "padL3"]
st = {}


def keys(b, prog, rhythms, n=4, lo="E3", hi="Bb4", roll=1, spread=1, against=()):
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    lines, st["keys"] = rolled_keys(P, prog, rhythms, n, lo, hi, start=st.get("keys"), roll=roll, spread=spread,
                                    unit=F(1), avoid=avoid)
    st["keys_lines"] = (prog, lines)
    for k, ln in enumerate(lines):
        b.line(KEYS[k], ln)
    for k in range(n, 6):
        b.line(KEYS[k], [("r", b.beats)])


def arp_keys(b, prog, n=4, lo="Ab3", hi="Eb5", speeds=(2, 3), roles=("keysL1", "keysR1"), octave=0, against=(),
             key="arp_keys", min_beats=0):
    """C64 chord arpeggios: the same voicing on a left and a right voice, opposite tone order, different speeds."""
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    v = voice_progression(progression(prog), n, midi(lo), midi(hi), start=st.get(key), avoid=avoid)
    st[key] = [x for x in v if x[2] is not None][-1][2]
    left, right = [], []
    for sym, beats, notes in v:
        if notes is None:
            left.append(("r", beats)); right.append(("r", beats)); continue
        if beats < min_beats and left and left[-1][0] != "r":
            # short passing chords: the previous arpeggio keeps sounding (fewer SIDWave instrument variants)
            left[-1] = (left[-1][0], left[-1][1] + beats); right[-1] = (right[-1][0], right[-1][1] + beats)
            continue
        pc = notes[0] % 12
        root3 = 48 + pc
        offs = [x - root3 + 12 * octave for x in notes]
        left.append((arp_token(pc, offs, speeds[0]), beats))
        right.append((arp_token(pc, offs[::-1], speeds[1]), beats))
    b.line(roles[0], left)
    b.line(roles[1], right)


def sparkle(b, prog, against=()):
    """High, soft arpeggio layer an octave above the main one (sockets-free: keysL3/keysR3 on SIDs 1 and 5)."""
    arp_keys(b, prog, n=3, lo="Db4", hi="Ab5", speeds=(1, 1), roles=("keysL3", "keysR3"), against=against,
             key="sparkle", min_beats=2)


def ostinato(b, prog, unit=F(3, 4), roles=("pluckL1", "pluckR2"), lo="Ab3", hi="Ab4"):
    """Dotted-eighth broken chords alternating left/right: a 3-against-4 cross rhythm under the melody."""
    arp_pair(b, prog, roles=roles, pattern=(0, 2, 1, 3, 1, 2), lo=lo, hi=hi, unit=unit)


def pads(b, prog, lo="F3", hi="F4", against=()):
    items = progression(prog)
    lines_against = [parse_line(a) for a in against]
    kl = st.get("keys_lines")
    if kl and sum(d for _, d in progression(kl[0])) == sum(d for _, d in items):
        lines_against += kl[1]
    avoid = sounding_per_chord(prog, lines_against) if lines_against else None
    lines, st["pads"] = rolled_keys(P, prog, [f"x:{d}" for _, d in items if _ != "r"], 3, lo, hi,
                                    start=st.get("pads"), roll=0, spread=0, unit=F(1), avoid=avoid)
    for k, ln in enumerate(lines):
        b.line(PADS[k], ln)


def two_feel(prog, approach=0.5, meter=4):
    """Upright bass: root, then fifth or a chromatic approach to the next root; long notes in 3/4."""
    items = progression(prog)
    out = []
    for i, (sym, beats) in enumerate(items):
        if sym == "r":
            out.append(("r", beats))
            continue
        r = bass_of(sym, 31)  # G1..F#2
        fifth = r + 7 if r + 7 <= 45 else r - 5
        nxt = bass_of(items[(i + 1) % len(items)][0], 31) if items[(i + 1) % len(items)][0] != "r" else r
        if beats >= 4:
            if P.rng.random() < approach:
                root_pc, ivs, _ = parse_chord(sym)
                pcs = {(root_pc + i) % 12 for i in ivs}
                cands = [nxt + 1, nxt - 1, nxt + 2, nxt - 2, nxt + 7 - 12]
                ok = [c for c in cands if not any((c - q) % 12 in (1, 11) for q in pcs)]
                appr = (ok or [fifth])[0] if P.rng.random() < 0.6 else (ok or [fifth])[-1]
                out += [(name(r), F(2)), (name(fifth), F(1)), (name(appr), beats - 3)]
            else:
                out += [(name(r), F(2)), (name(fifth), beats - 2)]
        elif beats == 3:
            out += [(name(r), F(2)), (name(fifth), F(1))] if P.rng.random() < 0.4 else [(name(r), F(3))]
        else:
            out.append((name(r), beats))
    return out


def arp_pair(b, prog, roles=("pluckL2", "pluckR1"), pattern=(0, 2, 1, 3, 2, 1), lo="Db3", hi="Ab4", unit=F(1, 2)):
    """Broken chords in eighths shared by two guitars: even eighths left, odd eighths right; notes ring."""
    v = voice_progression(progression(prog), 4, midi(lo), midi(hi), start=st.get("arp"))
    st["arp"] = v[-1][2]
    left, right = [], []
    k = 0
    for sym, beats, notes in v:
        pos = F(0)
        while pos < beats:
            d = min(unit, beats - pos)
            note = name(notes[pattern[k % len(pattern)]])
            (left if k % 2 == 0 else right).append((note, d))
            (right if k % 2 == 0 else left).append(("r", d))
            pos += d
            k += 1
    b.line(roles[0], P.humanize(left, 1))
    b.line(roles[1], P.humanize(right, 1))


def rest(b, *roles):
    for r in roles:
        b.line(r, [("r", b.beats)])




def guide_line(prog, lo="Db4", hi="Bb4", against=None):
    """Counter-melody from guide tones: per chord the third or seventh nearest the previous note, avoiding a
    unison or semitone with the melody note sounding at the chord's start."""
    items = progression(prog)
    mel = to_abs(parse_line(against))[0] if against else []
    prev, t, out = midi(lo) + 5, F(0), []
    for sym, beats in items:
        if sym == "r":
            out.append(("r", beats)); t += beats; continue
        root, ivs, _ = parse_chord(sym)
        pcs = [(root + i) % 12 for i in ivs if i % 12 in (3, 4, 10, 11, 2, 9)] or [(root + ivs[1]) % 12]
        m = next((n for s, d, n in mel if s <= t < s + d), None)
        cands = [n for n in range(midi(lo), midi(hi) + 1) if n % 12 in pcs
                 and (m is None or (abs(n - midi(m)) % 12) not in (0, 1, 11))]
        n = min(cands or [prev], key=lambda c: (abs(c - prev), c))
        out.append((name(n), beats)); prev = n; t += beats
    return out


def music_box(*phrases):
    return " ".join(phrases)


def split_at(line, beats):
    """Split a note string at a beat position that falls on a note boundary."""
    toks, pos = line.split(), F(0)
    for i, tok in enumerate(toks):
        if pos == beats:
            return " ".join(toks[:i]), " ".join(toks[i:])
        pos += F(tok.split(":")[1])
    raise ValueError("no note boundary at that beat")




def octave(line, k):
    out = []
    for tok in line.split():
        n, d = tok.split(":")
        if n in ("r", "~"):
            out.append(tok); continue
        out.append(f"{name(midi(n) + 12 * k)}:{d}")
    return " ".join(out)




def transpose(line, k):
    """Transpose a note string by k semitones (rests and ties unchanged)."""
    out = []
    for tok in line.split():
        n, d = tok.split(":")
        out.append(tok if n in ("r", "~", "-") else f"{name(midi(n) + k)}:{d}")
    return " ".join(out)


def beats_of(line):
    return sum(F(t.split(":")[1]) for t in line.split())


VOICE_DELAY = {"keysR1": 1, "keysL2": 1, "keysR2": 2, "keysL3": 2, "keysR3": 3,
               "lead": 1, "lead2": 2, "vib": 1, "brass": 1, "wind": 1, "pluckR1": 1, "bellR": 1}


def emit(out_name="master.yaml"):
    P.emit(S)
    build_dir = os.environ.get("SIDNOEL_BUILD_DIR") or Path(__file__).resolve().parent.parent / "build"
    out = Path(build_dir) / out_name
    out.parent.mkdir(exist_ok=True)
    out.write_text(yaml.safe_dump(S.document(), sort_keys=False, width=200, allow_unicode=True))
    beats = sum(float(s.bar_beats) * s.bars for s in S.timeline)
    delays = {ROLES[r]: d for r, d in VOICE_DELAY.items()}
    (out.parent / "voice-delay.txt").write_text(",".join(f"{v}:{d}" for v, d in sorted(delays.items())) + "\n")
    print(f"{out}: {len(S.timeline)} sections, {beats:.0f} beats, ~{beats * FPB / (985248 / 19656):.0f} s")
