"""Region 2: Hearth. Good King Wenceslas as an earthy, welcoming folk song, then O Tannenbaum as an intimate,
harmonically rich waltz; A-flat major (release 1.0.2, docs/briefs/release-1.0.2.md).

Good King Wenceslas, 4/4 at 83 BPM (36 frames per beat), a folk band by the fire:
- a hurdy-gurdy drone (two strings on SID 8, its low-pass buzzing in a slow loop, the "trompette"), a cittern
  picking broken chords (left), a plucked bass viol, a stamping foot;
- verse 1, "Good King Wenceslas looked out": the fiddle (right) alone with the band, plain harmony;
- verse 2, the dialogue: the king's lines ("Hither, page") on a low concertina (left), the page's answer ("Sire, he
  lives") on a tin whistle two octaves higher (right), each with its own short answers; folk harmony (the flat
  seventh G-flat, F minor); under the page's lines the snow glints, two arpeggios interlocking left and right;
- verse 3, "In his master's steps he trod": the tune in canon, the follower an octave lower two bars behind (the
  page in the king's footsteps), the stamping foot and the drone; the last line broadens.
O Tannenbaum, 3/4 at 94 BPM (32 frames per beat), a waltz for few players:
- verse 1: a hammered dulcimer has the tune, its long notes in tremolo (the gate re-struck every four frames by
  the wavetable); waltz bass and two soft after-beats whose low-pass breathes;
- verse 2: the tune goes to the tenor, a cello sung legato with glides into its leaps; the dulcimer answers above
  with a hand-written counter-melody built on the tune's dotted rhythm; reharmonised (Abmaj7, Fm9, Eb7 by way of
  Bbm7, Gbmaj7, Eb7sus4);
- verse 3: a violin sings the tune on top, the cello moves below it (a hand-written line with a chromatic descent
  D-Db), the dulcimer trembles the chords; the waltz slows;
then the cello sighs the last phrase and the region turns to C7, the dominant of Region 3's F.

Sample (music/digi.py): one real guitar strum, retuned to A-flat, opens the region with the drone (volume 30).
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, delayed, cut  # noqa: F401
from instruments import inst, pwm, fenv, vib, grace
from trad import bass_pattern, afterbeats, broken, drums
from idiom import chord_arp, tag, slur, walking

USE_SAMPLES = True
FPB2 = 36           # Good King Wenceslas, 83 BPM
FPB2_TB = 32        # O Tannenbaum, 94 BPM in 3/4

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
# Verse 2, folk colours: the flat seventh (G-flat), F minor, a plagal Db at the end of the last line.
GKW_PROG2 = ("Ab:2 Db:2 Ab:2 Fm:2 Db:1 Ab/C:1 Bbm7:1 Eb7:1 Ab:2 Gb:2 "
             "Ab:2 Fm:2 Db:2 Eb:2 Fm:1 Ab/Eb:1 Db:1 Eb7:1 Ab:4 "
             "Ab:1 Gb:1 Ab:1 Eb/G:1 Fm:1 Eb:1 Ab:2 Db:1 Ab/C:1 Bbm7:1 Eb7:1 Fm:2 Ab:2 "
             "Cm:1 Ab/C:1 Db:1 Eb:1 Fm:1 Ab:1 Eb:2 Ab/C:1 Gb:1 Ab:1 Eb7:1 Fm:2 Db:2 Ab:4")
# Verse 3, the canon: slow chords that fit the tune and its follower two bars behind (over the drone).
GKW_PROG3 = ("Ab:8 Db/Ab:4 Ab:4 Ab:8 Db/Ab:4 Ab:4 "
             "Ab:4 Eb/G:4 Fm:4 Ab:4 Db:4 Ab/Eb:4 Bbm7:2 Eb7:2 Ab:2 Db:2 Ab:4")
# The whistle's answers in verse 2 (the page): short turns in the tune's held notes.
WHISTLE = place(68, (6, "Ab5:0.5 Bb5:0.5"), (14, "C6:0.5 Eb6:0.5 C6:1"), (22, "Eb6:0.5 Db6:0.5"),
                (30, "C6:0.5 Bb5:0.5 Ab5:1"))
# The concertina's answers under the page's lines (the king listens).
CONC = place(68, (38, "Eb4:1 F4:1"), (46, "Ab4:1 G4:0.5 F4:0.5"), (54, "C4:1 Db4:1"), (62, "Bb3:1 C4:1"))

# O Tannenbaum (German traditional, Anschuetz 1824), 3/4: a lead-in bar ending with the pickup, then A A B A.
TB_A = "Ab4:0.75 Ab4:0.25 Ab4:1.5 Bb4:0.5 C5:0.75 C5:0.25 C5:1.5 C5:0.5 Bb4:0.5 C5:0.5 Db5:1 G4:1 Bb4:1 Ab4:1"
TB_B = ("Eb5:0.5 C5:0.5 F5:1.5 Eb5:0.5 Eb5:0.5 Db5:0.5 Db5:1.5 Db5:0.5 Db5:0.5 Bb4:0.5 Eb5:1.5 Db5:0.5 Db5:0.5 "
        "C5:0.5 C5:1")
TB_A_END = TB_A[:-len("Ab4:1")] + "Ab4:2"
TB = "r:2.5 Eb4:0.5 " + TB_A + " r:0.5 Eb4:0.5 " + TB_A + " r:0.5 Eb5:0.5 " + TB_B + " r:0.5 Eb4:0.5 " + TB_A_END
TA = "Ab:3 Ab:3 Eb7:3 Eb7:1 Ab:2"
TB_PROG = "Eb7:3 " + TA + " " + TA + " " + "Ab:1 Db:2 Bbm7:1 Eb7:2 Eb7:3 Ab:3 " + "Ab:3 Fm:3 Bbm7:1 Eb7:2 Eb7:1 Ab:2"
# Verses 2 and 3: the same tune, richer chords (major sevenths and ninths, a ii-V inside the third bar of A, a half
# cadence through Bb7 into B, the subdominant's major seventh under "wie treu").
TB_PROG2 = ("Eb9sus4:3 "
            "Abmaj7:3 Fm9:3 Bbm7:1.5 Eb7:1.5 Eb7sus4:1 Ab6:2 "
            "Ab:3 Ab7/C:3 Db:1.5 Eb7:1.5 Fm7:1 Bb7:1 Eb7:1 "
            "Ab/C:1 Db6:2 Bbm7:1 Eb9:2 Gbmaj7:1.5 Eb7/G:1.5 Eb7sus4:1 Abmaj7:2 "
            "Ab/C:3 Fm9:3 Bbm7:1.5 Eb7b9:1.5 Eb7sus4:1 Ab:2")
# Verse 2: the dulcimer's counter-melody above the cello, on the tune's dotted rhythm (bars 5-6), with rests.
TB_CTR = ("r:3 C5:1.5 Eb5:0.5 Db5:0.5 C5:0.5 Ab4:1.5 G4:0.5 Ab4:1 F4:1.5 G4:1.5 Ab4:1 Ab4:1 G4:1 "
          "Eb5:0.75 Eb5:0.25 Eb5:1.5 F5:0.5 Gb5:0.75 Gb5:0.25 Gb5:1.5 Gb5:0.5 F5:1.5 Db5:1.5 C5:1 D5:1 Eb5:0.5 r:0.5 "
          "r:1 Ab5:2 r:1 G5:2 F5:1.5 G5:1.5 Ab5:1 G5:1 Eb5:1 "
          "Eb5:3 Eb5:1.5 C5:1.5 Db5:3 Db5:1 C5:2")
# Verse 3: the cello below the violin (the chromatic D-Db in bar 4), with a breath before B.
TB_CELLO = ("r:3 Eb3:1.5 G3:1.5 Ab3:3 Db4:1.5 Bb3:1.5 C4:1 D4:1 Db4:1 "
            "( C4:3 Gb3:3 ) F3:1.5 G3:1.5 Ab3:1 Ab3:1 G3:0.5 r:0.5 "
            "r:1 F3:2 Db4:1 G3:2 Bb3:1.5 Bb3:1.5 Ab3:1 G3:1 Eb3:1 "
            "( Eb3:1.5 Ab3:1.5 C4:1.5 Ab3:1.5 ) F3:1.5 Db4:1.5 Db4:1 C4:2")

CODA = "Db:3 Bbm7:3 Gm7b5:3 C7:9"                          # 3/4, into F

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # --- Good King Wenceslas: the folk band ---
    # Fiddle (right, SID 6 filter on channel 3): a sawtooth whose low-pass bites open on the bow stroke and settles;
    # vibrato only once the note has sounded.
    "r02_fiddle": inst("sawtooth", [3, 6, 11, 7], filt=fenv("1300Hz", 5, "lowpass", (24, 6), (-6, 24)),
                       vibrato=vib(0.08, 5.6, 22, 24)),
    # Hurdy-gurdy (SID 8 filter, two drone strings): a sawtooth through a resonant low-pass that buzzes in a slow
    # loop (the trompette's rhythm), never closing.
    "r02_gurdy": inst("sawtooth", [6, 0, 15, 9], filt=fenv("520Hz", 9, "lowpass", (8, 6), (-8, 6), loop=1)),
    # Cittern (left, SID 1 filter): a picked pulse, the low-pass closing after each pick.
    "r02_cittern": inst("pulse", [0, 7, 2, 6], pw=0.4, filt=fenv("1700Hz", 6, "lowpass", (-10, 20)), hr=("test", 2)),
    # Bass viol, plucked (SID 4 filter).
    "r02_bviol": inst("pulse", [0, 8, 5, 7], pw=0.5, filt=fenv("420Hz", 6, "lowpass", (-3, 20)), hr=("test", 2)),
    # Stamping foot (SID 4 voice 2): a breath of noise, then a low triangle that falls.
    "r02_stamp": inst("triangle", [1, 7, 0, 6], table=[{"wave": "noise", "note": "C5", "frames": 1},
                                                      {"wave": "tri", "note": "Ab2", "slide_to": "Eb1", "frames": 4},
                                                      {"wave": "tri", "note": "Eb1"}]),
    # Concertina, the king (left, SID 2 filter on channel 3): a square whose width breathes with the bellows.
    "r02_conc": inst("pulse", [4, 5, 12, 8], pulse=pwm(0.40, 0.50, 30, start=0.46), filt=fenv("1800Hz", 4, "lowpass")),
    # Tin whistle, the page (right, SID 6 channel 1, unfiltered): a triangle that cuts into the note from a tone
    # below, with a small late vibrato.
    "r02_whistle": inst("triangle", [2, 5, 12, 7], table=grace("tri", -2, 2), vibrato=vib(0.06, 5.8, 20, 20)),
    # Snow glint (verse 2, SID 5 filter, right) and the cittern's echo (SID 1, left): a chord arpeggio, interlocking.
    "r02_glint": inst("pulse", [2, 6, 6, 8], pw=0.5, filt=fenv("1600Hz", 7, "lowpass", (4, 60))),
    # --- O Tannenbaum: the waltz ---
    # Hammered dulcimer (right, SID 7 filter): a struck square, short sustain; long notes are written as a tremolo
    # of sixteenths on a lighter twin (a new gate every eight frames).
    "r02_dulc": inst("pulse", [0, 8, 4, 7], pw=0.5, filt=fenv("3000Hz", 3, "lowpass", (-10, 30)), hr=("test", 2)),
    "r02_dulc_tr": inst("pulse", [0, 6, 5, 4], pw=0.5, filt=fenv("2600Hz", 3, "lowpass"), hr=("test", 2)),
    # Cello (left, SID 2 filter on channel 3): a sawtooth whose low-pass opens a little and closes over the note,
    # legato in slurs, glides into leaps, late vibrato.
    "r02_cello": inst("sawtooth", [4, 6, 11, 8], filt=fenv("700Hz", 5, "lowpass", (6, 25), (-2, 40)),
                      vibrato=vib(0.08, 4.8, 30, 30)),
    # Violin (right, SID 6 filter on channel 3): a pulse whose width breathes, a bright fixed low-pass, late vibrato.
    "r02_violin": inst("pulse", [3, 6, 11, 8], pulse=pwm(0.40, 0.50, 60, start=0.45), filt=fenv("3200Hz", 2, "lowpass"),
                       vibrato=vib(0.08, 5.4, 24, 24)),
    # Waltz after-beats (SID 5 filter, right; SID 1, left): a soft two-frame chord whose low-pass breathes in a loop.
    "r02_waltz": inst("pulse", [0, 6, 2, 5], pw=0.5, filt=fenv("1300Hz", 7, "lowpass", (-6, 10), (6, 10), loop=1)),
    # Waltz bass (SID 4 filter): a plucked triangle.
    "r02_wbass": inst("triangle", [0, 8, 5, 7], filt=fenv("600Hz", 3, "lowpass"), hr=("test", 2)),
})


def _band(b, prog, total, stamp=True, cittern=True, key="cit", drone=True, approach=False):
    """The folk band: the drone (two strings), the cittern, the plucked bass on 1 and 3, the stamping foot."""
    if drone:
        b.line("padL1", f"Ab2:{total}", inst="r02_gurdy")
        b.line("padL2", f"Eb3:{total}", inst="r02_gurdy")
    if cittern:
        b.line("keysL1", broken(prog, [0, 2, 1, 2], "Ab3", "F4", unit=F(1, 2), key=key, inst="r02_cittern"))
    b.line("bass", walking(prog, 32, inst="r02_bviol", pattern=("R", "-", "5", "-") if not approach else ("R", "-", "5", "3"),
                           unit=1, approach=approach))
    if stamp:
        b.line("kick", drums("x...x...", total, note="C3", unit=F(1, 2), inst="r02_stamp"))


def build():
    # Intro, 2 bars: the drone, the cittern and the foot; a real guitar strum.
    b = P.block("h-intro", 2, fpb=FPB2)
    _band(b, "Ab:4 Eb7sus4:2 Eb7:2", 8)
    b.dyn(["padL1", "padL2"], (0, 4), (2, 6)).dyn("keysL1", (0, 7)).dyn("bass", (1, 9)).dyn("kick", (0, 6))
    b.fcurve("sid8", (0, -60), (2, 0))
    # SAMPLE HOOK: one real guitar strum (retuned to A-flat) with the drone, before anybody plays.
    if USE_SAMPLES:
        _sample(b, 0, "guitar_g3", 30, note=56)

    # Verse 1, 17 bars: the fiddle and the band, plain harmony.
    b = P.block("h-gkw1", 17, fpb=FPB2)
    b.line("brass", GKW, inst="r02_fiddle")
    _band(b, GKW_PROG, 68, stamp=False)
    b.dyn("brass", (0, 11), (8, 12), (17, 11)).dyn(["padL1", "padL2"], (0, 5), (17, 5)).dyn("keysL1", (0, 7))
    b.dyn("bass", (0, 10))
    b.tempo((16, 40))

    # Verse 2, 17 bars: the king (concertina, low, left) and the page (whistle, high, right).
    b = P.block("h-gkw2", 17, fpb=FPB2)
    king, page = GKW_L1 + " " + GKW_L1, GKW_L3 + " " + GKW_L4
    b.line("wind", _merge(68, place(68, (0, octave(king, -1))), CONC), inst="r02_conc")
    b.line("pluckR1", _merge(68, WHISTLE, place(68, (32, octave(page, 1)))), inst="r02_whistle")
    _band(b, GKW_PROG2, 68, cittern=False, drone=False)     # the band thins: no drone, no cittern
    b.line("keysR1", place(68, (32, chord_arp(_from(GKW_PROG2, 32), "Ab4", "F5", n=3, speed=3, key="glR",
                                              inst="r02_glint"))))
    b.dyn("wind", (0, 11), (8, 11), (9, 8), (17, 8)).dyn("pluckR1", (0, 7), (8, 7), (9, 11), (17, 12))
    b.dyn("bass", (0, 10)).dyn("kick", (0, 5))
    b.dyn("keysR1", (8, 4), (17, 6))
    b.fcurve("sid5", (8, -60), (17, 60))
    b.tempo((16, 40))

    # Verse 3, 17 bars + 2: "in his master's steps": the tune and its follower, an octave lower, two bars behind.
    b = P.block("h-gkw3", 19, fpb=FPB2)
    lead = GKW + " r:8"
    follow = place(76, (8, octave(GKW, -1)))
    b.line("brass", lead, inst="r02_fiddle")
    b.line("wind", follow, inst="r02_conc")
    prog3 = GKW_PROG3 + " Db/Ab:4 Ab:4"
    _band(b, prog3, 76, approach=True)                   # the bass walks in with approach notes
    b.line("pluckR1", place(76, (68, "Eb6:1 Db6:1 C6:2 Ab5:4")), inst="r02_whistle")
    b.dyn("brass", (0, 12), (8, 12), (16, 13), (17, 11)).dyn("wind", (2, 10), (16, 11), (19, 10))
    b.dyn(["padL1", "padL2"], (0, 5), (12, 7), (19, 5)).dyn("keysL1", (0, 7)).dyn("bass", (0, 11), (19, 10))
    b.dyn("kick", (0, 7), (16, 8)).dyn("pluckR1", (17, 7))
    b.fcurve("sid8", (0, 0), (12, 80), (19, 0))
    b.tempo((16, 40), (17, 44), (18, 48))

    # O Tannenbaum 1, 17 bars of 3/4: the dulcimer (tremolo on its long notes), waltz bass and after-beats.
    b = P.block("h-tb1", 17, meter="3/4", fpb=FPB2_TB)
    b.line("pluckR2", _dulcimer(TB))
    b.line("bass", bass_pattern(TB_PROG, 32, ("R", "-", "-", "5", "-", "-"), 1, inst="r02_wbass"))
    b.line("keysR1", afterbeats(TB_PROG, [1, 2], "Ab3", "Eb4", length=F(1, 2), speed=2, key="wR", inst="r02_waltz"))
    b.dyn("pluckR2", (0, 10), (8, 11), (17, 10)).dyn("bass", (0, 9)).dyn("keysR1", (0, 6))
    b.tempo((16, 36))

    # O Tannenbaum 2, 17 bars: the cello sings the tune in the tenor; the dulcimer's counter-melody above.
    b = P.block("h-tb2", 17, meter="3/4", fpb=FPB2_TB)
    b.line("wind", slur(_glide(octave(TB, -1)), "r02_cello"))
    b.line("pluckR2", _dulcimer(TB_CTR))
    b.line("bass", bass_pattern(TB_PROG2, 32, ("R", "-", "-", "5", "-", "-"), 1, inst="r02_wbass"))
    b.line("keysR1", afterbeats(TB_PROG2, [1, 2], "Ab3", "Eb4", length=F(1, 2), speed=2, key="wR2", inst="r02_waltz",
                                avoid=_av(TB_PROG2, [TB_CTR])))
    b.line("keysL1", afterbeats(TB_PROG2, [2], "C4", "Ab4", length=F(1, 2), speed=3, key="wL2", inst="r02_waltz",
                                avoid=_av(TB_PROG2, [TB_CTR])))
    b.dyn("wind", (0, 10), (12, 11), (17, 10)).dyn("pluckR2", (0, 6), (12, 7), (17, 6)).dyn("bass", (0, 9))
    b.dyn("keysR1", (0, 5)).dyn("keysL1", (0, 4))
    b.tempo((16, 36))

    # O Tannenbaum 3, 17 bars: the violin on top, the cello below, the dulcimer trembling the chords.
    b = P.block("h-tb3", 17, meter="3/4", fpb=FPB2_TB)
    b.line("brass", TB, inst="r02_violin")
    b.line("wind", slur(TB_CELLO, "r02_cello"))
    b.line("pluckR2", _trem(chord_arp(TB_PROG2, "Ab4", "Eb5", n=3, speed=4, key="trem", inst="r02_dulc_tr",
                                      avoid=_av(TB_PROG2, [TB]))))
    b.line("bass", bass_pattern(TB_PROG2, 32, ("R", "-", "-", "5", "-", "-"), 1, inst="r02_wbass"))
    b.line("keysR1", afterbeats(TB_PROG2, [1, 2], "Ab3", "Eb4", length=F(1, 2), speed=2, key="wR3", inst="r02_waltz",
                                avoid=_av(TB_PROG2, [TB])))
    b.dyn("brass", (0, 10), (9, 11), (12, 11), (17, 10)).dyn("wind", (0, 8), (12, 9), (17, 8))
    b.dyn("pluckR2", (0, 5), (12, 6), (17, 5)).dyn("bass", (0, 10)).dyn("keysR1", (0, 5))
    b.tempo((14, 36), (15, 40), (16, 44))

    # Coda, 6 bars of 3/4: the cello sighs the last phrase; D-flat, then C7, slowing.
    b = P.block("h-coda", 6, meter="3/4", fpb=FPB2_TB)
    b.line("wind", slur("( Db4:1 C4:1 Bb3:1 ) Ab3:3 G3:3 ( E3:9 )", "r02_cello"))
    b.line("pluckR2", place(18, (9, "C5:3 Bb4:3 G4:3")), inst="r02_dulc")
    b.line("bass", bass_pattern(CODA, 32, ("R", "-", "-"), 1, inst="r02_wbass"))
    b.line("keysR1", afterbeats(CODA, [1, 2], "G3", "E4", length=F(1, 2), speed=3, key="wRc", inst="r02_waltz"))
    b.dyn("wind", (0, 10), (6, 8)).dyn("pluckR2", (3, 7), (6, 5)).dyn("bass", (0, 9), (6, 8)).dyn("keysR1", (0, 5), (6, 3))
    b.tempo((3, 36), (4, 40), (5, 44))


# ---------------------------------------------------------------------------------------------------------------------
# Local helpers

def _dulcimer(line):
    """The dulcimer: notes shorter than a dotted quarter struck once; longer notes struck, then in tremolo."""
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        if n == "r" or F(d) < F(3, 2):
            out.append(tok if n == "r" else f"{n}@r02_dulc:{d}")
        else:
            out.append(f"{n}@r02_dulc:0.5 " + _trem(f"{n}@r02_dulc_tr:{F(d) - F(1, 2)}"))
    return " ".join(out)


def _trem(line, unit=F(1, 4)):
    """A written tremolo: every note (or arpeggio) re-struck each `unit` beats."""
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        d = F(d)
        if n == "r":
            out.append(tok)
            continue
        k = int(d / unit)
        out += [f"{n}:{unit}"] * k
        if d - k * unit:
            out.append(f"{n}:{d - k * unit}")
    return " ".join(out)


def _glide(line, min_leap=5):
    """A glide ("/") into every leap of at least `min_leap` semitones (the cello's portamento)."""
    out, prev = [], None
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        if n not in ("r", "~"):
            m = midi(n)
            if prev is not None and abs(m - prev) >= min_leap:
                n = "/" + n
            prev = m
        out.append(f"{n}:{d}")
    return " ".join(out)


def _from(prog, a):
    """The chords of a progression from beat a on (a must fall on a chord boundary)."""
    out, pos = [], F(0)
    for t in prog.split():
        d = F(t.rsplit(":", 1)[1])
        if pos >= a:
            out.append(t)
        pos += d
    return " ".join(out)


def _av(prog, lines):
    return sounding_per_chord(prog, [parse_line(a) for a in lines])


def _merge(total, *lines):
    notes = []
    for ln in lines:
        notes += to_abs(parse_line(ln))[0]
    return " ".join(f"{t}:{d}" for t, d in from_abs(notes, F(total)))


def _sample(b, beat, name_, vol, note=None):
    """One sampler hit (optional enhancement; never a part)."""
    try:
        from digi import digi
    except ImportError:
        return
    digi(b, beat, name_, vol=vol, pan=8, note=note)
