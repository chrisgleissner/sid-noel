"""Region 8: Gloria. Angels We Have Heard on High as a bright antiphonal anthem, F major, 4/4 at 94 BPM.

Revision 5 (docs/briefs/recompose-traditional.md, docs/reviews/timbre-lab.md). The old breath lead in octaves 6-7
swelled to full volume on every note; it is gone. Now a clean trumpet (a square with a soft attack and a late, narrow
vibrato, written in octave 4-5) sings the verse over plucked harps and a pizzicato bass, with a string pad. In the
Gloria the melisma is passed bar by bar between two violins, left and right, as two choirs answer each other in a
church; the trumpet returns for "in excelsis Deo" with the violins a third below. The second stanza gives the verse
to the left violin with a flute descant above it, adds timpani and moves a little faster; the last Gloria broadens.
A short coda turns from F through B-flat and C minor to E-flat 7, the dominant of Region 9's A-flat.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, counter_line, split_at  # noqa: F401
from instruments import inst, pwm, fenv, vib, strike
from trad import bass_pattern, broken, chorale

FPB8 = 32
FPB8_PUSH = 28

# ---------------------------------------------------------------------------------------------------------------------
# Material: Angels We Have Heard on High (French traditional "Les anges dans nos campagnes"), F major, 4/4.
ANG_VERSE = "A4:1 A4:1 A4:1 C5:1 C5:1.5 Bb4:0.5 A4:2 A4:1 G4:1 A4:1 C5:1 A4:1.5 G4:0.5 F4:2"     # 16 beats
ANG_MELISMA = ("C5:2 D5:0.5 C5:0.5 Bb4:0.5 A4:0.5 Bb4:2 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 "
               "A4:2 Bb4:0.5 A4:0.5 G4:0.5 F4:0.5 G4:1.5 C4:0.5 C4:2")                       # 16 beats
ANG_EXC1 = "F4:1 G4:1 A4:1 Bb4:1 A4:2 G4:2"                                                    # 8 beats
ANG_EXC2 = "F4:1 G4:1 A4:1 Bb4:1 A4:2 G4:2 F4:4"                                               # 12 beats
VERSE = ANG_VERSE + " " + ANG_VERSE                                                            # 32 beats
V_PROG = "F:2 Dm:1 F/C:1 C:2 F:2 F:1 C/E:1 F:1 Am:1 Dm:1 C:1 F:2"
M_PROG = "F:4 Bb:4 F:2 Dm:2 C:2 C7:2"
E1_PROG = "F:1 C/E:1 Dm:1 Bb:1 F/C:2 C:2"
E2_PROG = "F:1 C/E:1 Dm:1 Bb:1 F/C:2 C7:2 F:4"
STANZA = " ".join([VERSE, ANG_MELISMA, ANG_EXC1, ANG_MELISMA, ANG_EXC2])                        # 84 beats
S_PROG = " ".join([V_PROG, V_PROG, M_PROG, E1_PROG, M_PROG, E2_PROG])
INTRO = "F:4 Bb/F:4 C7/E:4 F:4"
CODA = "F:4 Bb:4 Cm7:4 Eb7:4"


def seg(line, a, e):
    """The part of `line` from beat a to beat e."""
    return split_at(split_at(line, a)[1], e - a)[0]


def antiphony(at):
    """The melisma split bar by bar: (left, right) lines over the 84-beat stanza, bars 1 and 3 left, 2 and 4 right."""
    left, right = [], []
    for start in at:
        for k in range(4):
            (left if k % 2 == 0 else right).append((start + 4 * k, seg(ANG_MELISMA, 4 * k, 4 * k + 4)))
    return place(84, *left), place(84, *right)


# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Trumpet: a nearly square pulse, a soft attack, full sustain; a narrow vibrato only on held notes.
    "r08_trumpet": inst("pulse", [2, 6, 11, 7], pulse=pwm(0.46, 0.5, 90), vibrato=vib(0.06, 5.2, 30, 30)),
    # Violins on the filtered third channels of SIDs 2 (left) and 6 (right).
    "r08_violin": inst("sawtooth", [3, 6, 11, 7], filt=fenv("1600Hz", 2, "lowpass"), vibrato=vib(0.06, 5.5, 24, 30)),
    # Flute descant on SID 3: a triangle with a late vibrato.
    "r08_flute": inst("triangle", [3, 5, 12, 8], vibrato=vib(0.07, 5.0, 30, 30)),
    # Harps: plucked triangles.
    "r08_harp": inst("triangle", [0, 8, 3, 8]),
    # Pizzicato bass through the SID 4 low-pass.
    "r08_pizz": inst("triangle", [0, 7, 2, 7], filt=fenv("700Hz", 2, "lowpass")),
    # String pad on SID 8.
    "r08_strings": inst("sawtooth", [8, 6, 11, 10], filt=fenv("900Hz", 2, "lowpass")),
    "r08_timp": inst("triangle", [1, 9, 0, 9], table=strike("tri", 12, first="noise"), hr=("test", 2)),
})

PAD = ("padL1", "padL2", "padL3")


def _harps(b, prog):
    b.line("pluckL2", broken(prog, [0, 1, 2, 1], "F3", "D4", unit=F(1, 2), key="hL", inst="r08_harp"))
    b.line("pluckR2", broken(prog, [2, 1, 0, 1], "A3", "F4", unit=F(1, 2), key="hR", inst="r08_harp"))


def _pad(b, prog, against, key, lo="A3", hi="F4"):
    for role, ln in zip(PAD, chorale(prog, 3, lo, hi, key=key, avoid=against)):
        b.line(role, ln, inst="r08_strings")


def build():
    # Intro, 4 bars: harps and pizzicato.
    b = P.block("g-intro", 4, fpb=FPB8)
    _harps(b, INTRO)
    b.line("bass", bass_pattern(INTRO, 29, ("R", "-", "5", "-"), 1, inst="r08_pizz"))
    b.dyn(["pluckL2", "pluckR2"], (0, 6), (4, 8)).dyn("bass", (0, 9))

    # Stanza 1, 21 bars: the trumpet's verse; the violins' antiphonal Gloria; the trumpet's "in excelsis".
    b = P.block("g-s1", 21, fpb=FPB8)
    b.line("lead", place(84, (0, VERSE), (48, ANG_EXC1), (72, ANG_EXC2)), inst="r08_trumpet")
    left, right = antiphony((32, 56))
    b.line("wind", left, inst="r08_violin")
    b.line("brass", right, inst="r08_violin")
    _harps(b, S_PROG)
    b.line("bass", bass_pattern(S_PROG, 29, ("R", "-", "5", "-"), 1, inst="r08_pizz"))
    _pad(b, S_PROG, [STANZA], "p1")
    b.dyn("lead", (0, 11), (8, 12), (21, 12)).dyn(["wind", "brass"], (8, 11), (14, 12))
    b.dyn(["pluckL2", "pluckR2"], (0, 7)).dyn("bass", (0, 10)).dyn(list(PAD), (0, 4), (8, 6), (21, 6))
    b.fcurve("sid8", (0, 0), (8, 80), (21, 0))
    b.tempo((20, 36))

    # Stanza 2, 21 bars, a little faster: the left violin sings the verse, the flute a descant; the Gloria as
    # before with timpani; the last "in excelsis" broadens.
    b = P.block("g-s2", 21, fpb=FPB8_PUSH)
    b.line("wind", place(84, (0, VERSE), (32, seg(antiphony((32, 56))[0], 32, 84))), inst="r08_violin")
    b.line("brass", antiphony((32, 56))[1], inst="r08_violin")
    b.line("lead", place(84, (48, ANG_EXC1), (72, ANG_EXC2)), inst="r08_trumpet")
    desc = counter_line(V_PROG + " " + V_PROG, "C5", "A5", against=[VERSE], rhythm=[[2, 2], [4], [1, 1, 2], [4]],
                        start="F5", inst="r08_flute")
    b.line("lead2", place(84, (0, desc)))
    alto = chorale(S_PROG, 1, "C4", "G4", key="alto", avoid=[STANZA])[0]
    b.line("pluckR1", place(84, (48, seg(alto, 48, 56)), (72, seg(alto, 72, 84))), inst="r08_violin")
    _harps(b, S_PROG)
    b.line("bass", bass_pattern(S_PROG, 29, ("R", "3", "5", "3"), 1, inst="r08_pizz"))
    _pad(b, S_PROG, [STANZA, desc], "p2")
    b.line("kick", place(84, *[(32 + 4 * k, "F2:1") for k in range(4)], *[(56 + 4 * k, "C2:1") for k in range(4)],
                         (72, "F2:1"), (76, "C2:1"), (80, "F2:1")), inst="r08_timp")
    b.dyn("wind", (0, 11), (8, 12)).dyn("brass", (8, 12)).dyn("lead2", (0, 8), (8, 7)).dyn("lead", (12, 12), (21, 13))
    b.dyn("pluckR1", (0, 8)).dyn(["pluckL2", "pluckR2"], (0, 7)).dyn("bass", (0, 10))
    b.dyn(list(PAD), (0, 6), (14, 8), (21, 7)).dyn("kick", (8, 8), (18, 10))
    b.fcurve("sid8", (0, 40), (14, 160), (21, 40))
    b.tempo((18, 32), (19, 36), (20, 40))

    # Coda, 4 bars: F, B-flat, C minor, E-flat 7.
    b = P.block("g-coda", 4, fpb=FPB8)
    b.line("lead", "C5:4 D5:4 Eb5:4 Db5:4", inst="r08_trumpet")
    _harps(b, CODA)
    b.line("bass", bass_pattern(CODA, 29, ("R", "-", "-", "-"), 1, inst="r08_pizz"))
    _pad(b, CODA, ["C5:4 D5:4 Eb5:4 Db5:4"], "p3")
    b.dyn("lead", (0, 11), (4, 9)).dyn(["pluckL2", "pluckR2"], (0, 7), (4, 5)).dyn("bass", (0, 9))
    b.dyn(list(PAD), (0, 7), (4, 5))
    b.tempo((2, 36), (3, 44))
