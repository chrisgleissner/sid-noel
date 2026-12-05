#!/usr/bin/env python3
"""Christmas After Dark, reference v4: carol-driven (Jingle Bells, Deck the Halls, Silent Night, Joy to the World).

User feedback on v2/v3: "not getting Christmas vibes ... too generic". Every block is now built on a public-domain
Christmas melody, quoted clearly, reharmonised, passed between instruments, with guide-tone counter-melodies.
Sound: C64 chord arpeggios, PWM pads, filtered ping-pong echoes, per-SID filter motion (see docs/DIRECTION.md).
"""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml  # noqa: E402
from arrange import Score, grid_tempo, progression, voice_progression, midi, name, bass_of, parse_chord, arp_token  # noqa: E402
from legacy_instruments import ROLES, SIDS, INSTRUMENTS, KIT, LEVELS  # noqa: E402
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


# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain Christmas melodies in D-flat, quarter note = 1 beat (68 BPM: calm, ballad feel).

# Jingle Bells (Pierpont, 1857), chorus.
JB = ("F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4 "
      "Gb5:1 Gb5:1 Gb5:1.5 Gb5:0.5 Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 F5:1 Eb5:1 Eb5:1 F5:1 Eb5:2 Ab5:2 "
      "F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4 "
      "Gb5:1 Gb5:1 Gb5:1 Gb5:1 Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 Ab5:1 Ab5:1 Gb5:1 Eb5:1 Db5:4")
def split_at(line, beats):
    """Split a note string at a beat position that falls on a note boundary."""
    toks, pos = line.split(), F(0)
    for i, tok in enumerate(toks):
        if pos == beats:
            return " ".join(toks[:i]), " ".join(toks[i:])
        pos += F(tok.split(":")[1])
    raise ValueError("no note boundary at that beat")


JB_A, JB_B = split_at(JB, 32)
JB_PROG = ("Dbmaj9:4 Bbm9:4 Gbmaj9:2 Ab13sus4:2 Dbmaj9:2 Db9:2 Gbmaj9:4 Ebm9:4 Dbmaj9/F:2 Eb9:2 Ab13sus4:2 Ab13:2 "
           "Dbmaj9:4 Fm7:2 Bbm9:2 Gbmaj9:2 Ab13sus4:2 Dbmaj9/F:2 Bbm9:2 Gbmaj7#11:4 Ebm9:2 Fm7:2 "
           "Gbmaj9/Ab:2 Ab13:2 Dbmaj9:4")


def octave(line, k):
    out = []
    for tok in line.split():
        n, d = tok.split(":")
        if n in ("r", "~"):
            out.append(tok); continue
        out.append(f"{name(midi(n) + 12 * k)}:{d}")
    return " ".join(out)


# Deck the Halls (Welsh traditional).
DECK = ("Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Eb4:0.5 F4:0.5 Gb4:0.5 Eb4:0.5 F4:1.5 Eb4:0.5 "
        "Db4:1 C4:1 Db4:2 "
        "Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Eb4:0.5 F4:0.5 Gb4:0.5 Eb4:0.5 F4:1.5 Eb4:0.5 "
        "Db4:1 C4:1 Db4:2 "
        "Eb4:1.5 F4:0.5 Gb4:1 Eb4:1 F4:1.5 Gb4:0.5 Ab4:1 Eb4:1 F4:0.5 G4:0.5 Ab4:1 Bb4:0.5 C5:0.5 Db5:1 "
        "C5:1 Bb4:1 Ab4:2 "
        "Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Bb4:0.5 Bb4:0.5 Bb4:0.5 Bb4:0.5 Ab4:1.5 Gb4:0.5 "
        "F4:1 Eb4:1 Db4:2")
DECK_PROG = ("Dbmaj9:2 Ab9sus4:2 Dbmaj9:2 Bbm9:2 Ebm9:2 Ab13sus4:2 Gbmaj9/Ab:2 Dbmaj9:2 "
             "Dbmaj9:2 Fm7:2 Gbmaj9:2 Bbm9:2 Ebm9:2 Ab13:2 Dbmaj9:4 "
             "Ab13sus4:4 Dbmaj9/F:2 Ab13sus4:2 Eb9:2 Ab13:2 Fm9:2 Ab13:2 "
             "Dbmaj9:2 Ab9sus4:2 Bbm9:2 Gbmaj9:2 Gbmaj9:2 Ab13sus4:2 Gbmaj9/Ab:2 Dbmaj9:2")

# Joy to the World (Handel arr. Mason, 1839), first two phrases.
JOY = "Db5:2 C5:1.5 Bb4:0.5 Ab4:3 Gb4:1 F4:2 Eb4:2 Db4:3 Ab4:1 Bb4:3 Bb4:1 C5:3 C5:1 Db5:8"
JOY_PROG = "Dbmaj9:2 Gbmaj7#11/Bb:2 Fm9:2 Ab13sus4:2 Dbmaj9/F:2 Ebm9:2 Gbmaj9:2 Ab13sus4:2 Ebm9:4 Fm9:2 Ab13:2 Dbmaj9:4 Gbmaj7#11/Db:4"

# Silent Night (Gruber, 1818) in D-flat, 3/4.
SN_MEL = ("Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 C5:3 Db5:2 Db5:1 Ab4:3 "
          "Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 "
          "Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 Gb5:1.5 Eb5:0.5 C5:1 Db5:3 F5:3 Db5:1.5 Ab4:0.5 F4:1 "
          "Ab4:1.5 Gb4:0.5 Eb4:1 Db4:3 ~:3")
SN_PROG = ("Dbmaj9:3 Bbm9:3 Gbmaj9:3 Dbmaj9/F:3 Ab9sus4:3 Ab13:3 Gbmaj7#11:3 Fm7:3 "
           "Gbmaj9:3 Ebm9:3 Dbmaj9/Ab:3 Bbm9:3 Gbmaj7#11:3 Ebm11:3 Fm7:3 Bbm9:3 "
           "Ab9sus4:3 Ab13:3 Gbmaj9:3 Dbmaj9/F:3 Ebm9:3 Ab13sus4:3 Gbmaj7#11:3 Dbmaj9:3")

INTRO_PROG = "Dbmaj9:4 Gbmaj7#11/Bb:4 Dbmaj9:4 Gbmaj9/Ab:4 Dbmaj9:4 Gbmaj7#11/Bb:4 Ebm9:4 Gbmaj9/Ab:4"
# "Jingle bells, jingle bells" and "jingle all the way" as a music box, far away.
INTRO_BELLS_L = "r:8 F6:1 F6:1 F6:2 F6:1 F6:1 F6:2 r:8 F6:1 Ab6:1 Db6:1.5 Eb6:0.5 F6:4"
INTRO_BELLS_R = "r:20 F5:1 F5:1 F5:2 r:8"
OUTRO_PROG = INTRO_PROG

# ---------------------------------------------------------------------------------------------------------------------
# Blocks

b = P.block("intro", 8)
arp_keys(b, INTRO_PROG, speeds=(3, 4))
b.fcurve("sid1", (0, -300), (8, -100)).fcurve("sid5", (0, -250), (6, 100), (8, 0)).fcurve("sid8", (2, -300), (8, 50))
pads(b, "r:8 " + " ".join(INTRO_PROG.split()[2:]))
b.line("bellL", INTRO_BELLS_L, human=1)
b.line("bellR", INTRO_BELLS_R, human=1)
b.line("percR", "r:16 " + "z:0.5 r:0.5 " * 16, human=1)
b.dyn(KEYS, (0, 6), (8, 8)).dyn(PADS, (2, 2), (8, 6)).dyn("percR", (4, 2), (8, 4))

b = P.block("jingle", 16)
arp_keys(b, JB_PROG, against=[JB])
b.fcurve("sid1", (0, -100), (8, 150), (16, 0)).fcurve("sid5", (0, -50), (6, 200), (12, 0), (16, 100))
b.fcurve("sid8", (0, -200), (12, 200), (16, 0))
pads(b, JB_PROG, against=[JB])
b.line("lead", octave(JB, -1), human=1)
b.line("bass", two_feel(JB_PROG))
b.line("percR", "z:0.5 z:0.5 r:0.5 z:0.5 " * 32, human=1)
b.line("bellR", "r:15 Ab5:0.5 Bb5:0.5 C6:16 r:32")
b.dyn("lead", (0, 9), (4, 11), (8, 9), (12, 12), (16, 9)).dyn(KEYS, (0, 7), (12, 9), (16, 8))
b.dyn("bass", (0, 9), (16, 10)).dyn("percR", (0, 3), (12, 5), (16, 3)).dyn(PADS, (0, 4), (12, 7), (16, 6))

b = P.block("deck", 16)
DECK_HI = octave(DECK, 1)
arp_keys(b, DECK_PROG, against=[DECK_HI], speeds=(2, 2))
sparkle(b, DECK_PROG, against=[DECK_HI])
ostinato(b, DECK_PROG)
b.fcurve("sid1", (0, 0), (8, 250), (16, 50)).fcurve("sid5", (0, 50), (12, 300), (16, 0)).fcurve("sid8", (0, -100), (12, 250), (16, 0))
pads(b, DECK_PROG, against=[DECK_HI])
b.line("wind", DECK_HI, human=1)
b.line("lead2", guide_line(DECK_PROG, "Db4", "Bb4", against=DECK_HI), human=1)
b.line("vib", "r:28 F5:1 F5:1 F5:2 r:28 Db6:1 C6:1 Ab5:2", human=1)  # Jingle Bells answers between phrases
b.line("bass", two_feel(DECK_PROG))
b.line("percL", "r:1 w:1 r:1 w:1 " * 16)
b.dyn("wind", (0, 9), (8, 10), (12, 12), (16, 9)).dyn("lead2", (0, 5), (12, 8), (16, 6)).dyn(KEYS, (0, 7), (12, 9), (16, 7))
b.dyn(["pluckL1", "pluckR2"], (0, 5), (12, 8), (16, 6)).dyn(["keysL3", "keysR3"], (0, 4), (12, 6), (16, 4))
b.dyn("percL", (0, 3), (12, 5), (16, 3)).dyn(PADS, (0, 4), (12, 8), (16, 5))

b = P.block("silent-night", 24, meter="3/4", seg=4)
arp_pair(b, SN_PROG)
arp_keys(b, SN_PROG, lo="Db4", hi="Bb5", n=3, speeds=(4, 3), against=[SN_MEL])
b.fcurve("sid1", (0, -200), (20, 200), (24, -100)).fcurve("sid5", (0, -150), (16, 250), (24, -50)).fcurve("sid8", (0, -100), (20, 250), (24, 0))
pads(b, SN_PROG, lo="Ab3", hi="Ab4", against=[SN_MEL])
b.line("lead2", SN_MEL, human=1)
b.line("bass", two_feel(SN_PROG, meter=3))
b.line("bellL", "r:9 Eb6:0.5 Bb5:0.5 C6:2 r:24 Eb6:0.5 Bb5:0.5 C6:2 r:33", human=1)
b.line("vib", "r:48 Eb6:2 Eb6:1 Gb6:1.5 Eb6:0.5 C6:1 Db6:3 F6:3 r:12", human=1)
b.dyn("lead2", (0, 8), (8, 10), (16, 9), (20, 12), (24, 7)).dyn(PADS, (0, 4), (12, 8), (20, 10), (24, 5))
b.dyn(["pluckL2", "pluckR1"], (0, 9), (12, 8), (20, 10), (24, 6)).dyn("vib", (16, 6), (20, 9), (24, 6))
b.dyn(["keysL1", "keysR1"], (0, 5), (20, 8), (24, 5))

# Jingle Bells again, the melody passed between instruments: first half on the brass (right), second half on
# the lead (centre), with a guide-tone counter-melody on the voice and the sparkle and ostinato layers.
b = P.block("jingle2", 16)
arp_keys(b, JB_PROG, against=[JB])
sparkle(b, JB_PROG, against=[JB])
ostinato(b, JB_PROG)
b.fcurve("sid1", (0, 50), (12, 300), (16, 0)).fcurve("sid5", (0, 100), (12, 350), (16, 50)).fcurve("sid8", (0, 0), (12, 300), (16, 0))
pads(b, JB_PROG, against=[JB])
b.line("brass", octave(JB_A, -1) + " r:32", human=1)
b.line("lead", "r:32 " + octave(JB_B, -1), human=1)
b.line("lead2", guide_line(JB_PROG, "Bb3", "Gb4", against=octave(JB, -1)), human=1)
b.line("bass", two_feel(JB_PROG))
b.line("percR", "z:0.5 z:0.5 r:0.5 z:0.5 " * 32, human=1)
b.line("percL", "r:1 w:1 r:1 w:1 " * 16)
b.dyn("brass", (0, 9), (6, 11), (8, 9)).dyn("lead", (8, 10), (12, 12), (16, 9)).dyn("lead2", (0, 5), (12, 8), (16, 5))
b.dyn(KEYS, (0, 8), (12, 10), (16, 8)).dyn(["pluckL1", "pluckR2"], (0, 5), (12, 8), (16, 6))
b.dyn(["keysL3", "keysR3"], (0, 4), (12, 6), (16, 4)).dyn("percR", (0, 4), (12, 6), (16, 3)).dyn("percL", (0, 3), (12, 5), (16, 3))
b.dyn(PADS, (0, 5), (12, 9), (16, 6))

b = P.block("joy", 8)
arp_keys(b, JOY_PROG, speeds=(2, 3), against=[JOY])
sparkle(b, JOY_PROG, against=[JOY])
b.fcurve("sid1", (0, 200), (8, -100)).fcurve("sid5", (0, 250), (8, -50)).fcurve("sid8", (0, 250), (8, -100))
pads(b, JOY_PROG, against=[JOY])
b.line("lead", JOY, human=1)
b.line("lead2", octave(JOY, -1), human=2)
b.line("bellL", "r:24 " + octave("Db5:0.5 C5:0.5 Bb4:0.5 Ab4:0.5 Gb4:0.5 F4:0.5 Eb4:0.5 Db4:0.5", 1) + " r:4", human=1)
b.line("bass", two_feel(JOY_PROG, approach=0.2))
b.dyn("lead", (0, 11), (4, 10), (6, 12), (8, 8)).dyn("lead2", (0, 7), (8, 6)).dyn(KEYS, (0, 9), (8, 7)).dyn(PADS, (0, 8), (8, 5))

b = P.block("outro", 8)
arp_keys(b, OUTRO_PROG, speeds=(3, 4))
b.fcurve("sid1", (0, -100), (8, -300)).fcurve("sid5", (0, 0), (8, -250)).fcurve("sid8", (0, 0), (8, -300))
pads(b, OUTRO_PROG)
b.line("bellL", "r:4 F6:1 F6:1 F6:2 r:8 F6:1 Ab6:1 Db6:1.5 Eb6:0.5 F6:4 r:8", human=1)
b.line("bellR", "r:22 Ab5:0.5 Bb5:0.5 C6:9", human=1)
b.line("bass", [("Db2", F(4)), ("r", F(4)), ("Db2", F(4)), ("r", F(20))])
b.dyn(KEYS, (0, 8), (8, 6)).dyn(PADS, (0, 6), (8, 2)).dyn("bass", (0, 7), (3, 5))

VOICE_DELAY = {"keysR1": 1, "keysL2": 1, "keysR2": 2, "keysL3": 2, "keysR3": 3,
               "lead": 1, "lead2": 2, "vib": 1, "brass": 1, "wind": 1, "pluckR1": 1, "bellR": 1}


def main():
    P.emit(S)
    out = Path(__file__).resolve().parent.parent / "build" / "master.yaml"
    out.parent.mkdir(exist_ok=True)
    out.write_text(yaml.safe_dump(S.document(), sort_keys=False, width=200, allow_unicode=True))
    beats = sum(float(s.bar_beats) * s.bars for s in S.timeline)
    delays = {ROLES[r]: d for r, d in VOICE_DELAY.items()}
    (out.parent / "voice-delay.txt").write_text(",".join(f"{v}:{d}" for v, d in sorted(delays.items())) + "\n")
    print(f"{out}: {len(S.timeline)} sections, {beats:.0f} beats, ~{beats * FPB / (985248 / 19656):.0f} s")


if __name__ == "__main__":
    main()
