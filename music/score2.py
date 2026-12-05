#!/usr/bin/env python3
"""Christmas After Dark, reference v2: "Embers and Hearth" (about 5 minutes, loops seamlessly).

Written after the first hardware listening: v1 sounded mechanical (grid-locked block chords, drum loops, flat
dynamics). v2 aims at calm, warm, reflective and intricate:
- slow tempo (68.35 BPM), no drum loop, brushes only in the middle,
- electric piano in rolled rootless voicings that move by step and leave room for the melody,
- melodies with long arcs and breathing space, a written counter-line on vibes and a tenor counter-melody,
- phrase-level crescendo and diminuendo on every important part (music/expr.py),
- small micro-timing differences between parts (never early, so the parts stay together),
- Silent Night in 3/4 with a new, bright harmonisation and interlocking nylon guitars left and right.
Everything musical is written here by hand; tools/arrange.py voices the chords named here.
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


# ---------------------------------------------------------------------------------------------------------------------
# Material

# Hearth theme, first phrase (8 bars) and answer phrase (8 bars); the pickup "Ab4:0.5 Bb4:0.5" ends the bar before.
TH1_PROG = "Dbmaj9:4 Gbmaj7#11/Bb:4 Ebm9:4 Ab9sus4:2 Ab13:2 Bbm9:4 Cbmaj7#11:4 Bbm11:2 Eb9:2 Gbmaj9/Ab:4"
TH1_MEL = ("C5:3 Bb4:0.5 Ab4:0.5 Bb4:1 Db5:1 F5:2 Gb5:1.5 F5:0.5 Eb5:1 Db5:1 Eb5:2.5 C5:0.5 Db5:0.5 Eb5:0.5 "
           "F5:2 Eb5:1 Db5:0.5 C5:0.5 Bb4:1 Eb5:1 Gb5:2 Ab5:1.5 Gb5:0.5 F5:1 Eb5:0.5 Db5:0.5 ")
TH1_END_PICKUP = "Eb5:3 Ab4:0.5 Bb4:0.5"
TH1_END_OPEN = "Eb5:4"
TH1_KEYS = ["r:1 x:1.5 x:1.5", "x:3 r:1", "r:0.5 x:3.5", "x:2", "r:0.5 x:1.5", "x:1.5 x:2.5", "r:1 x:3",
            "x:2", "r:0.5 x:1.5", "r:1 x:1.5 x:1.5"]

TH2_PROG = ("Dbmaj9:4 Gbmaj7#11/Bb:4 Ebm9:4 Ab9sus4:2 Ab13:2 Fm7:2 Gbmaj9:2 Bbm9:2 Gm7b5:1 C7b9:1 "
            "Fm9:2 Bbm9:2 Ebm9:2 Ab13sus4:1 Ab13:1")
TH2_MEL_HEAD = "C5:3 Bb4:0.5 Ab4:0.5 Bb4:1 Db5:1 F5:2 Gb5:1.5 F5:0.5 Eb5:1 Db5:1 Eb5:2.5 C5:0.5 Db5:0.5 Eb5:0.5 "
TH2_MEL_TAIL = "Ab5:2 Gb5:1 F5:0.5 Eb5:0.5 F5:1 Eb5:1 Db5:1 E5:1 F5:1.5 Eb5:0.5 C5:2 "
TH2_KEYS = ["r:1 x:1.5 x:1.5", "x:3 r:1", "r:0.5 x:3.5", "x:2", "r:0.5 x:1.5", "x:2", "r:0.5 x:1.5", "x:2",
            "x:1", "r:0.5 x:0.5", "x:2", "r:0.5 x:1.5", "x:2", "x:1", "r:0.5 x:0.5"]
VIB_COUNTER = ("r:1 F5:0.5 Gb5:0.5 Ab5:1 G5:1 Ab5:2 r:2 r:2 Bb5:1 Ab5:1 Gb5:1 F5:1 Eb5:2 "
               "r:2 Db6:1 C6:1 Bb5:1 Db6:1 Bb5:2 Ab5:2 G5:2 Ab5:2 r:2")

BR_PROG = "Amaj9:4 F#m11:4 Dmaj9:4 E13sus4:2 E13:2 C#m7:4 F#m9:4 Dmaj9:4 Ab9sus4:4"
BR_MEL = ("r:1 C#5:1 E5:1 G#5:1 A5:2 G#5:1 E5:1 F#5:3 E5:0.5 C#5:0.5 B4:3 C#5:0.5 D5:0.5 "
          "E5:1.5 F#5:0.5 G#5:1 B5:1 A5:2 G#5:0.5 F#5:0.5 E5:1 F#5:2 E5:1 C#5:1 Db5:4")
BR_KEYS = ["x:1.5 x:2.5", "r:1 x:3", "x:3 r:1", "x:2", "r:0.5 x:1.5", "r:1 x:1.5 x:1.5", "x:1.5 x:2.5", "r:0.5 x:3.5",
           "x:4"]

VOX_COUNTER = ("r:2 F4:1 Ab4:1 Bb4:3 Ab4:1 Gb4:2 Bb4:1 Gb4:1 Ab4:4 Db5:2 C5:1 Bb4:1 Gb4:2 F4:1 Eb4:1 "
               "Db4:2 G4:1 Bb4:1 Ab4:2 Bb4:1 C5:1")

# Silent Night (Gruber, 1818) in D-flat, 3/4, new harmonisation.
SN_MEL = ("Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 C5:3 Db5:2 Db5:1 Ab4:3 "
          "Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 "
          "Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 Gb5:1.5 Eb5:0.5 C5:1 Db5:3 F5:3 Db5:1.5 Ab4:0.5 F4:1 "
          "Ab4:1.5 Gb4:0.5 Eb4:1 Db4:3 ~:3")
SN_PROG = ("Dbmaj9:3 Bbm9:3 Gbmaj9:3 Dbmaj9/F:3 Ab9sus4:3 Ab13:3 Gbmaj7#11:3 Fm7:3 "
           "Gbmaj9:3 Ebm9:3 Dbmaj9/Ab:3 Bbm9:3 Gbmaj7#11:3 Ebm11:3 Fm7:3 Bbm9:3 "
           "Ab9sus4:3 Ab13:3 Gbmaj9:3 Dbmaj9/F:3 Ebm9:3 Ab13sus4:3 Gbmaj7#11:3 Dbmaj9:3")

EMBERS_PROG = ("Dbmaj9:4 Gbmaj7#11/Bb:4 Ebm9:4 Ab9sus4:4 Dbmaj9:4 Gbmaj7#11/Bb:4 Cbmaj7#11:4 Gbmaj9/Ab:4 "
               "Dbmaj9:4 Dbmaj9:4 Gbmaj9/Ab:4 Gbmaj9/Ab:4")
EMBERS_KEYS = ["x:4", "r:1 x:3", "r:0.5 x:3.5", "x:2.5 x:1.5", "x:4", "r:1 x:3", "r:0.5 x:3.5", "x:4",
               "r:1 x:1.5 x:1.5", "x:4", "r:0.5 x:3.5", "r:2 x:2"]
CODA_PROG = "Dbmaj9:4 Gbmaj7#11/Bb:4 Dbmaj9:4 Cbmaj7#11:4 Dbmaj9:4 Gbmaj7#11/Bb:4 Gbmaj9/Ab:4 Gbmaj9/Ab:4"
CODA_KEYS = ["x:4", "r:1 x:3", "r:0.5 x:3.5", "x:4", "r:1 x:3", "x:4", "r:0.5 x:3.5", "r:2 x:2"]

LEAD_FX = None  # vibrato comes from the instruments (delayed, fading)

# ---------------------------------------------------------------------------------------------------------------------
# Blocks

b = P.block("embers", 12)
arp_keys(b, EMBERS_PROG, speeds=(3, 4))
b.fcurve("sid1", (0, -350), (8, 0), (12, -150)).fcurve("sid5", (0, -250), (6, 100), (12, -100))
b.fcurve("sid8", (4, -300), (12, 100))
pads(b, "r:16 " + " ".join(EMBERS_PROG.split()[4:]))
b.line("bellL", "r:32 r:1.5 Eb6:0.5 Bb5:0.5 C6:1.5 r:12", human=1)
b.line("bellR", "r:41.5 Eb6:0.5 Bb5:0.5 C6:5.5", human=1)
b.line("lead", "r:47 Ab4:0.5 Bb4:0.5")
b.dyn(KEYS, (0, 6), (6, 9), (10, 8), (12, 7)).dyn(PADS, (4, 2), (8, 7), (12, 5))

b = P.block("theme1", 8)
arp_keys(b, TH1_PROG, against=[TH1_MEL + TH1_END_PICKUP])
b.fcurve("sid1", (0, -150), (6, 150), (8, 0)).fcurve("sid5", (0, -100), (4, 200), (8, 0))
b.line("lead", TH1_MEL + TH1_END_PICKUP, human=1)
b.line("bass", two_feel(TH1_PROG), human=0)
b.dyn("lead", (0, 9), (3, 11), (4, 9), (6, 12), (7, 11), (8, 8)).dyn(KEYS, (0, 7), (6, 9), (8, 7))
b.dyn("bass", (0, 9), (8, 10))

b = P.block("theme2", 8)
TH2_FULL = TH2_MEL_HEAD + TH2_MEL_TAIL + "Db5:3 Eb5:0.5 E5:0.5"
arp_keys(b, TH2_PROG, against=[TH2_FULL, VIB_COUNTER])
sparkle(b, TH2_PROG, against=[TH2_FULL, VIB_COUNTER])
ostinato(b, TH2_PROG)
b.fcurve("sid1", (0, 0), (5, 250), (8, 50)).fcurve("sid5", (0, 50), (3, 300), (8, 0)).fcurve("sid8", (0, -200), (5, 200), (8, 0))
pads(b, TH2_PROG, against=[TH2_FULL, VIB_COUNTER])
b.line("lead", TH2_MEL_HEAD + TH2_MEL_TAIL + "Db5:3 Eb5:0.5 E5:0.5", human=1)
b.line("vib", VIB_COUNTER, human=1)
b.line("bass", two_feel(TH2_PROG))
b.line("percL", "r:1 w:1 r:1 w:1 " * 8)
b.dyn("lead", (0, 9), (4, 10), (5, 12), (7, 11), (8, 9)).dyn("vib", (0, 6), (5, 9), (8, 7))
b.dyn(PADS, (0, 3), (5, 7), (8, 6)).dyn(KEYS, (0, 7), (5, 9), (8, 8)).dyn("percL", (0, 3), (8, 5))
b.dyn(["pluckL1", "pluckR2"], (0, 5), (5, 8), (8, 6)).dyn(["keysL3", "keysR3"], (0, 4), (5, 6), (8, 5))

b = P.block("bridge", 8)
arp_keys(b, BR_PROG, against=[BR_MEL], speeds=(2, 2))
sparkle(b, BR_PROG, against=[BR_MEL])
b.fcurve("sid1", (0, 50), (5, 350), (8, 100)).fcurve("sid5", (0, 0), (5, 300), (8, 50)).fcurve("sid8", (0, 0), (5, 300), (8, 50))
pads(b, BR_PROG, lo="E3", hi="E4", against=[BR_MEL])
b.line("brass", BR_MEL, human=1)
b.line("lead", "r:31 Ab4:0.5 Bb4:0.5")
b.line("bass", two_feel(BR_PROG))
b.line("percL", "r:1 w:1 r:1 w:1 " * 8)
arp_pair(b, BR_PROG, pattern=(0, 2, 3, 1), lo="E3", hi="B4", unit=F(1))
b.dyn("brass", (0, 8), (5, 12), (8, 9)).dyn(PADS, (0, 5), (5, 9), (8, 7)).dyn(KEYS, (0, 8), (5, 10), (8, 8))
b.dyn(["pluckL2", "pluckR1"], (0, 6), (5, 9), (8, 7)).dyn("percL", (0, 4), (8, 5))

b = P.block("theme3", 8)
arp_keys(b, TH1_PROG, against=[TH1_MEL + TH1_END_OPEN, VOX_COUNTER])
sparkle(b, TH1_PROG, against=[TH1_MEL + TH1_END_OPEN, VOX_COUNTER])
ostinato(b, TH1_PROG)
b.fcurve("sid1", (0, 100), (6, 350), (8, 0)).fcurve("sid5", (0, 50), (6, 300), (8, -50)).fcurve("sid8", (0, 0), (6, 350), (8, 0))
pads(b, TH1_PROG, against=[TH1_MEL + TH1_END_OPEN, VOX_COUNTER])
b.line("lead", TH1_MEL + TH1_END_OPEN, human=1)
b.line("lead2", VOX_COUNTER, human=1)
b.line("bass", two_feel(TH1_PROG))
b.line("percL", "r:1 w:1 r:1 w:1 " * 7 + "r:4")
b.line("bellR", "r:29.5 Eb6:0.5 Bb5:0.5 C6:1.5")
b.dyn("lead", (0, 10), (6, 13), (8, 10)).dyn("lead2", (0, 8), (6, 11), (8, 9)).dyn(PADS, (0, 6), (6, 10), (8, 7))
b.dyn(KEYS, (0, 8), (6, 10), (8, 7)).dyn("percL", (0, 5), (7, 3))
b.dyn(["pluckL1", "pluckR2"], (0, 6), (6, 9), (8, 6)).dyn(["keysL3", "keysR3"], (0, 5), (6, 7), (8, 4))

b = P.block("silent-night", 24, meter="3/4", seg=4)
arp_pair(b, SN_PROG)
arp_keys(b, SN_PROG, lo="Db4", hi="Bb5", n=3, speeds=(4, 3), against=[SN_MEL])
b.fcurve("sid1", (0, -200), (20, 200), (24, -100)).fcurve("sid5", (0, -150), (16, 250), (24, -50)).fcurve("sid8", (0, -100), (20, 250), (24, 0))
pads(b, SN_PROG, lo="Ab3", hi="Ab4", against=[SN_MEL])
b.line("lead2", SN_MEL, human=1)
b.line("bass", two_feel(SN_PROG, meter=3))
b.line("bellL", "r:9 Eb6:0.5 Bb5:0.5 C6:2 r:24 Eb6:0.5 Bb5:0.5 C6:2 r:33", human=1)
b.line("vib", "r:48 Eb6:2 Eb6:1 Gb6:1.5 Eb6:0.5 C6:1 Db6:3 F6:3 r:12", human=1)
b.line("lead", "r:71 Ab4:0.5 Bb4:0.5")
b.dyn("lead2", (0, 8), (8, 10), (16, 9), (20, 12), (24, 7)).dyn(PADS, (0, 4), (12, 8), (20, 10), (24, 5))
b.dyn(["pluckL2", "pluckR1"], (0, 9), (12, 8), (20, 10), (24, 6)).dyn("vib", (16, 6), (20, 9), (24, 6))
b.dyn(["keysL1", "keysR1"], (0, 5), (20, 8), (24, 5))

b = P.block("theme4", 8)
arp_keys(b, TH2_PROG, speeds=(3, 4), against=[TH2_MEL_HEAD + TH2_MEL_TAIL + "Db5:4"])
b.fcurve("sid1", (0, 0), (8, -250)).fcurve("sid5", (0, 0), (8, -200))
b.line("lead", TH2_MEL_HEAD + TH2_MEL_TAIL + "Db5:4", human=1)
b.line("bass", two_feel(TH2_PROG, approach=0.3))
pads(b, "r:16 " + " ".join(TH2_PROG.split()[5:]))
b.dyn("lead", (0, 8), (5, 10), (8, 6)).dyn(KEYS, (0, 8), (8, 6)).dyn(PADS, (4, 3), (8, 6))

b = P.block("coda", 8)
arp_keys(b, CODA_PROG, speeds=(3, 4))
b.fcurve("sid1", (0, -250), (4, -100), (8, -350)).fcurve("sid5", (0, -200), (5, 0), (8, -250)).fcurve("sid8", (0, 0), (8, -300))
pads(b, CODA_PROG)
b.line("bass", two_feel(CODA_PROG, approach=0)[:6] + [("r", F(32 - 12))] if False else
       [("Db2", F(4)), ("r", F(4)), ("Db2", F(4)), ("r", F(20))])
b.line("bellL", "r:9.5 Eb6:0.5 Bb5:0.5 C6:5.5 r:16", human=1)
b.line("bellR", "r:21.5 Eb6:0.5 Bb5:0.5 C6:9.5", human=1)
b.dyn(KEYS, (0, 8), (8, 6)).dyn(PADS, (0, 6), (8, 2)).dyn("bass", (0, 7), (3, 5))


# Rolled chords (low -> high voices later) and a melody that sits slightly behind the beat, in video frames,
# applied to the register stream by tools/render_stream.mjs --voice-delay (see build/voice-delay.txt).
VOICE_DELAY = {"keysR1": 1, "keysL2": 1, "keysR2": 2, "keysL3": 2, "keysR3": 3,
               "lead": 1, "lead2": 2, "vib": 1, "brass": 1, "pluckR1": 1, "bellR": 1}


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
