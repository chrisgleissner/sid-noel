#!/usr/bin/env python3
"""Christmas After Dark: the composition. Writes build/master.yaml (SIDWave 1.5).

Everything musical is written here by hand: melodies, bass lines, chord progressions, rhythms, textures.
tools/arrange.py only voices the chords I name and converts notation.
"""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml  # noqa: E402
from arrange import (Score, grid_tempo, progression, voice_progression, apply_rhythm, parse_line, line_beats,  # noqa: E402
                     midi, name, parse_chord)
from instruments import ROLES, SIDS, INSTRUMENTS, KIT, LEVELS  # noqa: E402

T40 = grid_tempo(40)  # 75.19 BPM
S = Score("Christmas After Dark", "sid-noel", T40, ROLES, INSTRUMENTS, SIDS)
S.kit = KIT
DEFAULT_INST = {
    **{f"keys{s}{i}": "ep" for s in "LR" for i in (1, 2, 3)},
    **{f"padL{i}": "strings" for i in (1, 2, 3)},
    "pluckL1": "pluck", "pluckL2": "pluck", "pluckR1": "pluck", "pluckR2": "pluck",
    "wind": "flute", "brass": "brass", "bellL": "bell", "bellR": "bell", "vibL": "vibes", "vibR": "vibes",
    "bass": "upright", "lead": "flute", "lead2": "vox", "atmos": "strings",
}
for role, inst in DEFAULT_INST.items():
    S.voice_opts(role, instrument=inst, level=LEVELS.get(role, 10))
for role in ("percL", "percR", "kick"):
    S.voice_opts(role, level=LEVELS[role], role="drums")
for i in (1, 2, 3):  # right strings: detuned unison of the left strings
    S.voice_opts(f"padR{i}", unison={"voice": ROLES[f"padL{i}"], "detune": 7 if i != 2 else -6})
S.voice_opts("echo", echo={"voice": ROLES["lead"], "delay_beats": 0.75, "volume": 0.3})

state = {}
KEYS_ORDER = ["keysL1", "keysR1", "keysL2", "keysR2", "keysL3", "keysR3"]


def keys(sec, prog, rhythm, n=4, lo="E3", hi="Bb4", unit=F(1, 2), inst=None):
    v = voice_progression(progression(prog), n, midi(lo), midi(hi), start=state.get(("keys", n)))
    last = [x for x in v if x[2] is not None]
    if last:
        state[("keys", n)] = last[-1][2]
    state["keys_seq"] = (prog, [x[2] or [] for x in v])
    for k, line in enumerate(apply_rhythm(v, rhythm, unit)):
        sec.part(KEYS_ORDER[k], line, inst=inst)


def pads(sec, prog, n=3, lo="F3", hi="F4", inst=None):
    ks = state.get("keys_seq")
    avoid = ks[1] if ks and progression(ks[0]) == [x for x in progression(prog) if x[0] != "r"] else None
    if ks and avoid is None and len(progression(ks[0])) == len(progression(prog)):
        avoid = ks[1]
    v = voice_progression(progression(prog), n, midi(lo), midi(hi), start=state.get(("pad", n)), avoid=avoid)
    last = [x for x in v if x[2] is not None]
    if last:
        state[("pad", n)] = last[-1][2]
    for k, line in enumerate(apply_rhythm(v, "x:64", F(1))):
        sec.part(f"padL{k + 1}", line, inst=inst)


def drums(sec, role, bar_pattern, bars=None, unit=F(1, 2)):
    """Repeat a one-bar kit pattern (kit letters and r) for the section, or for `bars` bars then rest."""
    bars = sec.bars if bars is None else bars
    bar = parse_line(bar_pattern, unit)
    events = bar * bars
    rest = sec.bar_beats * (sec.bars - bars)
    if rest:
        events = events + [("r", rest)]
    sec.part(role, events)


def tresillo_bass(prog, octave="C2"):
    """Bass on the 3+3+2 cell: root, fifth, root (an octave figure for minor chords)."""
    out = []
    lo = midi(octave) - 7
    for sym, beats in progression(prog):
        root, iv, bass = parse_chord(sym)
        r = lo + ((bass - lo) % 12)
        fifth = r + 7 if r + 7 <= midi(octave) + 5 else r - 5
        pos = F(0)
        while pos < beats:
            for note, d in ((r, F(3, 2)), (fifth, F(3, 2)), (r + 12 if 3 in iv else r, F(1))):
                if pos >= beats:
                    break
                d = min(d, beats - pos)
                out.append((name(note), d))
                pos += d
    return out


def interlock(sec, prog, lo="C4", hi="C6", n=4):
    """Kora-like interlocking: pluckL on the 3+3+2 onsets (low tones), pluckR on the eighths between (high tones)."""
    v = voice_progression(progression(prog), n, midi(lo), midi(hi), start=state.get("pluck"))
    state["pluck"] = v[-1][2]
    left, right = [], []
    for sym, beats, notes in v:
        pos = F(0)
        i = 0
        while pos < beats:
            # one bar figure in eighths: L on 0,3,6 ; R on 1,2,4,5,7
            for step in range(8):
                if pos >= beats:
                    break
                d = F(1, 2)
                if step in (0, 3, 6):
                    left.append((name(notes[(0, 1, 0)[(0, 3, 6).index(step)]]), d))
                    right.append(("r", d))
                else:
                    seq = {1: 2, 2: 3, 4: 2, 5: 1, 7: 3}
                    right.append((name(notes[min(seq[step], n - 1)] + (12 if step == 2 and i % 2 else 0)), d))
                    left.append(("r", d))
                pos += d
            i += 1
    sec.part("pluckL1", left)
    sec.part("pluckR1", right)


def arp(sec, prog, role, pattern=(0, 1, 2, 3, 2, 1), unit=F(1, 2), lo="Ab3", hi="Eb5", inst="nylon", n=4):
    """Broken-chord figure on one plucked voice: chord tones (by index in the voicing) one per `unit`."""
    v = voice_progression(progression(prog), n, midi(lo), midi(hi), start=state.get(("arp", role)))
    state[("arp", role)] = v[-1][2]
    out = []
    for sym, beats, notes in v:
        pos, k = F(0), 0
        while pos < beats:
            if notes is None:
                out.append(("r", beats)); break
            d = min(unit, beats - pos)
            out.append((name(notes[pattern[k % len(pattern)]]), d))
            pos += d; k += 1
    sec.part(role, out, inst=inst)


# =====================================================================================================================
# Region 1, "Embers": electric piano alone, snow motif bells, strings, then bass; the Hearth theme glimpsed.

H_PROG = "Dbmaj9:4 Gbmaj7#11:4 Ebm9:4 Ab9sus4:2 Ab13:2 Bbm9:4 Cbmaj7#11:4 Bbm11:2 Eb9:2 Gbmaj9/Ab:4"
SIG_PROG = "Dbmaj9:4 Gbmaj7#11:4 Dbmaj9/F:4 Cbmaj7#11:4 Bbm9:4 Ebm9:4 Gbmaj9/Ab:4 Ab13sus4:4"

s = S.section("embers-a", 8, level="mp")
keys(s, SIG_PROG, "x:8", n=4)
s.part("bellL", "r:6 Eb6:0.5 Bb5:0.5 C6:3 r:11 Gb6:0.5 Db6:0.5 F6:2 r:8")
s.part("bellR", "r:13 Eb6:0.5 Bb5:0.5 F6:2 r:16")
pads(s, "r:16 Bbm9:4 Ebm9:4 Gbmaj9/Ab:4 Ab13sus4:4")

s = S.section("embers-b", 8, level="mp")
P = "Dbmaj9:4 Gbmaj7#11:4 Fm11:4 Cbmaj7#11:4 Bbm9:4 Ebm9:2 Ab13:2 Dbmaj9/Ab:2 Gbmaj9/Ab:2 Ab13sus4:4"
keys(s, P, "x:3 x:5", n=4)
pads(s, P)
s.part("bass", "Db2:2 Ab1:2 Gb1:2 Db2:2 F1:2 C2:2 Cb2:2 Gb1:2 Bb1:2 F1:2 Eb2:2 Ab1:2 Ab1:4 Ab1:2 Eb2:1 C2:1")
s.part("bellR", "r:13 Eb6:0.5 Bb5:0.5 F6:2 r:16")
s.part("bellL", "r:25 Eb6:0.5 Bb5:0.5 C6:3 r:3")

s = S.section("embers-c", 8, level="mf")
keys(s, H_PROG, "x:3 x:3 x:2", n=4)
pads(s, "r:16 Bbm9:4 Cbmaj7#11:4 Bbm11:2 Eb9:2 Gbmaj9/Ab:4")
s.part("vibR", "r:1 Ab5:0.5 Db6:0.5 F6:2 Eb6:1.5 Db6:0.5 C6:1 Ab5:1 r:24")
s.part("lead", "r:16 F5:1.5 Eb5:0.5 Db5:1 Bb4:1 Bb4:1 Db5:0.5 Eb5:0.5 Gb5:2 F5:1 Eb5:1 Db5:1 C5:0.5 Db5:0.5 Ab4:4")
s.part("bass", "Db2:2 Ab1:2 Gb1:2 Bb1:1 C2:1 Eb2:2 Bb1:2 Ab1:2 Eb2:1 A1:1 Bb1:2 F1:2 Cb2:2 Gb1:2 Bb1:2 Eb2:2 Ab1:4")
drums(s, "percL", "w:2 w:2 w:2 w:2")
drums(s, "percR", "r:2 h:2 r:2 h:2")

# =====================================================================================================================
# Region 2, "Hearth": the theme on flute, again with a vibraphone descant, a bridge in A major on muted brass,
# then the theme sung by the soul lead with a second voice.

H_MEL = ("r:1 Ab4:0.5 Db5:0.5 F5:2 Eb5:1.5 Db5:0.5 C5:1 Ab4:1 Bb4:3 r:0.5 Ab4:0.5 Gb4:1 Ab4:0.5 Bb4:0.5 C5:2 "
         "F5:1.5 Eb5:0.5 Db5:1 Bb4:1 Bb4:1 Db5:0.5 Eb5:0.5 Gb5:2 F5:1 Eb5:1 Db5:1 C5:0.5 Db5:0.5 Ab4:4")

s = S.section("hearth-a", 8, level="mf")
s.part("lead", H_MEL)
keys(s, H_PROG, "x:3 x:5", n=4, hi="Ab4")
s.part("bass", "Db2:2 Ab1:2 Gb1:2 Db2:1 F1:1 Eb1:2 Bb1:2 Ab1:2 Ab1:1 A1:1 Bb1:2 F1:2 Cb2:2 Gb1:1 Bb1:1 Bb1:2 Eb2:2 Ab1:3 C2:1")
s.part("bellL", "r:9.5 Gb6:0.5 Db6:0.5 F6:1.5 r:20")
s.part("bellR", "r:28.5 Eb6:0.5 Bb5:0.5 C6:2.5")
drums(s, "percL", "w:2 w:2 w:2 w:2")
drums(s, "percR", "r:2 h:2 r:2 h:1 h:1")

s = S.section("hearth-a2", 8, level="mf")
H2_PROG = "Dbmaj9:4 Gbmaj7#11:4 Ebm9:4 Ab9sus4:2 Ab13:2 Bbm9:4 Cbmaj7#11:4 Ebm9:2 Ab13sus4:2 Dbmaj9:4"
s.part("lead", "r:1 Ab4:0.5 Db5:0.5 F5:1.5 Gb5:0.5 F5:1 Eb5:0.5 Db5:0.5 C5:1 Ab4:1 Bb4:2 Db5:1 Bb4:0.5 Ab4:0.5 "
               "Gb4:1 Ab4:0.5 Bb4:0.5 Eb5:1 C5:1 F5:1.5 Eb5:0.5 Db5:1 Bb4:1 Bb4:1 Db5:0.5 Eb5:0.5 Gb5:1.5 Ab5:0.5 "
               "F5:1 Eb5:1 Db5:1 Bb4:0.5 C5:0.5 Db5:4")
s.part("vibL", "r:4 Ab5:2 Gb5:2 F5:3 Eb5:1 Eb5:2 F5:2 Db6:3 C6:1 Bb5:2 Ab5:2 Gb5:2 F5:2 F5:4")
keys(s, H2_PROG, "x:3 x:3 x:2", n=4, hi="Ab4")
pads(s, H2_PROG, lo="Eb3", hi="Eb4")
s.part("bass", "Db2:1 C2:1 Bb1:1 G1:1 Gb1:1 Ab1:1 Bb1:1 D2:1 Eb2:1 Db2:1 Bb1:1 Gb1:1 Ab1:2 C2:1 A1:1 "
               "Bb1:1 Db2:1 F2:1 C2:1 Cb2:1 Bb1:1 Gb1:1 F1:1 Eb1:2 Ab1:2 Db2:2 Ab1:1 Bb1:1")
drums(s, "percL", "w:2 w:2 w:2 w:2")
drums(s, "percR", "r:2 h:2 r:2 h:1 h:1")

s = S.section("hearth-bridge", 8, level="mf")
BR = "Amaj9:4 Dmaj7#11:4 C#m11:4 F#m9:2 B13:2 Emaj9:4 Gm9:2 C13:2 Fm11:2 Bb7b9:2 Ebm9:2 Ab13:2"
s.part("brass", "C#5:1.5 E5:0.5 G#5:2 F#5:1 E5:0.5 C#5:0.5 B4:2 G#4:1 B4:1 E5:1.5 D#5:0.5 C#5:2 G#4:2 "
                "B4:1.5 D#5:0.5 F#5:2 F5:1 D5:1 E5:2 Ab5:1.5 G5:0.5 F5:1 D5:1 Db5:1 Bb4:1 C5:1 Eb5:1")
s.part("vibR", "r:6 A5:0.5 F#5:0.5 E5:1 r:6 F#5:0.5 D#5:0.5 B4:1 r:6 G5:0.5 E5:0.5 Bb5:1 r:6 Bb5:0.5 Ab5:0.5 Gb5:1")
keys(s, BR, "x:2 r:1 x:3 r:2", n=4, hi="A4")
pads(s, BR, lo="E3", hi="E4")
s.part("bass", "A1:2 E2:2 D2:2 A1:2 C#2:2 G#1:2 F#1:2 B1:2 E2:2 B1:2 G1:2 C2:2 F1:2 Bb1:2 Eb2:2 Ab1:2")
drums(s, "percL", "w:2 w:2 w:2 w:2")
drums(s, "percR", "r:2 h:2 r:2 h:1 h:1")

s = S.section("hearth-a3", 8, level="f")
s.part("lead", "r:1 Ab4:0.5 /Db5:0.5 F5:2 Eb5:1.5 Db5:0.5 C5:1 Ab4:1 Bb4:2.5 Db5:0.5 Bb4:0.5 Ab4:0.5 "
               "Gb4:1 Ab4:0.5 Bb4:0.5 C5:1.5 Eb5:0.5 F5:1.5 Eb5:0.5 Db5:1 Bb4:1 Bb4:1 Db5:0.5 Eb5:0.5 Gb5:2 "
               "Ab5:1 Gb5:0.5 F5:0.5 Eb5:1 Db5:1 Eb5:4", inst="vox")
s.part("bellR", "r:5 Eb6:0.5 Bb5:0.5 C6:2 r:24")
s.part("lead2", "r:16 Ab4:1.5 Ab4:0.5 F4:1 Db4:1 Db4:1 F4:0.5 Gb4:0.5 Bb4:2 C5:1 Bb4:0.5 Ab4:0.5 G4:1 F4:1 Gb4:4")
keys(s, H_PROG, "x:3 x:5", n=4, hi="Ab4")
pads(s, H_PROG, lo="Ab3", hi="Ab4")
s.part("bass", "Db2:1 F2:1 Ab2:1 G2:1 Gb2:1 F2:1 Eb2:1 E2:1 Eb2:1 Gb2:1 Bb2:1 Bb1:1 Ab1:1 Bb1:1 C2:1 A1:1 "
               "Bb1:1 Db2:1 F2:1 C2:1 Cb2:1 Eb2:1 Gb2:1 B1:1 Bb1:2 Eb2:2 Ab1:4")
drums(s, "percL", "w:2 w:2 w:2 w:2")
drums(s, "percR", "h:1 h:1 h:1 h:1 h:1 h:1 h:1 h:1")

# =====================================================================================================================
# Region 3, "Conversation" (12/8): Silent Night appears as a remembered inner voice on the bells while the
# electric piano moves to a slow 12/8 soul feel; then the woodwind sings the next lines; the Hearth theme
# returns transformed into 12/8.

M128 = "12/8"
s = S.section("conv-a", 4, meter=M128, level="mf")
CA = "Dbmaj9:3 Bbm9:3 Gbmaj7#11:3 Fm11:3 Cbmaj7#11:3 Ab13:3 Bbm11:3 Ebm9/Ab:3"
s.part("bellL", "Ab5:1.5 Bb5:0.5 Ab5:1 F5:3 Ab5:1.5 Bb5:0.5 Ab5:1 F5:3 Eb6:2 Eb6:1 C6:3 Db6:2 Db6:1 Ab5:3")
s.part("brass", "r:3.5 Ab4:0.5 Db5:0.5 F5:1.5 r:3.5 Ab4:0.5 Db5:0.5 Eb5:1.5 r:3.5 Gb4:0.5 Ab4:0.5 C5:1.5 r:3 Bb4:1 Ab4:2")
keys(s, CA, "x:1.5 x:1.5 r:1 x:2", n=4, hi="Ab4", unit=F(1))
arp(s, CA, "pluckL2")
s.part("bass", "Db2:1.5 r:1 Ab1:0.5 Bb1:1.5 r:1 F1:0.5 Gb1:1.5 r:1 Db2:0.5 F1:1.5 r:1 C2:0.5 "
               "Cb2:1.5 r:1 Gb1:0.5 Ab1:1.5 r:1 Eb2:0.5 Bb1:1.5 r:1 F1:0.5 Ab1:3")
drums(s, "kick", "k:1.5 r:1.5 r:1 k:0.5 r:1.5", unit=F(1))
drums(s, "percR", "r:3 t:3", unit=F(1))
drums(s, "percL", "z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5", unit=F(1))

s = S.section("conv-b", 4, meter=M128, level="mf")
CB = "Gbmaj9:3 Ebm9:3 Fm11:3 Bbm9:3 Cbmaj7#11:3 Gbmaj9:3 Ebm9/Ab:3 Dbmaj9/F:3"
s.part("wind", "Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 "
               "Ab4:1.5 Bb4:0.5 Ab4:1 F4:3", inst="reed")
s.part("vibR", "r:4 F5:0.5 Eb5:0.5 Db5:1 r:4 Eb5:0.5 Db5:0.5 C5:1 r:4 Gb5:0.5 F5:0.5 Eb5:1 r:4 Ab5:0.5 Gb5:0.5 F5:1")
keys(s, CB, "x:1.5 x:1.5 r:1 x:2", n=4, hi="Ab4", unit=F(1))
arp(s, CB, "pluckL2")
pads(s, CB)
s.part("bass", "Gb1:1.5 r:1 Db2:0.5 Eb2:1.5 r:1 Bb1:0.5 F1:1.5 r:1 C2:0.5 Bb1:1.5 r:1 F1:0.5 "
               "Cb2:1.5 r:1 Gb1:0.5 Gb1:1.5 r:1 Db2:0.5 Ab1:1.5 r:1 Eb2:0.5 F1:1.5 r:1 Ab1:0.5")
drums(s, "kick", "k:1.5 r:1.5 r:1 k:0.5 r:1.5", unit=F(1))
drums(s, "percR", "r:3 t:3", unit=F(1))
drums(s, "percL", "z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5", unit=F(1))

s = S.section("conv-c", 4, meter=M128, level="f")
CC = "Dbmaj9:6 Gbmaj7#11:6 Ebm9:3 Ab13:3 Bbm9:3 Cbmaj7#11:3"
s.part("lead", "r:1.5 Ab4:0.5 Db5:1 F5:3 Eb5:1.5 Db5:0.5 C5:1 Ab4:3 Bb4:3 Gb4:1 Ab4:0.5 Bb4:0.5 C5:1 "
               "F5:1.5 Eb5:0.5 Db5:1 Bb4:1 Db5:0.5 Eb5:0.5 Gb5:1", inst="vox")
s.part("wind", "r:3 F4:1 Ab4:1 Db5:1 r:3 Eb4:1 Gb4:1 C5:1 r:6 r:3 Gb4:1 Bb4:1 Eb5:1", inst="reed")
keys(s, CC, "x:1.5 x:1.5 r:1 x:2", n=4, hi="Ab4", unit=F(1))
arp(s, CC, "pluckR2", pattern=(0, 2, 1, 3, 2, 1))
pads(s, CC)
s.part("bass", "Db2:1.5 r:1 Ab1:0.5 Db2:1.5 C2:1.5 Gb1:1.5 r:1 Db2:0.5 Gb1:1.5 F1:1.5 "
               "Eb1:1.5 r:1 Bb1:0.5 Ab1:1.5 r:1 Eb2:0.5 Bb1:1.5 r:1 F1:0.5 Cb2:1.5 r:1 Gb1:0.5")
drums(s, "kick", "k:1.5 r:1.5 r:1 k:0.5 r:1.5", unit=F(1))
drums(s, "percR", "r:3 t:3", unit=F(1))
drums(s, "percL", "z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5", unit=F(1))

s = S.section("conv-d", 4, meter=M128, level="mf")
CD = "Bbm11:3 Ebm9:3 Gbmaj9/Ab:6 Dbmaj9:3 Ebm9:3 Gm11:3 C13sus4:3"
s.part("lead", "F5:1.5 Eb5:1.5 Db5:1.5 C5:0.5 Db5:1 Ab4:6 r:12", inst="vox")
s.part("bellR", "Eb6:2 Eb6:1 Gb6:1.5 Eb6:0.5 C6:1 Db6:3 F6:3 Db6:1.5 Ab5:0.5 F5:1 Ab5:1.5 Gb5:0.5 Eb5:1 r:6")
s.part("brass", "r:12 r:6 Bb4:1.5 A4:1.5 G4:1 F4:0.5 E4:1.5")
keys(s, CD, "x:1.5 x:1.5 r:1 x:2", n=4, hi="Ab4", unit=F(1))
arp(s, CD, "pluckR2", pattern=(0, 2, 1, 3, 2, 1))
arp(s, CD, "pluckL2")
s.part("bass", "Bb1:1.5 r:1 F1:0.5 Eb2:1.5 r:1 Bb1:0.5 Ab1:3 Ab1:1.5 Eb2:1.5 Db2:1.5 r:1 Ab1:0.5 Eb2:1.5 r:1 Bb1:0.5 "
               "G1:1.5 r:1 D2:0.5 C2:1.5 Bb1:1 G1:0.5")
drums(s, "kick", "k:1.5 r:1.5 r:1 k:0.5 r:1.5", unit=F(1))
drums(s, "percR", "r:3 t:3", unit=F(1))
drums(s, "percL", "z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5", unit=F(1))

# =====================================================================================================================
# Region 4, "Noel" (4/4, swung sixteenths, F major): The First Noel as a neo-soul melody over chromatic
# mediants; then a conversation of woodwind and brass in which the Hearth opening returns in D-flat and A-flat.

s = S.section("noel-a", 8, level="mf", swing=0.6)
NA = "Fmaj9:4 Fmaj9:2 Gm9:2 Am11:4 Dm9:2 Bbmaj7#11:2 Gm11:2 C13:2 Fmaj9/A:2 Bbmaj9:2 Am11:2 Dm9:2 Gm9:2 C9sus4:2"
s.part("vibR", "r:9 G5:0.5 A5:0.5 E6:0.5 r:7 F5:0.5 A5:0.5 E6:1 r:12.5")
s.part("lead", "r:3 A4:0.5 G4:0.5 F4:1.5 G4:0.5 A4:0.75 Bb4:1.25 C5:2.5 D5:0.75 E5:0.75 F5:1 E5:1 D5:2 "
               "C5:3 D5:0.5 E5:0.5 F5:1 E5:1 D5:2 C5:1.5 D5:1 E5:1.5 F5:1.5 C5:1 Bb4:1.5", inst="vox")
keys(s, NA, "r:1 x:1 r:0.75 x:1.25", n=4, lo="F3", hi="C5", unit=F(1))
pads(s, NA, lo="F3", hi="F4")
s.part("bass", "F1:1.5 F1:1.5 C2:1 F1:1.5 F2:0.5 G1:1 Bb1:1 A1:1.5 E2:1.5 A1:1 D2:1.5 A1:0.5 Bb1:1.5 F1:0.5 "
               "G1:1.5 D2:0.5 C2:1.5 Bb1:0.5 A1:1.5 E2:0.5 Bb1:1.5 F1:0.5 A1:1.5 E2:0.5 D2:1.5 A1:0.5 "
               "G1:1.5 D2:0.5 C2:1 E1:1", inst="ebass")
drums(s, "kick", "k:0.75 r:0.75 k:0.5 r:2", unit=F(1))
drums(s, "percR", "r:1 t:1 r:1 t:1", unit=F(1))
drums(s, "percL", "z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25", unit=F(1))

s = S.section("noel-b", 8, level="mf", swing=0.6)
NB = "Fmaj9:4 Dbmaj7#11:4 Gm9:2 C13:2 Am11:2 D7#9:2 Bbmaj9:4 Abmaj7#11:4 Gm11:2 C13sus4:2 Fmaj9:2 Ebmaj7#11:2"
s.part("lead", "A4:4 r:28", inst="vox")
s.part("wind", "r:4 r:1 Ab4:0.5 Db5:0.5 F5:2 r:4 C5:1 E5:0.5 G5:0.5 F5:1 C5:1 r:4 r:1 Eb5:0.5 Ab5:0.5 C6:2 "
               "D5:2 C5:2 A4:2 G4:2", inst="reed")
s.part("brass", "r:8 Bb4:1.5 A4:0.5 G4:1 E4:1 r:4 D5:1.5 C5:0.5 A4:2 r:4 Bb4:2 F4:2 E4:2 Bb4:2")
keys(s, NB, "r:1 x:1 r:0.75 x:1.25", n=4, lo="F3", hi="C5", unit=F(1))
pads(s, NB, lo="F3", hi="F4")
s.part("bass", "F1:1.5 C2:1.5 F1:1 Db2:1.5 Ab1:1.5 Db2:1 G1:1.5 D2:0.5 C2:1.5 Bb1:0.5 A1:1.5 E2:0.5 D2:1.5 C2:0.5 "
               "Bb1:1.5 F1:1.5 Bb1:1 Ab1:1.5 Eb2:1.5 Ab1:1 G1:1.5 D2:0.5 C2:1.5 Bb1:0.5 F1:1.5 C2:0.5 Eb2:1.5 Bb1:0.5",
       inst="ebass")
drums(s, "kick", "k:0.75 r:0.75 k:0.5 r:2", unit=F(1))
drums(s, "percR", "r:1 t:1 r:1 t:1", unit=F(1))
drums(s, "percL", "z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25 z:0.25", unit=F(1))

# =====================================================================================================================
# Region 5, "Window" (C minor, morna lilt): interlocking plucked voices on the 3+3+2 cell, a sodade melody on
# the woodwind, then the Hearth theme in augmentation on the brass while the harmony walks home to D-flat.

s = S.section("window-a", 8, level="mf")
WA = "Cm9:4 Fm9:4 Bb13:4 Ebmaj9:4 Abmaj7#11:4 Dm7b5:2 G7b13:2 Cm9:4 Cm9/Bb:4"
s.part("wind", "G4:1.5 Ab4:0.5 G4:1 Eb4:1 Ab4:2 G4:0.5 F4:0.5 Eb4:1 D4:1.5 Eb4:0.5 F4:1 G4:1 Bb4:3 r:1 "
               "C5:1.5 Bb4:0.5 G4:1 D5:1 C5:1 Ab4:1 B4:1 Eb5:1 D5:1.5 C5:0.5 G4:2 r:4", inst="reed")
interlock(s, WA, lo="G3", hi="G5")
s.part("bellR", "r:13 G6:0.5 D6:0.5 F6:2 r:16")
keys(s, WA, "x:3 r:5", n=3, lo="G3", hi="Bb4")
s.part("bass", tresillo_bass(WA))
drums(s, "percL", "z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5", unit=F(1))
drums(s, "percR", "q:1.5 o:1.5 q:1", unit=F(1))

s = S.section("window-b", 8, level="mp")
WB = "Abmaj9:4 Fm11:4 Dbmaj9:4 Gbmaj7#11:4 Ebm9:4 Cbmaj7#11:4 Gbmaj9/Ab:4 Ab13sus4:4"
s.part("brass", "r:2 Ab4:1 Db5:1 F5:4 F5:2 Eb5:2 Db5:3 C5:1 Bb4:4 Eb5:4 Db5:4 r:4")
interlock(s, WB, lo="Ab3", hi="Ab5")
pads(s, WB)
keys(s, WB, "x:3 r:5", n=3, lo="G3", hi="Bb4")
s.part("bass", tresillo_bass("Abmaj9:4 Fm11:4 Dbmaj9:4 Gbmaj7#11:4 Ebm9:4 Cbmaj7#11:4") + parse_line("Ab1:4 Ab1:3 Eb2:1"))
s.part("bellL", "r:20 Gb6:0.5 Eb6:0.5 F6:3 r:8")
drums(s, "percL", "z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5 z:0.5", bars=6, unit=F(1))
drums(s, "percR", "q:1.5 o:1.5 q:1", bars=6, unit=F(1))


def main():
    out = Path(__file__).resolve().parent.parent / "build" / "master.yaml"
    out.parent.mkdir(exist_ok=True)
    doc = S.document()
    out.write_text(yaml.safe_dump(doc, sort_keys=False, width=200, allow_unicode=True))
    beats = sum(float(s.bar_beats) * s.bars for s in S.timeline)
    print(f"{out}: {len(S.timeline)} sections, {beats:.0f} beats, ~{beats * 40 / (985248 / 19656):.0f} s")


if __name__ == "__main__":
    main()
