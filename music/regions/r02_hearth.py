"""Region 2: Hearth. A harmonium chorale and a Ländler, A-flat major.

Revision 5 (docs/briefs/recompose-traditional.md). Good King Wenceslas as a hymn at 75 BPM (40 frames per beat):
four-part harmony on a reed organ (pulse waves whose width breathes, on SID 8 and its detuned partner SID 9) over a
deep pedal bass. Verse 1 is the chorale alone; in verse 2 a clarinet sings the tune and a flute plays a slow
descant above it while the bass walks; verse 3 is the full chorale again with the descant. O Tannenbaum follows as
a gentle Ländler in 3/4 at 107 BPM (28 frames per beat): a deep bass on the downbeat, soft strummed chords on two
and three, the tune on an accordion-like reed; the second time on a horn with the flute above. The region slows
into C7, the dominant of Region 3's F.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, counter_line, split_at  # noqa: F401
from instruments import inst, pwm, fenv, vib
from trad import bass_pattern, afterbeats, chorale

FPB2 = 40
FPB2_TB = 28

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in A-flat, quarter note = 1 beat.

# Good King Wenceslas (Piae Cantiones, 1582; words Neale, 1853), 17 bars.
GKW_L1 = "Ab4:1 Ab4:1 Ab4:1 Bb4:1 Ab4:1 Ab4:1 Eb4:2 F4:1 Eb4:1 F4:1 G4:1 Ab4:2 Ab4:2"
GKW_L3 = "Eb5:1 Db5:1 C5:1 Bb4:1 C5:1 Bb4:1 Ab4:2 F4:1 Eb4:1 F4:1 G4:1 Ab4:2 Ab4:2"
GKW_L4 = "Eb4:1 Eb4:1 F4:1 G4:1 Ab4:1 Ab4:1 Bb4:2 Eb5:1 Db5:1 C5:1 Bb4:1 Ab4:2 Db5:2 Ab4:4"
GKW = " ".join([GKW_L1, GKW_L1, GKW_L3, GKW_L4])            # 68 beats
P_L1 = "Ab:2 Db:1 Eb:1 Ab:1 Fm:1 Eb:2 Db:1 Ab/C:1 Bbm7:1 Eb7:1 Ab:4"
P_L1B = "Ab:2 Db:1 Eb:1 Fm:1 Db:1 Eb:2 Db:1 Ab/C:1 Bbm7:1 Eb7:1 Ab:2 Ab7:2"
P_L3 = "Ab:1 Db:1 Ab/C:1 Eb:1 Fm:1 Eb:1 Ab:2 Db:1 Ab/C:1 Bbm7:1 Eb7:1 Ab:4"
P_L4 = "Ab:2 Db:1 Eb:1 Fm:1 Ab/C:1 Eb:2 Ab:1 Bbm7:1 Ab/C:1 Eb7:1 Ab:2 Db:2 Ab:4"
GKW_PROG = " ".join([P_L1, P_L1B, P_L3, P_L4])

# O Tannenbaum (German traditional, Anschütz 1824), 3/4: a lead-in bar ending with the pickup, then A A B A.
TB_A = "Ab4:0.75 Ab4:0.25 Ab4:1.5 Bb4:0.5 C5:0.75 C5:0.25 C5:1.5 C5:0.5 Bb4:0.5 C5:0.5 Db5:1 G4:1 Bb4:1 Ab4:1"
TB_B = ("Eb5:0.5 C5:0.5 F5:1.5 Eb5:0.5 Eb5:0.5 Db5:0.5 Db5:1.5 Db5:0.5 Db5:0.5 Bb4:0.5 Eb5:1.5 Db5:0.5 Db5:0.5 "
        "C5:0.5 C5:1")
TB_A_END = TB_A[:-len("Ab4:1")] + "Ab4:2"
TB = "r:2.5 Eb4:0.5 " + TB_A + " r:0.5 Eb4:0.5 " + TB_A + " r:0.5 Eb5:0.5 " + TB_B + " r:0.5 Eb4:0.5 " + TB_A_END
TA = "Ab:3 Ab:3 Eb7:3 Eb7:1 Ab:2"
TB_PROG = "Eb7:3 " + TA + " " + TA + " " + "Ab:1 Db:2 Bbm7:1 Eb7:2 Eb7:3 Ab:3 " + "Ab:3 Fm:3 Bbm7:1 Eb7:2 Eb7:1 Ab:2"

LINK = "Ab:4 Fm7:4 Bbm7:4 Eb7sus4:2 Eb7:2"           # chorale to Ländler, 4 bars of 4/4
CODA = "Db:3 Bbm7:3 Gm7b5:3 C7:9"                          # 3/4, into F

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Reed organ (harmonium): pulse whose width breathes, through the SID 8 low-pass; no vibrato.
    "r02_reed": inst("pulse", [4, 4, 12, 9], pulse=pwm(0.34, 0.48, 110), filt=fenv("1300Hz", 3, "lowpass")),
    # The chorale's top voice on the centre lead: the same reed, unfiltered but never narrower than a third.
    "r02_reedtop": inst("pulse", [4, 4, 12, 9], pulse=pwm(0.36, 0.48, 130)),
    # Pedal bass: a square through a low, slightly resonant low-pass: a deep, round 16-foot tone.
    "r02_pedal": inst("pulse", [3, 0, 15, 8], pw=0.5, filt=fenv("260Hz", 6, "lowpass")),
    # Walking bass (verse 2): plucked.
    "r02_pizz": inst("triangle", [0, 9, 4, 9], filt=fenv("500Hz", 3, "lowpass")),
    # Clarinet: a hollow square, soft attack, small late vibrato.
    "r02_clar": inst("pulse", [3, 6, 11, 8], pulse=pwm(0.46, 0.5, 90), vibrato=vib(0.07, 4.8, 30, 40)),
    # Flute descant above (unfiltered right SID): triangle, late vibrato.
    "r02_flute": inst("triangle", [4, 6, 12, 9], vibrato=vib(0.08, 5.0, 30, 40)),
    # Ländler strums: short chords on the quiet SIDs 1 and 5, through their low-pass.
    "r02_strum": inst("pulse", [0, 7, 0, 7], pw=0.5, filt=fenv("1800Hz", 2, "lowpass")),
    # Accordion-like reed for the Tannenbaum tune: two widths alternating every frame (a reedy chorus), soft
    # attack, a small vibrato on held notes.
    "r02_accord": inst("pulse", [2, 6, 11, 7], pulse=pwm(0.38, 0.46, 40), vibrato=vib(0.06, 5.5, 25, 20)),
    # Horn for the second Tannenbaum: sawtooth whose filter opens on each note (SID 2 voice 3 owns its filter).
    "r02_horn": inst("sawtooth", [4, 6, 11, 8], filt=fenv("450Hz", 4, "lowpass", (10, 20), (-2, 60))),
})

ORGAN = ("padL1", "padL2", "padL3")


def _organ(b, prog, melody, key, lo="Eb3", hi="Eb4"):
    for role, ln in zip(ORGAN, chorale(prog, 3, lo, hi, key=key, avoid=[melody])):
        b.line(role, ln, inst="r02_reed")


def build():
    # Intro, 2 bars: the organ chord and the pedal.
    b = P.block("h-intro", 2, fpb=FPB2)
    _organ(b, "Ab:4 Eb7sus4:2 Eb7:2", "", "org")
    b.line("bass", "Ab1:4 Eb2:4", inst="r02_pedal")
    b.dyn(list(ORGAN), (0, 5), (2, 7)).dyn("bass", (0, 8), (2, 10))
    b.fcurve("sid8", (0, -80), (2, 0))

    # Verse 1, 17 bars: the chorale. Ritardando in the last bar.
    b = P.block("h-gkw1", 17, fpb=FPB2)
    b.line("lead", with_inst(GKW, "r02_reedtop"))
    _organ(b, GKW_PROG, GKW, "org")
    b.line("bass", bass_pattern(GKW_PROG, 32, ("R",), 1, inst="r02_pedal"))
    b.dyn("lead", (0, 10), (8, 11), (12, 12), (17, 10)).dyn(list(ORGAN), (0, 7), (12, 8), (17, 7))
    b.dyn("bass", (0, 11), (17, 11))
    b.fcurve("sid8", (0, 0), (12, 60), (17, 0))
    b.tempo((16, 48))

    # Verse 2, 17 bars: clarinet tune, flute descant, walking pizzicato bass, the organ softer.
    b = P.block("h-gkw2", 17, fpb=FPB2)
    b.line("lead", with_inst(GKW, "r02_clar"))
    desc = counter_line(GKW_PROG, "Ab5", "F6", against=[GKW], rhythm=[[2], [2], [2], [1, 1], [2]], start="C6",
                        inst="r02_flute")
    b.line("pluckR1", place(68, (8, split_at(desc, 8)[1])))
    _organ(b, GKW_PROG, GKW, "org2")
    b.line("bass", bass_pattern(GKW_PROG, 36, ("R", "5"), 1, inst="r02_pizz"))
    b.dyn("lead", (0, 11), (12, 12), (17, 10)).dyn("pluckR1", (2, 7), (12, 9), (17, 7))
    b.dyn(list(ORGAN), (0, 5), (17, 5)).dyn("bass", (0, 10))
    b.tempo((16, 48))

    # Verse 3, 17 bars: the full chorale again, with the flute descant and the pedal.
    b = P.block("h-gkw3", 17, fpb=FPB2)
    b.line("lead", with_inst(GKW, "r02_reedtop"))
    desc = counter_line(GKW_PROG, "Ab5", "Ab6", against=[GKW], rhythm=[[1, 1], [2], [1, 1], [1, 1], [2]],
                        start="Eb6", inst="r02_flute")
    b.line("pluckR1", desc)
    _organ(b, GKW_PROG, GKW, "org3")
    b.line("bass", bass_pattern(GKW_PROG, 32, ("R",), 1, inst="r02_pedal"))
    b.dyn("lead", (0, 11), (12, 13), (17, 11)).dyn("pluckR1", (0, 8), (12, 10), (17, 8))
    b.dyn(list(ORGAN), (0, 8), (12, 9), (17, 7)).dyn("bass", (0, 12), (17, 11))
    b.fcurve("sid8", (0, 30), (12, 100), (17, 0))
    b.tempo((15, 44), (16, 52))

    # Link, 4 bars: the organ alone, to E-flat 7.
    b = P.block("h-link", 4, fpb=FPB2)
    _organ(b, LINK, "", "org4")
    b.line("bass", bass_pattern(LINK, 32, ("R",), 4, inst="r02_pedal"))
    b.dyn(list(ORGAN), (0, 7), (4, 5)).dyn("bass", (0, 10), (4, 9))
    b.tempo((3, 48))

    # O Tannenbaum 1, 17 bars of 3/4: the Ländler.
    b = P.block("h-tb1", 17, meter="3/4", fpb=FPB2_TB)
    b.line("lead", with_inst(TB, "r02_accord"))
    b.line("bass", bass_pattern(TB_PROG, 32, ("R", "-", "-", "5", "-", "-"), 1, inst="r02_pedal"))
    b.line("keysL1", afterbeats(TB_PROG, [1, 2], "Eb4", "C5", length=F(1, 2), speed=2, key="strL", inst="r02_strum"))
    b.line("keysR1", afterbeats(TB_PROG, [1, 2], "Ab4", "Eb5", length=F(1, 2), speed=3, key="strR", inst="r02_strum"))
    b.dyn("lead", (0, 11), (12, 12), (17, 11)).dyn("bass", (0, 11)).dyn(["keysL1", "keysR1"], (0, 9), (17, 10))
    b.tempo((16, 32))

    # O Tannenbaum 2, 17 bars: the horn takes the tune, the flute a descant in long notes, the organ returns.
    b = P.block("h-tb2", 17, meter="3/4", fpb=FPB2_TB)
    b.line("wind", with_inst(TB, "r02_horn"))
    desc = counter_line(TB_PROG, "C6", "Ab6", against=[TB], rhythm=[[3], [3], [3], [1, 2], [3], [3]], start="Eb6",
                        inst="r02_flute")
    b.line("pluckR1", desc)
    b.line("bass", bass_pattern(TB_PROG, 32, ("R", "-", "-", "5", "-", "-"), 1, inst="r02_pedal"))
    b.line("keysL1", afterbeats(TB_PROG, [1, 2], "Eb4", "C5", length=F(1, 2), speed=2, key="strL", inst="r02_strum"))
    b.line("keysR1", afterbeats(TB_PROG, [1, 2], "Ab4", "Eb5", length=F(1, 2), speed=3, key="strR", inst="r02_strum"))
    _organ(b, TB_PROG, TB, "org5", "Ab3", "Ab4")
    b.dyn("wind", (0, 11), (12, 13), (17, 11)).dyn("pluckR1", (0, 7), (12, 9), (17, 7)).dyn("bass", (0, 11))
    b.dyn(["keysL1", "keysR1"], (0, 9)).dyn(list(ORGAN), (0, 4), (12, 6), (17, 5))
    b.fcurve("sid8", (0, -60), (17, 0))
    b.tempo((15, 32), (16, 36))

    # O Tannenbaum 3, 17 bars: the accordion once more, the horn a third below in the long notes, the flute's
    # descant and the organ: the whole band.
    b = P.block("h-tb3", 17, meter="3/4", fpb=FPB2_TB)
    b.line("lead", with_inst(TB, "r02_accord"))
    horn = chorale(TB_PROG, 1, "Eb4", "Bb4", key="tbh", avoid=[TB], rhythm=[[3]])[0]
    b.line("wind", with_inst(horn, "r02_horn"))
    desc = counter_line(TB_PROG, "C6", "Ab6", against=[TB, horn], rhythm=[[3], [1, 2], [3], [3], [2, 1], [3]],
                        start="Ab6", inst="r02_flute")
    b.line("pluckR1", desc)
    b.line("bass", bass_pattern(TB_PROG, 32, ("R", "-", "-", "5", "-", "-"), 1, inst="r02_pedal"))
    b.line("keysL1", afterbeats(TB_PROG, [1, 2], "Eb4", "C5", length=F(1, 2), speed=2, key="strL", inst="r02_strum"))
    b.line("keysR1", afterbeats(TB_PROG, [1, 2], "Ab4", "Eb5", length=F(1, 2), speed=3, key="strR", inst="r02_strum"))
    _organ(b, TB_PROG, TB, "org7", "Ab3", "Ab4")
    b.dyn("lead", (0, 12), (12, 13), (17, 12)).dyn("wind", (0, 9), (17, 9)).dyn("pluckR1", (0, 8), (12, 10))
    b.dyn("bass", (0, 12)).dyn(["keysL1", "keysR1"], (0, 9)).dyn(list(ORGAN), (0, 5), (12, 7), (17, 6))
    b.fcurve("sid8", (0, 0), (12, 80), (17, 0))
    b.tempo((14, 32), (15, 36), (16, 40))

    # Coda, 6 bars of 3/4: the horn sighs the last phrase; D-flat, then C7, slowing.
    b = P.block("h-coda", 6, meter="3/4", fpb=FPB2_TB)
    b.line("wind", "Db5:1 C5:1 Bb4:1 Ab4:3 G4:3 E4:6 r:3", inst="r02_horn")
    _organ(b, CODA, "Db5:1 C5:1 Bb4:1 Ab4:3 G4:3 E4:6 r:3", "org6", "Ab3", "Ab4")
    b.line("bass", bass_pattern(CODA, 32, ("R", "-", "-"), 1, inst="r02_pedal"))
    b.dyn("wind", (0, 11), (6, 8)).dyn(list(ORGAN), (0, 6), (6, 4)).dyn("bass", (0, 10), (6, 8))
    b.tempo((3, 32), (4, 36), (5, 40))
