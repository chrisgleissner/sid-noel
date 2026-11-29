"""Region 3: Noel. The First Noel (3/4) and Hark! The Herald Angels Sing (4/4) in F major.

Enters from Region 2's C9 (V of F) and ends on Ebmaj9/F -> F13sus4 -> F13, the dominant of Region 4's B-flat.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS, beats_of, octave  # noqa: F401
from r02_hearth import place, ev_str, arp_pair_at

# ---------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in F, quarter note = 1 beat.

# The First Noel (traditional English, Gilbert 1823 / Sandys 1833). Standard hymn version (D major in hymnals,
# incipit 3 2 1 2 3 4 5 6 7 1 7 6 5 6 7), transposed to F. 3/4 with an eighth-note pickup pair.
NOEL_PH = ("F4:1.5 G4:0.5 A4:0.5 Bb4:0.5 C5:2 D5:0.5 E5:0.5 F5:1 E5:1 D5:1 C5:2 D5:0.5 E5:0.5 "
           "F5:1 E5:1 D5:1 C5:1 D5:1 E5:1 F5:1 C5:1 Bb4:1")              # 7 bars
NOEL_REF = ("F4:1.5 G4:0.5 A4:0.5 Bb4:0.5 C5:2 F5:0.5 E5:0.5 D5:2 D5:1 C5:2 D5:0.5 E5:0.5 "
            "F5:1 E5:1 D5:1 C5:1 D5:1 E5:1 F5:1 C5:1 Bb4:1")             # "Noel, Noel ... King of Israel"
PICK = "A4:0.5 G4:0.5"
# 25 bars: lead-in bar with the pickup, verse (phrase twice), refrain.
NOEL = ("r:2 " + PICK + " " + NOEL_PH + " A4:2 " + PICK + " " + NOEL_PH + " A4:2 " + PICK + " " + NOEL_REF + " A4:3")

NOEL_V1 = "F69:3 F69/A:3 Bbmaj7#11:3 Am7:3 Dm7:3 Bbmaj7#11:3 C9sus4:3 F69:3"
NOEL_V2 = "Dm9:3 Am7:3 Bbmaj9:3 F69/A:3 Gm9:3 Bbmaj7#11:3 C9sus4:3 F69:3"
NOEL_R = "Bbmaj9:3 F69:3 Gm9:3 C9:3 Dm7:3 Bbmaj7#11:3 C9sus4:3 F69:3"
NOEL_PROG = "C9sus4:3 " + NOEL_V1 + " " + NOEL_V2 + " " + NOEL_R
NOEL_PROG2 = ("C9sus4:3 "
              "Dm9:3 Am7:3 Bbmaj7#11:3 F69/A:3 Gm9:3 Bbmaj7#11:3 C9sus4:3 F69:3 "
              "Bbmaj9:3 Am7:3 Dm7:3 F69/C:3 Bbmaj9:3 Gm9:3 C9sus4:3 F69:3 "
              "Gm9:3 F69:3 Bbmaj9:3 C9:3 Dm7:3 Bbmaj7#11:3 C9sus4:3 F69:3")

# Hark! The Herald Angels Sing (Mendelssohn 1840, arr. Cummings 1855), checked against the score on the English
# Wikipedia page (already in F). 20 bars of 4/4.
HARK_1 = "C4:1 F4:1 F4:1.5 E4:0.5 F4:1 A4:1 A4:1 G4:1 C5:1 C5:1 C5:1.5 Bb4:0.5 A4:1 G4:1 A4:2"
HARK_2 = "C4:1 F4:1 F4:1.5 E4:0.5 F4:1 A4:1 A4:1 G4:1 C5:1 G4:1 G4:1.5 E4:0.5 E4:1 D4:1 C4:2"
HARK_3 = "C5:1 C5:1 C5:1 F4:1 Bb4:1 A4:1 A4:1 G4:1"  # twice: "Joyful all ye nations rise"
HARK_4 = "D5:1 D5:1 D5:1 C5:1 Bb4:1 A4:1 Bb4:2 G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 A4:2"
HARK_5 = "D5:1.5 D5:0.5 D5:1 C5:1 Bb4:1 A4:1 Bb4:2 G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 F4:2"
HARK_B = " ".join([HARK_3, HARK_3, HARK_4, HARK_5])  # bars 9-20
HARK = " ".join([HARK_1, HARK_2, HARK_B])
HARK_PROG = ("F69:4 Dm7:2 C13sus4:2 Am7:2 Bbmaj9:2 C13sus4:2 F69:2 "
             "F69:2 Dm7:2 Bbmaj9:2 C13sus4:2 Gm9:2 C9:2 C13:4 "
             "F69:2 Dm7:2 Gm9:2 C13sus4:2 Am7:2 Dm7:2 Bbmaj9:2 C13sus4:2 "
             "Bbmaj9:4 Gm9:2 C9sus4:2 Gm9:2 C13sus4:2 C9sus4:2 F69:2 "
             "Bbmaj9:2 Am7:2 Gm9:2 Ebmaj9:2 Gm9:2 C13sus4:2 C9sus4:2 F69:2")
HARK_PROG2 = ("F69/A:2 Dm7:2 Gm9:2 C13sus4:2 Am7:2 Dm7:2 Bb69:2 C13sus4:2 "
              "Gm9:2 Bb69:2 Gm9:2 Ebmaj9:2 Gm9:2 C13sus4:2 C9sus4:2 F69:2 "
              "Dm7:2 Am7:2 Gm9:2 C9sus4:2 Gm9:2 C13sus4:2 C9sus4:2 F69:2")

SNOW_F = "G5:0.5 D5:0.5 E5:3"        # snow motif (Eb6 Bb5 C6 in D-flat) in F
SNOW_BB = "C6:0.5 G5:0.5 A5:1"       # and in B-flat, for the pivot
JB_HEAD_F = "A5:1 A5:1 A5:2 A5:1 A5:1 A5:2"

INTRO_PROG = "Fmaj9:6 Bbmaj7#11/F:6 Gm9:3 Fmaj9/A:3 Bbmaj9:3 C13sus4:3"
INTER_PROG = "Dm9:4 Bbmaj7#11:4 Gm9:4 Fmaj9/A:4 Bbmaj7#11:4 C13sus4:4"
CODA_PROG = "Fmaj9:4 Bbmaj7#11/F:4 Ebmaj9/F:4 F13sus4:2 F13:2"


def build():
    # Intro (3/4): out of Region 2's C9 into a shimmering F; snow motif on the bells, pedal F in the bass.
    b = P.block("r03-intro", 8, meter="3/4", seg=4)
    arp_keys(b, INTRO_PROG, speeds=(3, 4), lo="A3", hi="E5")
    sparkle(b, INTRO_PROG)
    pads(b, "r:6 " + " ".join(INTRO_PROG.split()[1:]))
    b.line("bellL", place(24, (1, SNOW_F)), human=1)
    b.line("bellR", place(24, (7, "G5:0.5 D5:0.5 E5:2"), (16, "A5:0.5 G5:0.5 C6:2")), human=1)
    b.line("bass", "F2:6 F2:6 G1:3 A1:3 Bb1:3 C2:3")
    b.fcurve("sid1", (0, -250), (8, 0)).fcurve("sid5", (0, -200), (8, 50)).fcurve("sid8", (0, -250), (8, 0))
    b.dyn(KEYS, (0, 6), (8, 8)).dyn(PADS, (2, 2), (8, 5)).dyn("bass", (0, 7), (8, 9))
    b.dyn(["keysL3", "keysR3"], (0, 3), (8, 5))

    # The First Noel, first statement: verse phrase 1 on the flute (wind), phrase 2 on the voice with a
    # vibraphone counter-line, the refrain on the lead with bells an octave above.
    b = P.block("noel", 25, meter="3/4", seg=4)
    arp_pair(b, NOEL_PROG, lo="C3", hi="F4")
    arp_keys(b, NOEL_PROG, lo="C4", hi="A5", n=3, speeds=(4, 3), against=[NOEL])
    pads(b, NOEL_PROG, lo="A3", hi="A4", against=[NOEL])
    v1, v2, rf = 2, 26, 50  # pickup starts
    b.line("wind", place(75, (v1, PICK + " " + NOEL_PH + " A4:2")), inst="flute", human=1)
    b.line("lead2", place(75, (v2, PICK + " " + NOEL_PH + " A4:2")), human=1)
    b.line("lead", place(75, (rf, PICK + " " + NOEL_REF + " A4:3")), human=1)
    b.line("bellL", place(75, (rf + 1, octave(NOEL_REF, 1))), human=1)
    gl = guide_line(NOEL_PROG, "F5", "D6", against=NOEL)
    b.line("vib", place(75, (27, ev_str(_cut(gl, 27, 48)))), human=1)
    b.line("bass", two_feel(NOEL_PROG, meter=3))
    b.fcurve("sid1", (0, -100), (16, 150), (25, -50)).fcurve("sid5", (0, -50), (18, 200), (25, 0))
    b.fcurve("sid8", (0, -150), (17, 200), (25, 0)).fcurve("sid2", (0, 0), (8, 100))
    b.dyn("wind", (0, 9), (4, 11), (8, 9)).dyn("lead2", (8, 9), (12, 11), (16, 9))
    b.dyn("lead", (16, 10), (20, 12), (25, 9)).dyn("bellL", (16, 6), (22, 7)).dyn("vib", (8, 5), (14, 7), (16, 5))
    b.dyn(["pluckL2", "pluckR1"], (0, 7), (16, 9), (25, 6)).dyn(["keysL1", "keysR1"], (0, 5), (16, 8), (25, 6))
    b.dyn(PADS, (0, 3), (16, 7), (25, 5)).dyn("bass", (0, 9), (25, 10))

    # Hark! The Herald Angels Sing, first statement: the flugelhorn (brass) in its warm low register for the
    # first 8 bars, the voice for "Joyful all ye nations", the lead an octave up for the last 8 bars; guide-tone
    # counter-melody on the clarinet, ostinato guitars, sparkle and very soft brushes in the second half.
    b = P.block("hark", 20)
    arp_keys(b, HARK_PROG, speeds=(2, 3), against=[HARK, octave(HARK_B, 1)])
    sparkle(b, HARK_PROG, against=[octave(HARK, 1)])
    arp_pair_at(b, 32, " ".join(HARK_PROG.split()[14:]), lo="C3", hi="F4", pattern=(0, 2, 1, 3, 1, 2),
                unit=F(3, 4), roles=("pluckL1", "pluckR2"))
    pads(b, HARK_PROG, against=[HARK])
    b.line("brass", place(80, (0, HARK_1 + " " + HARK_2)), human=1)
    b.line("lead2", place(80, (32, HARK_3 + " " + HARK_3)), human=1)
    b.line("lead", place(80, (48, octave(HARK_4 + " " + HARK_5, 1))), human=1)
    cm = guide_line(HARK_PROG, "F4", "D5", against=HARK)
    b.line("wind", [("r", F(32))] + _cut(cm, 32, 80), human=1)
    b.line("vib", place(80, (28, "E5:1 D5:1 C5:2")), human=1)
    b.line("bass", two_feel(HARK_PROG, approach=0.5))
    b.line("percL", "r:48 " + "r:1 w:1 r:1 w:1 " * 7 + "r:4")
    b.fcurve("sid1", (0, 0), (10, 200), (20, 50)).fcurve("sid5", (0, 50), (14, 300), (20, 50))
    b.fcurve("sid8", (0, -50), (14, 250), (20, 0)).fcurve("sid6", (0, -50), (4, 150), (8, 50))
    b.fcurve("sid2", (8, -50), (16, 150), (20, 0))
    b.dyn("brass", (0, 9), (2, 11), (4, 10), (6, 12), (8, 9)).dyn("lead2", (8, 9), (10, 11), (12, 10))
    b.dyn("lead", (12, 10), (16, 12), (18, 11), (20, 9)).dyn("wind", (8, 5), (16, 8), (20, 6)).dyn("vib", (7, 7))
    b.dyn(KEYS, (0, 7), (14, 9), (20, 7)).dyn(["keysL3", "keysR3"], (0, 3), (14, 6), (20, 4))
    b.dyn(["pluckL1", "pluckR2"], (8, 5), (16, 8), (20, 6)).dyn("percL", (12, 2), (16, 4), (20, 2))
    b.dyn(PADS, (0, 5), (14, 9), (20, 6)).dyn("bass", (0, 10), (20, 10))

    # Interlude: both carols in dialogue, thin: Hark's head on the vibraphone, the Noel incipit on the flute,
    # Noel's "F E D C" on the vibraphone and Hark's "Bb A Bb" cadence on the clarinet; pads enter late.
    b = P.block("noel-interlude", 6)
    arp_keys(b, INTER_PROG, speeds=(4, 3), lo="A3", hi="E5", n=3)
    b.line("vib", place(24, (0, "C5:1 F5:1 F5:1.5 E5:0.5 F5:1 A5:1 A5:1 G5:1"), (16, "F5:1 E5:1 D5:1 C5:1")), human=1)
    b.line("wind", place(24, (8, "A4:0.5 G4:0.5 F4:1.5 G4:0.5 A4:0.5 Bb4:0.5 C5:4"), (20, "D5:1 C5:1 Bb4:2")),
           inst="flute", human=1)
    pads(b, "r:12 " + " ".join(INTER_PROG.split()[3:]), against=[_s(b, "vib"), _s(b, "wind")])
    b.line("bass", "D2:8 G1:4 A1:4 Bb1:4 C2:4")
    b.line("bellR", place(24, (13, "G5:0.5 D5:0.5 E5:2.5")), human=1)
    b.fcurve("sid1", (0, -200), (6, 0)).fcurve("sid5", (0, -150), (4, 150), (6, 0)).fcurve("sid8", (3, -200), (6, 50))
    b.dyn(["keysL1", "keysR1"], (0, 5), (4, 7), (6, 6)).dyn("vib", (0, 8), (4, 7), (6, 8))
    b.dyn("wind", (2, 9), (4, 10), (6, 9)).dyn(PADS, (3, 2), (6, 5)).dyn("bass", (0, 8), (6, 9))

    # The First Noel, second statement, reharmonised: verse phrase 1 as a music box (bells and vibraphone in
    # octaves, nothing but a high arpeggio and bass), phrase 2 on the flugelhorn, the refrain on the lead with a
    # guide-tone counter-melody on the voice, guitars and the sparkle layer.
    b = P.block("noel2", 25, meter="3/4", seg=4)
    arp_keys(b, NOEL_PROG2, lo="C4", hi="A5", n=3, speeds=(3, 4), against=[NOEL])
    sparkle(b, " ".join(NOEL_PROG2.split()[:9]) + " " + " ".join(NOEL_PROG2.split()[9:]), against=[octave(NOEL, 1)])
    arp_pair_at(b, 27, " ".join(NOEL_PROG2.split()[9:]), lo="C3", hi="F4")
    pads(b, "r:27 " + " ".join(NOEL_PROG2.split()[9:]), lo="A3", hi="A4", against=[NOEL])
    b.line("bellL", place(75, (v1, octave(PICK + " " + NOEL_PH, 1) + " A5:2")), human=1)
    b.line("vib", place(75, (v1, PICK + " " + NOEL_PH + " A4:2")), human=1)
    b.line("brass", place(75, (v2, PICK + " " + NOEL_PH + " A4:2")), human=1)
    b.line("lead", place(75, (rf, PICK + " " + NOEL_REF + " A4:3")), human=1)
    cm = guide_line(NOEL_PROG2, "A3", "F4", against=NOEL)
    b.line("lead2", [("r", F(51))] + _cut(cm, 51, 75), human=1)
    b.line("bellR", place(75, (72, "A5:1 A5:1 A5:1")), human=1)
    b.line("bass", two_feel(NOEL_PROG2, meter=3))
    b.line("percR", "r:51 " + "r:1 z:0.5 r:0.5 z:0.5 r:0.5 " * 7 + "r:3")
    b.fcurve("sid1", (0, -150), (16, 200), (25, 0)).fcurve("sid5", (0, -100), (18, 250), (25, 50))
    b.fcurve("sid8", (8, -150), (18, 250), (25, 0)).fcurve("sid6", (8, 0), (12, 200), (16, 50))
    b.dyn("bellL", (0, 8), (4, 9), (8, 8)).dyn("vib", (0, 7), (8, 7)).dyn("brass", (8, 9), (12, 11), (16, 9))
    b.dyn("lead", (16, 10), (20, 12), (25, 10)).dyn("lead2", (16, 5), (22, 8), (25, 6))
    b.dyn(["keysL1", "keysR1"], (0, 5), (16, 8), (25, 7)).dyn(["keysL3", "keysR3"], (0, 3), (16, 6), (25, 4))
    b.dyn(["pluckL2", "pluckR1"], (9, 6), (18, 9), (25, 7)).dyn(PADS, (9, 3), (18, 8), (25, 6))
    b.dyn("percR", (17, 2), (21, 4), (25, 3)).dyn("bass", (0, 8), (25, 10)).dyn("bellR", (24, 6))

    # Hark!, second half (bars 9-20) reharmonised: lead and flugelhorn in octaves for "Hark! the herald angels
    # sing", counter-melody on the voice, ostinato guitars, brushes.
    b = P.block("hark2", 12)
    arp_keys(b, HARK_PROG2, speeds=(2, 2), against=[octave(HARK_B, 1)])
    sparkle(b, HARK_PROG2, against=[octave(HARK_B, 1)])
    ostinato(b, HARK_PROG2, lo="A3", hi="A4")
    cm = guide_line(HARK_PROG2, "F3", "D4", against=HARK_B)
    pads(b, HARK_PROG2, against=[HARK_B, ev_str(cm)])
    b.line("lead", place(48, (0, octave(HARK_3, 1)), (16, octave(HARK_4 + " " + HARK_5, 1))), human=1)
    b.line("vib", place(48, (8, octave(HARK_3, 1))), human=1)
    b.line("brass", place(48, (16, HARK_4 + " " + HARK_5)), human=1)
    b.line("lead2", cm, human=1)
    b.line("bass", two_feel(HARK_PROG2, approach=0.6))
    b.line("percL", "r:1 w:1 r:1 w:1 " * 10 + "r:8")
    b.fcurve("sid1", (0, 100), (8, 300), (12, 0)).fcurve("sid5", (0, 150), (8, 350), (12, 50))
    b.fcurve("sid8", (0, 50), (8, 300), (12, 0)).fcurve("sid6", (4, 50), (8, 250), (12, 0))
    b.dyn("lead", (0, 10), (4, 11), (8, 12), (10, 12), (12, 9)).dyn("vib", (2, 7)).dyn("brass", (4, 9), (8, 11), (12, 8))
    b.dyn("lead2", (0, 5), (8, 8), (12, 5)).dyn(KEYS, (0, 8), (8, 10), (12, 7))
    b.dyn(["keysL3", "keysR3"], (0, 4), (8, 6), (12, 3)).dyn(["pluckL1", "pluckR2"], (0, 6), (8, 8), (12, 5))
    b.dyn("percL", (0, 3), (8, 5), (12, 2)).dyn(PADS, (0, 6), (8, 9), (12, 6)).dyn("bass", (0, 10), (12, 10))

    # Coda: Jingle Bells head on the bells over F, then Ebmaj9/F -> F13sus4 -> F13 (V of B-flat) with the snow
    # motif in B-flat on the last chord.
    b = P.block("noel-coda", 4)
    arp_keys(b, CODA_PROG, speeds=(3, 4))
    pads(b, CODA_PROG)
    b.line("bellR", place(16, (0, JB_HEAD_F)), human=1)
    b.line("vib", place(16, (8, "Bb4:1 A4:1 Bb4:2")), human=1)
    b.line("bellL", place(16, (14, SNOW_BB)), human=1)
    b.line("bass", "F2:8 F2:4 F1:4")
    b.fcurve("sid1", (0, 0), (4, -200)).fcurve("sid5", (0, 50), (4, -150)).fcurve("sid8", (0, 0), (4, -150))
    b.dyn(KEYS, (0, 7), (4, 6)).dyn(PADS, (0, 6), (4, 4)).dyn("bass", (0, 9), (4, 8))
    b.dyn("bellR", (0, 7)).dyn("vib", (2, 7)).dyn("bellL", (3, 8))


def _s(b, role):
    return ev_str(b.lines[role])


def _cut(events, lo, hi):
    """Events of a (token, dur) list between beat lo and hi, truncated at the edges."""
    out, pos = [], F(0)
    for tok, d in events:
        s, e = pos, pos + d
        pos = e
        if e <= lo or s >= hi:
            continue
        out.append((tok, min(e, hi) - max(s, lo)))
    return out
