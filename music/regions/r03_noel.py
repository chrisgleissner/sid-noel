"""Region 3: Noel. A pastoral ballad and a brass processional, F major.

Revision 5 (docs/briefs/recompose-traditional.md). The First Noel in 3/4 at 83 BPM (36 frames per beat): an ocarina
(a soft triangle whose vibrato waits until a note has settled) over two plucked guitars, left and right, and a
quiet string pad. In the second verse a cello sings the tune an octave lower while the ocarina floats a descant
above it. Hark! The Herald Angels Sing follows as a procession in 4/4 at 94 BPM (32 frames per beat): two horns
whose filters open on every note, timpani, a marching bass and the strings; in the second verse a glockenspiel
rings out the ends of the phrases. The last line broadens, and the region closes on F7, the dominant of
Region 4's B-flat.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, counter_line, split_at  # noqa: F401
from instruments import inst, pwm, fenv, vib, strike
from trad import bass_pattern, broken, chorale, drums

FPB3 = 36
FPB3_H = 32

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in F, quarter note = 1 beat.

# The First Noel (traditional English, Sandys 1833), 3/4.
NOEL_PH = ("F4:1.5 G4:0.5 A4:0.5 Bb4:0.5 C5:2 D5:0.5 E5:0.5 F5:1 E5:1 D5:1 C5:2 D5:0.5 E5:0.5 "
           "F5:1 E5:1 D5:1 C5:1 D5:1 E5:1 F5:1 C5:1 Bb4:1")              # 7 bars
NOEL_REF = ("F4:1.5 G4:0.5 A4:0.5 Bb4:0.5 C5:2 F5:0.5 E5:0.5 D5:2 D5:1 C5:2 D5:0.5 E5:0.5 "
            "F5:1 E5:1 D5:1 C5:1 D5:1 E5:1 F5:1 C5:1 Bb4:1")             # "Noel, Noel ... King of Israel"
PICK = "A4:0.5 G4:0.5"
NOEL = ("r:2 " + PICK + " " + NOEL_PH + " A4:2 " + PICK + " " + NOEL_PH + " A4:2 " + PICK + " " + NOEL_REF + " A4:3")
LINE = "F:3 F:2 C:1 Dm:1 Am:1 Bb:1 F/C:2 C7:1 F:1 C/E:1 Dm:1 Am:1 Bb:1 C:1 Dm:1 F/C:1 C7:1 F:3"
REF = "F:3 F:2 C7:1 Bb:2 Gm:1 F/C:2 C:1 F:1 C/E:1 Dm:1 Am:1 Bb:1 C:1 Dm:1 F/C:1 C7:1 F:3"
NOEL_PROG = "C7:3 " + LINE + " " + LINE + " " + REF                     # 25 bars

# Hark! The Herald Angels Sing (Mendelssohn, 1840), 4/4, 20 bars.
HARK_1 = "C4:1 F4:1 F4:1.5 E4:0.5 F4:1 A4:1 A4:1 G4:1 C5:1 C5:1 C5:1.5 Bb4:0.5 A4:1 G4:1 A4:2"
HARK_2 = "C4:1 F4:1 F4:1.5 E4:0.5 F4:1 A4:1 A4:1 G4:1 C5:1 G4:1 G4:1.5 E4:0.5 E4:1 D4:1 C4:2"
HARK_3 = "C5:1 C5:1 C5:1 F4:1 Bb4:1 A4:1 A4:1 G4:1"
HARK_4 = "D5:1 D5:1 D5:1 C5:1 Bb4:1 A4:1 Bb4:2 G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 A4:2"
HARK_5 = "D5:1.5 D5:0.5 D5:1 C5:1 Bb4:1 A4:1 Bb4:2 G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 F4:2"
HARK = " ".join([HARK_1, HARK_2, HARK_3, HARK_3, HARK_4, HARK_5])      # 80 beats
H1 = "F:4 F:2 Dm:1 C:1 F/A:2 C7:2 F:1 C:1 F:2"
H2 = "F:4 F:2 Dm:1 C:1 Am:1 Em:1 C:2 C:1 G7:1 C:2"
H3 = "F:3 Dm:1 Bb:1 F/A:1 Dm:1 C:1"
H3B = "F:3 Dm:1 Gm7:1 F/A:1 C7:2"
H4 = "Bb:3 F:1 Gm:1 F/A:1 Bb:2 Gm7:2 F/C:2 C7sus4:1 C7:1 F:2"
HARK_PROG = " ".join([H1, H2, H3, H3B, H4, H4])
# The glockenspiel's answers in the second verse: the end of each line, an octave up.
GLOCK = place(80, (14, "A5:0.5 G5:0.5 A5:1"), (30, "E5:0.5 D5:0.5 C5:1"), (46, "C6:1 G5:1"), (62, "C6:1 A5:1"),
              (78, "A5:1 C6:1"))

LINK = "F:3 Bb/F:3 F:3 C7:3"                     # 3/4, the guitars alone
CODA = "Bb:4 F/C:4 C7sus4:2 C7:2 F:4 Bb:4 Gm7:4 F:4 F7:4"

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Ocarina: a pure triangle, soft attack, vibrato only after the note has settled.
    "r03_ocarina": inst("triangle", [3, 5, 12, 8], vibrato=vib(0.08, 4.8, 30, 40)),
    # Guitars: plucked pulse at 0.45 width, short sustain.
    "r03_guitar": inst("pulse", [0, 8, 3, 8], pw=0.45),
    # Cello on the filtered third channel of SID 2: sawtooth through a warm low-pass, a late vibrato.
    "r03_cello": inst("sawtooth", [5, 6, 11, 8], filt=fenv("900Hz", 2, "lowpass"), vibrato=vib(0.06, 4.6, 30, 40)),
    # Strings on SID 8: slow sawtooth swell through the low-pass.
    "r03_strings": inst("sawtooth", [9, 6, 11, 10], filt=fenv("1000Hz", 2, "lowpass")),
    # Bass: round triangle through the SID 4 low-pass.
    "r03_bass": inst("triangle", [1, 8, 10, 8], filt=fenv("600Hz", 2, "lowpass")),
    # Horns on the filtered third channels of SIDs 2 and 6: the filter opens on every note.
    "r03_horn": inst("sawtooth", [4, 6, 11, 8], filt=fenv("420Hz", 4, "lowpass", (12, 22), (-2, 50))),
    # Trumpet on the centre lead: a square with a soft attack; no vibrato (it doubles nothing in its octave).
    "r03_trumpet": inst("pulse", [2, 6, 11, 8], pulse=pwm(0.44, 0.5, 80)),
    # Timpani: a noise frame, the octave, then the triangle at pitch.
    "r03_timp": inst("triangle", [1, 9, 0, 9], table=strike("tri", 12, first="noise"), hr=("test", 2)),
    # Glockenspiel: a struck triangle.
    "r03_glock": inst("triangle", [0, 9, 0, 9], table=strike("tri", 12, 1)),
})

STR = ("padL1", "padL2", "padL3")


def _strings(b, prog, against, key, lo="A3", hi="F4"):
    for role, ln in zip(STR, chorale(prog, 3, lo, hi, key=key, avoid=against)):
        b.line(role, ln, inst="r03_strings")


def _guitars(b, prog):
    b.line("pluckL2", broken(prog, [0, 1, 2, 1, 2, 1], "F3", "D4", unit=F(1, 2), key="gL", inst="r03_guitar"))
    b.line("pluckR2", broken(prog, [2, 1, 0, 1, 0, 1], "C4", "A4", unit=F(1, 2), key="gR", inst="r03_guitar"))


def build():
    # Intro, 4 bars of 3/4: the guitars alone.
    b = P.block("n-intro", 4, meter="3/4", fpb=FPB3)
    _guitars(b, LINK)
    b.line("bass", bass_pattern(LINK, 36, ("R", "-", "-"), 1, inst="r03_bass"))
    b.dyn(["pluckL2", "pluckR2"], (0, 6), (4, 8)).dyn("bass", (0, 8))
    b.tempo((3, 40))

    # The First Noel, verse 1, 25 bars: the ocarina an octave up, the guitars, the strings from the refrain.
    b = P.block("n-noel1", 25, meter="3/4", fpb=FPB3)
    tune = octave(NOEL, 1)
    b.line("lead", with_inst(tune, "r03_ocarina"))
    _guitars(b, NOEL_PROG)
    b.line("bass", bass_pattern(NOEL_PROG, 36, ("R", "-", "-"), 1, inst="r03_bass"))
    st = chorale(NOEL_PROG, 3, "A3", "F4", key="s1", avoid=[tune])
    for role, ln in zip(STR, st):
        b.line(role, place(75, (51, split_at(ln, 51)[1])), inst="r03_strings")
    b.dyn("lead", (0, 11), (9, 12), (17, 12), (21, 13), (25, 11)).dyn(["pluckL2", "pluckR2"], (0, 8), (25, 8))
    b.dyn("bass", (0, 9)).dyn(list(STR), (17, 4), (21, 7), (25, 5))
    b.tempo((24, 44))

    # Verse 2, 25 bars: the cello has the tune; the ocarina a descant; the strings throughout.
    b = P.block("n-noel2", 25, meter="3/4", fpb=FPB3)
    b.line("wind", with_inst(NOEL, "r03_cello"))
    desc = counter_line(NOEL_PROG, "A5", "F6", against=[NOEL], rhythm=[[3], [2, 1], [3], [1, 2]], start="C6",
                        inst="r03_ocarina")
    b.line("lead", place(75, (3, split_at(desc, 3)[1])))
    _guitars(b, NOEL_PROG)
    b.line("bass", bass_pattern(NOEL_PROG, 36, ("R", "-", "5"), 1, inst="r03_bass"))
    _strings(b, NOEL_PROG, [NOEL], "s2", "C3", "A3")
    b.dyn("wind", (0, 12), (17, 13), (25, 12)).dyn("lead", (0, 8), (17, 10), (25, 8))
    b.dyn(["pluckL2", "pluckR2"], (0, 7)).dyn("bass", (0, 9)).dyn(list(STR), (0, 5), (21, 8), (25, 6))
    b.fcurve("sid2", (0, 0), (21, 120), (25, 0))
    b.tempo((23, 40), (24, 48))

    # Hark! verse 1, 20 bars of 4/4: horns, timpani, marching bass, strings.
    b = P.block("n-hark1", 20, fpb=FPB3_H)
    b.line("brass", with_inst(HARK, "r03_horn"))
    alto = chorale(HARK_PROG, 1, "A3", "E4", key="alto", avoid=[HARK])[0]
    b.line("wind", with_inst(alto, "r03_horn"))
    _strings(b, HARK_PROG, [HARK, alto], "s3", "F3", "C4")
    b.line("bass", bass_pattern(HARK_PROG, 36, ("R", "5"), 1, inst="r03_bass"))
    b.line("kick", drums("x...x...x...x...x...x.x.x...x...", 80, note="F2"), inst="r03_timp")
    b.dyn("brass", (0, 12), (8, 13), (16, 14), (20, 13)).dyn("wind", (0, 9), (20, 10))
    b.dyn(list(STR), (0, 6), (16, 8), (20, 7)).dyn("bass", (0, 10)).dyn("kick", (0, 8), (16, 10), (20, 9))
    b.fcurve("sid6", (0, 0), (16, 120), (20, 40))
    b.tempo((19, 36))

    # Hark! verse 2, 20 bars: the trumpet takes the tune, the horns harmonise, the glockenspiel answers.
    b = P.block("n-hark2", 20, fpb=FPB3_H)
    b.line("lead", with_inst(HARK, "r03_trumpet"))
    alto = chorale(HARK_PROG, 1, "A3", "E4", key="alto2", avoid=[HARK])[0]
    tenor = chorale(HARK_PROG, 1, "C3", "A3", key="ten2", avoid=[HARK, alto])[0]
    b.line("brass", alto, inst="r03_horn")
    b.line("wind", tenor, inst="r03_horn")
    b.line("pluckR2", with_inst(GLOCK, "r03_glock"))
    _strings(b, HARK_PROG, [HARK, alto, tenor], "s4", "F4", "C5")
    b.line("bass", bass_pattern(HARK_PROG, 36, ("R", "5"), 1, inst="r03_bass"))
    b.line("kick", drums("x...x...x...x...x...x.x.x...x...", 80, note="F2"), inst="r03_timp")
    b.dyn("lead", (0, 11), (8, 12), (16, 13), (20, 12)).dyn(["brass", "wind"], (0, 9), (20, 10))
    b.dyn(list(STR), (0, 6), (16, 9), (20, 7)).dyn("bass", (0, 10)).dyn("kick", (0, 9), (16, 11), (20, 9))
    b.fcurve("sid8", (0, 0), (16, 150), (20, 0))
    b.tempo((18, 36), (19, 40))

    # Coda, 8 bars: the trumpet's last "glory to the newborn King", slower, then F to F7 for Region 4.
    b = P.block("n-coda", 8, fpb=FPB3_H)
    b.line("lead", place(32, (0, "G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 F4:4")), inst="r03_trumpet")
    b.line("brass", place(32, (12, "A4:4 Bb4:4 Bb4:4 A4:4 Eb5:4")), inst="r03_horn")
    _strings(b, CODA, ["G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 F4:4 r:20"], "s5", "F3", "C4")
    b.line("bass", bass_pattern(CODA, 36, ("R", "-", "-", "-"), 1, inst="r03_bass"))
    b.line("kick", place(32, (8, "C2:1"), (12, "F2:1")), inst="r03_timp")
    b.dyn("lead", (0, 12), (3, 10)).dyn("brass", (3, 9), (8, 7)).dyn(list(STR), (0, 7), (8, 5)).dyn("bass", (0, 9))
    b.tempo((2, 36), (3, 40), (6, 36), (7, 40))
