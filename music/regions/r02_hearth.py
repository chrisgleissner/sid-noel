"""Region 2: Hearth. Good King Wenceslas (4/4) and O Tannenbaum (3/4) in A-flat major.

Enters from Region 1's D-flat (IV of A-flat) and ends on D-flat maj7#11 -> C9, the dominant of Region 3's F.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS, beats_of, octave, transpose  # noqa: F401

# ---------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in A-flat, quarter note = 1 beat.

# Good King Wenceslas (Piae Cantiones 1582, words Neale 1853). Standard hymn version, 17 bars of 4/4; the last
# line has three bars ("fu-" two halves, "-el" a whole note).
GKW_L1 = "Ab4:1 Ab4:1 Ab4:1 Bb4:1 Ab4:1 Ab4:1 Eb4:2 F4:1 Eb4:1 F4:1 G4:1 Ab4:2 Ab4:2"
GKW_L3 = "Eb5:1 Db5:1 C5:1 Bb4:1 C5:1 Bb4:1 Ab4:2 F4:1 Eb4:1 F4:1 G4:1 Ab4:2 Ab4:2"
GKW_L4 = "Eb4:1 Eb4:1 F4:1 G4:1 Ab4:1 Ab4:1 Bb4:2 Eb5:1 Db5:1 C5:1 Bb4:1 Ab4:2 Db5:2 Ab4:4"
GKW = " ".join([GKW_L1, GKW_L1, GKW_L3, GKW_L4])  # 68 beats

# First statement: gentle diatonic jazz voicings.
GKW_PROG = ("Ab69:4 Fm9:2 Eb13sus4:2 Db69:2 Eb9:2 Ab69:2 Bbm9:2 "
            "Ab69:2 Ab69/C:2 Db69:4 Bbm9:2 Eb9:2 Ab69:2 Ab9:2 "
            "Db69:2 Cm7:2 Fm9:2 Bbm9:2 Db69:2 Eb9:2 Ab69:2 Eb13sus4:2 "
            "Db69:2 Eb9:2 Fm9:2 Eb13sus4:2 Bbm9:2 Db69:2 Eb13sus4:2 Db69:2 Ab69:4 Dbmaj7#11:4")
# Second statement: reharmonised (G-flat maj9 as a warm Mixolydian colour, A-flat 13 into D-flat).
GKW_PROG2 = ("Ab69:2 Fm9:2 Db69:2 Cm7:2 Bbm7:2 Eb13:2 Ab69/C:2 Db69:2 "
             "Bbm7:2 Gbmaj9:2 Fm9:2 Eb9sus4:2 Db69:2 Eb9:2 Ab69:2 Ab13:2 "
             "Db69:2 Cm7:2 Fm9:2 Bbm7:2 Bbm7:2 Eb13:2 Fm9:2 Eb13sus4:2 "
             "Db69:2 Eb9:2 Fm9:2 Eb13sus4:2 Bbm7:2 Db69:2 Eb13sus4:2 Db69:2 Ab69:4 Db69:4")

# O Tannenbaum (German folk tune, words Anschuetz 1824), 3/4 with eighth-note pickups. Form A A B A, 16 bars.
TB_A = "Ab4:0.75 Ab4:0.25 Ab4:1 Bb4:1 C5:0.75 C5:0.25 C5:1.5 C5:0.5 Bb4:0.5 C5:0.5 Db5:1 G4:1 Bb4:1 Ab4:1"  # 11
TB_B = "Eb5:0.5 C5:0.5 F5:1.5 Eb5:0.5 Eb5:0.5 Db5:0.5 Db5:1.5 Db5:0.5 Db5:0.5 Bb4:0.5 Eb5:1.5 Db5:0.5 Db5:0.5 C5:0.5 C5:1"  # 11
# Block of 17 bars: one lead-in bar ending with the pickup, then A A B A; the last note is held.
TB = ("r:2.5 Eb4:0.5 " + TB_A + " r:0.5 Eb4:0.5 " + TB_A + " r:0.5 Eb5:0.5 " + TB_B + " r:0.5 Eb4:0.5 "
      + TB_A[:-len("Ab4:1")] + "Ab4:2")
TB_PROG = ("Eb13sus4:3 "
           "Ab69:3 Fm9:3 Bbm9:2 Eb9:1 Ab69:3 "
           "Ab69/C:3 Fm9:3 Bbm9:2 Eb9:1 Ab69:2 Ab9:1 "
           "Dbmaj9:3 Bbm9:3 Eb13sus4:3 Fm9:2 Eb13sus4:1 "
           "Ab69:3 Dbmaj9:3 Bbm9:2 Eb9:1 Eb13sus4:1 Ab69:2")
TB_PROG2 = ("Eb13sus4:3 "
            "Ab69:3 Ab69/C:3 Bbm9:2 Eb13:1 Fm9:3 "
            "Dbmaj9:3 Fm9:3 Bbm9:2 Eb9:1 Ab69:2 Ab13:1 "
            "Dbmaj9:3 Gbmaj9:3 Eb13sus4:3 Fm9:2 Eb13sus4:1 "
            "Ab69:3 Fm9:3 Bbm9:2 Eb9:1 Eb13sus4:1 Ab69:2")

# Snow motif (bells Eb6 Bb5 C6 in D-flat) transposed to A-flat, and to F for the pivot.
SNOW_AB = "Bb5:0.5 F5:0.5 G5:3"
SNOW_F = "G5:0.5 D5:0.5 E5:3"
# Jingle Bells head motif in A-flat ("jingle bells, jingle bells").
JB_HEAD = "C6:1 C6:1 C6:2 C6:1 C6:1 C6:2"

INTRO_PROG = "Dbmaj7#11:4 Bbm9:4 Fm9:4 Eb13sus4:4"
INTER_PROG = "Dbmaj7#11:4 Cm7:2 Fm9:2 Bbm9:4 Eb13sus4:2 Eb9:2 Dbmaj9:4 Cm7:2 Fm9:2 Bbm11:4 Eb13sus4:4"
CODA_PROG = ("Dbmaj9:2 Eb9:2 Fm9:2 Eb13sus4:2 Bbm9:2 Dbmaj9:2 Eb13sus4:2 Db69:2 Ab69:4 "
             "Bbm9:2 Eb9:2 Ab69:4 Fm9:4 Bbm9:2 Eb9:2 Ab69:4 "
             "Dbmaj7#11:4 C9:4")


def place(total, *items):
    """Note string of total beats with each (start, text) fragment at its start beat and rests between."""
    out, pos = [], F(0)
    for start, txt in items:
        start = F(start)
        assert start >= pos, (start, pos)
        if start > pos:
            out.append(f"r:{float(start - pos):g}")
        out.append(txt)
        pos = start + beats_of(txt)
    if total > pos:
        out.append(f"r:{float(total - pos):g}")
    return " ".join(out)


def build():
    # Intro: from Region 1's D-flat, the snow motif in A-flat, a soft arpeggio bed and the bass walking down.
    b = P.block("r02-intro", 4)
    arp_keys(b, INTRO_PROG, speeds=(3, 4))
    sparkle(b, INTRO_PROG)
    pads(b, "r:4 " + " ".join(INTRO_PROG.split()[1:]))
    b.line("bellL", place(16, (1, SNOW_AB), (10, "Bb5:0.5 F5:0.5 G5:2")), human=1)
    b.line("bellR", place(16, (5, "F5:0.5 Eb5:0.5 Db5:2")), human=1)
    b.line("bass", "Db2:4 Bb1:4 F1:4 Eb2:4")
    b.fcurve("sid1", (0, -250), (4, -50)).fcurve("sid5", (0, -200), (4, 50)).fcurve("sid8", (0, -250), (4, 0))
    b.dyn(KEYS, (0, 6), (4, 8)).dyn(PADS, (1, 2), (4, 5)).dyn("bass", (0, 7), (4, 9))
    b.dyn(["keysL3", "keysR3"], (0, 3), (4, 5))

    # Good King Wenceslas, first statement: melody on the clarinet (wind), interlocking guitars, a guide-tone
    # counter-melody on the vibraphone in the second half, Jingle Bells answer in the last bars.
    b = P.block("wenceslas", 18)
    mel = GKW + " r:4"
    arp_keys(b, GKW_PROG, speeds=(2, 3), against=[mel])
    arp_pair(b, GKW_PROG, lo="Eb3", hi="Ab4")
    pads(b, GKW_PROG, against=[mel])
    b.line("wind", mel, human=1)
    gl = guide_line(GKW_PROG, "Eb5", "C6", against=mel)
    b.line("vib", [("r", F(32))] + _from(gl, 32, 64) + [("r", F(8))], human=1)
    b.line("bellR", place(72, (64, JB_HEAD)), human=1)
    b.line("bass", two_feel(GKW_PROG, approach=0.4))
    b.fcurve("sid1", (0, -50), (8, 150), (18, 0)).fcurve("sid5", (0, 0), (12, 200), (18, 50))
    b.fcurve("sid8", (0, -100), (12, 150), (18, 0)).fcurve("sid2", (0, -50), (8, 100), (16, 150), (18, 0))
    b.dyn("wind", (0, 9), (4, 11), (8, 10), (12, 12), (16, 10), (18, 8))
    b.dyn(KEYS, (0, 6), (12, 8), (18, 7)).dyn(PADS, (0, 4), (12, 7), (18, 5))
    b.dyn(["pluckL2", "pluckR1"], (0, 6), (8, 8), (16, 6)).dyn("vib", (8, 5), (14, 8), (16, 5))
    b.dyn("bass", (0, 9), (18, 10)).dyn("bellR", (16, 6), (18, 5))

    # O Tannenbaum, first statement (3/4): melody on the voice, waltzing bass, slow arpeggio, a high sparkle,
    # the vibraphone echoing phrase ends.
    b = P.block("tannenbaum", 17, meter="3/4", seg=4)
    arp_keys(b, TB_PROG, lo="Db4", hi="Bb5", n=3, speeds=(3, 4), against=[TB])
    sparkle(b, TB_PROG, against=[TB])
    pads(b, TB_PROG, lo="Ab3", hi="Ab4", against=[TB])
    b.line("lead2", TB, human=1)
    b.line("vib", place(51, (12, "Bb5:1 Ab5:2"), (24, "Ab5:1 Eb6:2"), (36, "C6:1 Bb5:1 Eb6:1")), human=1)
    b.line("bass", two_feel(TB_PROG, meter=3))
    b.line("percR", "r:12 " + "r:1 z:0.5 r:0.5 z:0.5 r:0.5 " * 12 + "r:3")
    b.fcurve("sid1", (0, -100), (12, 150), (17, -50)).fcurve("sid5", (0, -50), (10, 200), (17, 0))
    b.fcurve("sid8", (0, -150), (12, 200), (17, 0))
    b.dyn("lead2", (0, 8), (4, 10), (8, 9), (12, 11), (17, 8)).dyn(PADS, (0, 3), (12, 7), (17, 5))
    b.dyn(["keysL1", "keysR1"], (0, 6), (12, 8), (17, 6)).dyn(["keysL3", "keysR3"], (0, 3), (12, 5), (17, 3))
    b.dyn("vib", (4, 6), (12, 7)).dyn("percR", (4, 2), (12, 4), (17, 2)).dyn("bass", (0, 9), (17, 9))

    # Interlude: thin, both carols in dialogue over a D-flat Lydian colour: Wenceslas fragments on the vibraphone,
    # Tannenbaum fragments on the clarinet. No pads at first, the bass on long notes.
    b = P.block("hearth-interlude", 8)
    arp_keys(b, INTER_PROG, speeds=(4, 3), lo="Bb3", hi="F5", n=3)
    b.line("vib", place(32, (0, "Ab5:0.5 Ab5:0.5 Ab5:0.5 Bb5:0.5 Ab5:1 Eb5:1"),
                        (16, "Eb5:1 Db5:1 C5:1 Bb4:1 C5:1 Bb4:1 Ab4:2")), human=1)
    b.line("wind", place(32, (8, "Ab4:0.75 Ab4:0.25 Ab4:1 Bb4:1 C5:0.75 C5:0.25 C5:3"),
                         (24, "Eb5:0.5 C5:0.5 F5:1.5 Eb5:0.5 Eb5:0.5 Db5:0.5 Db5:3")), human=1)
    pads(b, "r:16 " + " ".join(INTER_PROG.split()[6:]), against=[b_str(b, "vib"), b_str(b, "wind")])
    b.line("bass", "Db2:8 Bb1:4 Eb2:4 Db2:4 C2:2 F1:2 Bb1:4 Eb2:4")
    b.line("bellL", place(32, (13, "Bb5:0.5 F5:0.5 G5:2.5")), human=1)
    b.fcurve("sid1", (0, -200), (6, 100), (8, -50)).fcurve("sid5", (0, -150), (5, 150), (8, 0))
    b.fcurve("sid8", (4, -200), (8, 50)).fcurve("sid2", (0, 0), (6, 150), (8, 50))
    b.dyn(["keysL1", "keysR1"], (0, 5), (4, 7), (8, 6)).dyn("vib", (0, 8), (4, 7), (6, 9), (8, 7))
    b.dyn("wind", (2, 9), (4, 10), (6, 11), (8, 9)).dyn(PADS, (4, 2), (8, 6)).dyn("bass", (0, 8), (8, 9))

    # Good King Wenceslas, second statement, reharmonised: the melody passes lead -> brass -> bells and
    # vibraphone (music box) -> lead, with a guide-tone counter-melody on the voice, the 3-against-4 guitar
    # ostinato, the sparkle layer and soft brushes.
    b = P.block("wenceslas2", 18)
    mel = GKW + " r:4"
    arp_keys(b, GKW_PROG2, speeds=(2, 2), against=[mel])
    sparkle(b, GKW_PROG2, against=[octave(GKW_L3, 1)])
    ostinato(b, GKW_PROG2)
    cm = guide_line(GKW_PROG2, "Bb3", "Gb4", against=mel)
    b.line("lead2", cm, human=1)
    pads(b, GKW_PROG2, against=[mel, ev_str(cm)])
    b.line("lead", place(72, (0, octave(GKW_L1, 0)), (48, GKW_L4)), human=1)
    b.line("brass", place(72, (16, GKW_L1)), human=1)
    b.line("bellL", place(72, (32, octave(GKW_L3, 1))), human=1)
    b.line("vib", place(72, (32, GKW_L3)), human=1)
    b.line("bass", two_feel(GKW_PROG2, approach=0.6))
    b.line("percL", "r:16 " + "r:1 w:1 r:1 w:1 " * 12 + "r:8")
    b.fcurve("sid1", (0, 50), (12, 250), (18, 50)).fcurve("sid5", (0, 100), (12, 300), (18, 50))
    b.fcurve("sid8", (0, 0), (12, 250), (18, 0)).fcurve("sid6", (4, 0), (6, 200), (8, 50))
    b.dyn("lead", (0, 10), (3, 12), (4, 10), (12, 11), (15, 13), (18, 9)).dyn("brass", (4, 9), (6, 11), (8, 9))
    b.dyn("bellL", (8, 8), (12, 9)).dyn("vib", (8, 8), (12, 9)).dyn("lead2", (0, 4), (12, 7), (18, 5))
    b.dyn(KEYS, (0, 7), (12, 9), (18, 7)).dyn(["pluckL1", "pluckR2"], (0, 5), (12, 8), (18, 5))
    b.dyn(["keysL3", "keysR3"], (0, 3), (12, 5), (18, 3)).dyn("percL", (4, 2), (12, 4), (16, 2))
    b.dyn(PADS, (0, 5), (12, 9), (18, 6)).dyn("bass", (0, 10), (18, 10))

    # O Tannenbaum, second statement: A on bells (music box) with a thin accompaniment, A on the clarinet,
    # B on the voice with the vibraphone below, the last A on the lead with everyone.
    b = P.block("tannenbaum2", 17, meter="3/4", seg=4)
    arp_keys(b, TB_PROG2, lo="Db4", hi="Bb5", n=3, speeds=(4, 3), against=[TB])
    sparkle(b, TB_PROG2, against=[octave(TB, 1)])
    arp_pair_at(b, 12, " ".join(TB_PROG2.split()[5:]), lo="Eb3", hi="Ab4")
    pads(b, "r:12 " + " ".join(TB_PROG2.split()[5:]), lo="Ab3", hi="Ab4", against=[TB])
    b.line("bellL", place(51, (2.5, "Eb5:0.5 " + octave(TB_A, 1))), human=1)
    b.line("wind", place(51, (14.5, "Eb4:0.5 " + TB_A)), human=1)
    b.line("lead2", place(51, (26.5, "Eb5:0.5 " + TB_B)), human=1)
    b.line("vib", place(51, (27, "Ab4:3 Bb4:3 Ab4:3 F4:2")), human=1)
    b.line("lead", place(51, (38.5, "Eb4:0.5 " + TB_A[:-len("Ab4:1")] + "Ab4:2")), human=1)
    b.line("bass", two_feel("r:3 " + " ".join(TB_PROG2.split()[1:]), meter=3))
    b.fcurve("sid1", (0, -150), (12, 200), (17, 0)).fcurve("sid5", (0, -100), (13, 250), (17, 0))
    b.fcurve("sid8", (4, -150), (13, 250), (17, 50))
    b.dyn("bellL", (0, 8), (4, 9)).dyn("wind", (4, 9), (6, 11), (8, 9)).dyn("lead2", (8, 9), (10, 11), (12, 9))
    b.dyn("vib", (8, 5), (12, 6)).dyn("lead", (12, 11), (14, 12), (17, 9))
    b.dyn(["keysL1", "keysR1"], (0, 5), (12, 8), (17, 7)).dyn(["keysL3", "keysR3"], (0, 3), (12, 6), (17, 4))
    b.dyn(["pluckL2", "pluckR1"], (4, 6), (12, 8), (17, 6)).dyn(PADS, (4, 3), (13, 8), (17, 6))
    b.dyn("bass", (0, 8), (17, 10))

    # Coda: the last Wenceslas line on the voice, Tannenbaum's "wie treu sind deine Blaetter" on the
    # vibraphone and the clarinet, then the snow motif in A-flat and in F over D-flat maj7#11 -> C9 (V of F).
    b = P.block("hearth-coda", 12)
    arp_keys(b, CODA_PROG, speeds=(3, 4), against=[GKW_L4])
    pads(b, CODA_PROG, against=[GKW_L4])
    arp_pair_at(b, 0, " ".join(CODA_PROG.split()[:9]), post=28, lo="Eb3", hi="Ab4")
    b.line("lead2", place(48, (0, GKW_L4)), human=1)
    b.line("vib", place(48, (21, "Bb5:0.5 C6:0.5 Db6:1 G5:1 Bb5:1 Ab5:3")), human=1)
    b.line("wind", place(48, (33, "Bb4:0.5 C5:0.5 Db5:1 G4:1 Bb4:1 Ab4:3")), human=1)
    b.line("bellR", place(48, (40, SNOW_AB)), human=1)
    b.line("bellL", place(48, (44, SNOW_F)), human=1)
    b.line("bass", two_feel(" ".join(CODA_PROG.split()[:-2]), approach=0.3) + [("Db2", F(4)), ("C2", F(4))])
    b.fcurve("sid1", (0, 50), (8, -100), (12, -200)).fcurve("sid5", (0, 100), (8, -50), (12, -150))
    b.fcurve("sid8", (0, 50), (8, 0), (12, -150))
    b.dyn("lead2", (0, 10), (3, 11), (5, 8)).dyn("vib", (5, 7), (8, 6)).dyn("wind", (8, 9), (10, 8))
    b.dyn(KEYS, (0, 8), (8, 7), (12, 6)).dyn(PADS, (0, 6), (10, 5), (12, 4))
    b.dyn(["pluckL2", "pluckR1"], (0, 6), (5, 4)).dyn("bass", (0, 9), (12, 8))
    b.dyn("bellR", (10, 7)).dyn("bellL", (11, 8))


def ev_str(ev):
    return " ".join(f"{t}:{float(d):g}" for t, d in ev)


def b_str(b, role):
    return ev_str(b.lines[role])


class _Capture:
    def __init__(self):
        self.lines = {}

    def line(self, role, ev, **kw):
        self.lines[role] = list(ev)


def arp_pair_at(b, pre, prog, post=0, **kw):
    """arp_pair over prog, with pre beats of rest before and post beats after (arp_pair cannot voice rests)."""
    cap = _Capture()
    arp_pair(cap, prog, **kw)
    for role, ev in cap.lines.items():
        b.line(role, ([("r", F(pre))] if pre else []) + ev + ([("r", F(post))] if post else []))


def _from(events, lo, hi):
    """Events of a (token, dur) list between beat lo and hi (cut on note boundaries or truncated)."""
    out, pos = [], F(0)
    for tok, d in events:
        s, e = pos, pos + d
        pos = e
        if e <= lo or s >= hi:
            continue
        out.append((tok, min(e, hi) - max(s, lo)))
    return out
