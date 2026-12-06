"""Region 5: Bells. A carillon and a bell-ringers' dance: G minor, then B-flat major.

Revision 5 (docs/briefs/recompose-traditional.md). Carol of the Bells (Leontovych's Shchedryk) in 3/4 at 107 BPM
(28 frames per beat): the four-note ostinato on a struck square through a low-pass whose cutoff sweeps open and
closed over the phrases (the same notes grow brighter and darker), over the classic descending bass G, F, E-flat,
D. The upper bell joins in sixths, then the tenor line, then the "gaily they ring" climax on a singing lead with a
soft choir. All bells are pure: a triangle struck with its own octave, nothing ring-modulated, so every bell is in
tune. Ding Dong Merrily on High follows in B-flat, 4/4 at 94 BPM (32 frames per beat), in Charles Wood's four-part
harmony on a recorder consort, the ostinato bells answering in the Gloria. The region ends on G7, the dominant of
Region 6's C minor.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, split_at  # noqa: F401
from instruments import inst, pwm, fenv, vib, strike
from trad import bass_pattern, chorale

FPB5 = 28
FPB5_D = 32

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain scores, quarter note = 1 beat.

# Shchedryk (Mykola Leontovych, 1916), G minor: the ostinato, the upper bell, the climax line, the tenor.
CELL = "Bb4:1 A4:0.5 Bb4:0.5 G4:1"
UPPER = "D5:1 C5:0.5 D5:0.5 Bb4:1"
CLIMAX = ("G5:1 G5:0.5 G5:0.5 F5:0.5 Eb5:0.5 D5:1 D5:0.5 D5:0.5 C5:0.5 Bb4:0.5 "
          "C5:1 C5:0.5 C5:0.5 D5:0.5 C5:0.5 G4:1 G4:0.5 G4:0.5 G4:1")              # 4 bars
TENOR = "D4:3 D4:3 Eb4:3 D4:3"                                                     # under the descending bass
DESC = "Gm:3 Gm/F:3 Ebmaj7:3 D7:3"                                                 # 4 bars, the classic bass
DESC_C = "Gm:3 Gm/F:3 Cm/Eb:3 D7sus4:2 D7:1"                                 # under the climax
DING = "G5:1.5 D5:1.5 G4:3"                                                        # "ding, dong" in octaves


def cells(cell, bars):
    return " ".join([cell] * bars)


# Ding Dong Merrily on High (Arbeau 1589; harmonised by Charles Wood, 1924), B-flat. Verse in four parts.
DDV = "Bb4:1 Bb4:1 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 F4:3 F4:1 G4:1 Bb4:1 Bb4:1 A4:1 Bb4:2 Bb4:2"
DDV_A = "F4:1 F4:1 G4:0.5 G4:0.5 Eb4:0.5 Eb4:0.5 C4:3 F4:1 F4:1 Eb4:1 C4:1 F4:1 F4:2 F4:2"
DDV_T = "D4:1 Bb3:1 G3:0.5 G3:0.5 C4:0.5 Bb3:0.5 A3:3 Bb3:1 Bb3:1 Bb3:1 C4:1 C4:1 D4:2 D4:2"
DDV_B = "Bb2:1 D3:1 Eb3:0.5 Eb3:0.5 C3:0.5 C3:0.5 F3:3 D3:1 Eb3:1 G3:1 F3:1 F3:1 Bb2:2 Bb2:2"
GLORIA = ("F5:1.5 Eb5:0.5 D5:0.5 Eb5:0.5 F5:0.5 D5:0.5 Eb5:1.5 D5:0.5 C5:0.5 D5:0.5 Eb5:0.5 C5:0.5 "
          "D5:1.5 C5:0.5 Bb4:0.5 C5:0.5 D5:0.5 Bb4:0.5 C5:1.5 Bb4:0.5 A4:0.5 Bb4:0.5 C5:0.5 A4:0.5 "
          "Bb4:1.5 A4:0.5 G4:0.5 A4:0.5 Bb4:0.5 G4:0.5 A4:1.5 G4:0.5 F4:1")            # 23 beats
HOSANNA = "Bb4:1 D5:1 C5:1 Bb4:1 A4:1 Bb4:3"                                         # 8 beats
REFRAIN = GLORIA + " Bb4:1 " + HOSANNA                                               # 32 beats
G_PROG = "Bb:4 Cm7:4 Gm:4 F:4 Gm:2 Eb:2 F:3 Bb:1 Bb:1 Gm:1 F/A:1 Gm:1 F:1 Bb:3"
STANZA = DDV + " " + DDV + " " + REFRAIN                                              # 64 beats

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Carillon ostinato: a struck square through SID 2's low-pass (its cutoff is swept by fcurve "sid2").
    "r05_carillon": inst("pulse", [0, 9, 2, 9], pw=0.5, table=strike("pulse", 12, 1),
                         filt=fenv("900Hz", 5, "lowpass")),
    # Bells: a triangle struck with its own octave, ringing out.
    "r05_bell": inst("triangle", [0, 10, 0, 10], table=strike("tri", 12, 1)),
    # Deep bass: a soft triangle, long release.
    "r05_sub": inst("triangle", [3, 0, 15, 9], filt=fenv("500Hz", 2, "lowpass")),
    # Tenor line: a viol (pulse breathing between 0.4 and 0.5) on SID 6's filtered third voice.
    "r05_viol": inst("pulse", [5, 6, 11, 8], pulse=pwm(0.4, 0.5, 90), filt=fenv("1200Hz", 2, "lowpass")),
    # The singing lead for the climax: a soft pulse, its vibrato after the note settles.
    "r05_lead": inst("pulse", [3, 6, 12, 8], pulse=pwm(0.42, 0.5, 70), vibrato=vib(0.08, 5.0, 25, 30)),
    # Choir pad on SID 8.
    "r05_choir": inst("pulse", [8, 6, 11, 10], pulse=pwm(0.38, 0.5, 130), filt=fenv("1000Hz", 3, "lowpass")),
    # Recorder consort for Ding Dong: soprano (triangle, quick light vibrato), alto and tenor (soft squares).
    "r05_recorder": inst("triangle", [2, 5, 12, 7], vibrato=vib(0.06, 5.5, 20, 20)),
    "r05_alto": inst("pulse", [2, 5, 11, 7], pw=0.5),
    "r05_bassoon": inst("pulse", [2, 6, 11, 7], pw=0.42, filt=fenv("700Hz", 3, "lowpass")),
})


def build():
    T = 3
    # Carol of the Bells, 4 bars: the ostinato alone over G.
    b = P.block("b-cell", 4, meter="3/4", fpb=FPB5)
    b.line("wind", cells(CELL, 4), inst="r05_carillon")
    b.dyn("wind", (0, 9), (4, 11))
    b.fcurve("sid2", (0, -150), (4, -60))

    # 8 bars: the descending bass enters; the cutoff opens.
    b = P.block("b-bass", 8, meter="3/4", fpb=FPB5)
    b.line("wind", cells(CELL, 8), inst="r05_carillon")
    b.line("bass", bass_pattern(DESC + " " + DESC, 31, ("R", "-", "-"), 1, inst="r05_sub"))
    b.dyn("wind", (0, 11)).dyn("bass", (0, 9), (8, 11))
    b.fcurve("sid2", (0, -60), (8, 60))

    # 8 bars: the upper bell (right) joins, the tenor viol enters (left of centre).
    b = P.block("b-upper", 8, meter="3/4", fpb=FPB5)
    b.line("wind", cells(CELL, 8), inst="r05_carillon")
    b.line("pluckR2", cells(UPPER, 8), inst="r05_bell")
    b.line("brass", TENOR + " " + TENOR, inst="r05_viol")
    b.line("bass", bass_pattern(DESC + " " + DESC, 31, ("R", "-", "-"), 1, inst="r05_sub"))
    b.dyn("wind", (0, 11)).dyn("pluckR2", (0, 8), (8, 10)).dyn("brass", (0, 8), (8, 10)).dyn("bass", (0, 11))
    b.fcurve("sid2", (0, 60), (8, 150))

    # 8 bars: the climax, "gaily they ring", twice, on the singing lead with the choir.
    _climax("b-climax", "lead", CLIMAX + " " + CLIMAX, "r05_lead")

    # 8 bars: the viol sings the climax an octave lower over the bells alone; then the singing lead once more.
    _climax("b-low", "brass", octave(CLIMAX + " " + CLIMAX, -1), "r05_viol", level=-1, choir=False)
    _climax("b-climax2", "lead", CLIMAX + " " + CLIMAX, "r05_lead", level=1)

    # 8 bars: the bells alone again, high, dying away; the "ding, dong" octaves.
    b = P.block("b-fade", 8, meter="3/4", fpb=FPB5)
    b.line("wind", cells(CELL, 8), inst="r05_carillon")
    b.line("pluckR2", place(24, (6, DING), (18, DING)), inst="r05_bell")
    b.line("pluckL2", place(24, (12, octave(DING, -1))), inst="r05_bell")
    b.line("bass", "G1:24", inst="r05_sub")
    b.dyn("wind", (0, 10), (8, 6)).dyn(["pluckR2", "pluckL2"], (0, 9)).dyn("bass", (0, 10), (8, 7))
    b.fcurve("sid2", (0, 80), (8, -150))
    b.tempo((6, 32), (7, 36))

    # Ding Dong Merrily on High, four stanzas in Wood's four parts; B-flat, 4/4. After the second, the carillon
    # rings the B-flat cell alone; the third stanza is quiet (the viol has the tune, recorders below it); the
    # fourth is everything and broadens.
    for k in (1, 2, 3, 4):
        if k == 3:
            b = P.block("b-inter", 8, fpb=FPB5_D)
            b.line("wind", " ".join(["D5:1 C5:0.5 D5:0.5 Bb4:1 r:1"] * 8), inst="r05_carillon")
            b.line("pluckR2", place(32, (4, "Bb5:2 F5:2"), (12, "Bb5:2 F5:2"), (20, "Bb5:2 F5:2"), (28, "Bb5:4")),
                   inst="r05_bell")
            b.line("bass", "Bb1:16 Eb2:8 F1:8", inst="r05_sub")
            b.dyn("wind", (0, 10), (8, 8)).dyn("pluckR2", (0, 9)).dyn("bass", (0, 9))
            b.fcurve("sid2", (0, -40), (4, 80), (8, -40))
            b.tempo((7, 36))
        _ding(k)

    # Coda, 4 bars: the bells, slowing, to G7.
    b = P.block("b-coda", 4, fpb=FPB5_D)
    b.line("pluckR2", "Bb5:2 F5:2 D5:2 Bb4:2 G4:4 B4:4", inst="r05_bell")
    b.line("pluckL2", "D4:4 Eb4:4 D4:4 F4:4", inst="r05_alto")
    b.line("bass", "Bb2:4 C3:4 G2:8", inst="r05_bassoon")
    b.dyn("pluckR2", (0, 9)).dyn("pluckL2", (0, 8), (4, 6)).dyn("bass", (0, 9), (4, 8))
    b.tempo((2, 36), (3, 44))


def _climax(name, role, line, ins, level=0, choir=True):
    b = P.block(name, 8, meter="3/4", fpb=FPB5)
    b.line(role, line, inst=ins)
    b.line("wind", cells(CELL, 8), inst="r05_carillon")
    b.line("pluckR2", cells(UPPER, 8), inst="r05_bell")
    b.line("bass", bass_pattern(DESC_C + " " + DESC_C, 31, ("R", "-", "-"), 1, inst="r05_sub"))
    if choir:
        ch = chorale(DESC_C + " " + DESC_C, 3, "G3", "D4", key=name, avoid=[line, cells(CELL, 8), cells(UPPER, 8)])
        for pad, ln in zip(("padL1", "padL2", "padL3"), ch):
            b.line(pad, ln, inst="r05_choir")
    b.dyn(role, (0, 12 + level), (4, 13 + level), (8, 12 + level))
    b.dyn("wind", (0, 10)).dyn("pluckR2", (0, 9)).dyn("bass", (0, 11))
    b.dyn(["padL1", "padL2", "padL3"], (0, 6 + level), (4, 8 + level), (8, 6 + level))
    b.fcurve("sid2", (0, 150), (8, 80)).fcurve("sid8", (0, 0), (4, 120), (8, 0))


def _ding(k):
    b = P.block(f"b-ding{k}", 16, fpb=FPB5_D)
    tune_role, tune_inst = ("brass", "r05_viol") if k == 3 else ("lead", "r05_recorder")
    b.line(tune_role, with_inst(STANZA, tune_inst))
    alto = DDV_A + " " + DDV_A + " " + chorale(G_PROG, 1, "D4", "Bb4", key=f"a{k}", avoid=[REFRAIN])[0]
    tenor = DDV_T + " " + DDV_T + " " + chorale(G_PROG, 1, "Bb3", "F4", key=f"t{k}", avoid=[REFRAIN, alto])[0]
    bass = DDV_B + " " + DDV_B + " " + bass_pattern(G_PROG, 34, ("R",), 1)
    b.line("pluckL2", with_inst(alto, "r05_alto"))
    b.line("pluckR1", with_inst(tenor, "r05_alto"))
    b.line("bass", with_inst(bass, "r05_bassoon"))
    if k in (2, 4):
        # bells mark the verse ends
        b.line("pluckR2", place(64, (12, "Bb5:2 F5:2"), (28, "Bb5:2 F5:2"), (60, "Bb5:2 Bb4:2")), inst="r05_bell")
    lv = {1: 0, 2: 0, 3: -2, 4: 1}[k]
    b.dyn(tune_role, (0, 11 + lv), (8, 12 + lv), (16, 11 + lv))
    b.dyn(["pluckL2", "pluckR1"], (0, 8 + min(lv, 0)), (8, 9 + min(lv, 0)), (16, 8 + min(lv, 0)))
    b.dyn("bass", (0, 10 + min(lv, 0))).dyn("wind", (0, 9)).dyn("pluckR2", (0, 9))
    b.fcurve("sid2", (0, 40))
    b.tempo(*(((13, 36), (14, 40), (15, 44)) if k == 4 else ((15, 36),)))
