"""Region 6: Wassail. A minor-key march over a very deep bass, and a jig: C minor, then E-flat major.

Revision 5 (docs/briefs/recompose-traditional.md). The user liked this region's contrast of a very low bass and a
melody above it, and asked for more drive and some changes of tempo. God Rest Ye Merry, Gentlemen is a march at
94 BPM (32 frames per beat), later pushed to 107 (28 frames per beat): a plucked bass in octaves 1 and 2 whose
resonant filter opens on every note, a frame drum and a snare on the beat, a drone fifth, and the tune on a reed
(a hard-synced sawtooth an octave above a silent master: one fixed, warm formant, nothing that sweeps). The
second verse adds a viol counter-line; in the third the tune goes down into the bass and the reed answers above.
I Saw Three Ships follows as a quick jig in 6/8 on a fiddle, three times; the march returns with the tune in the
bass, then once more with everything, pressing on to 125 BPM; the region slows into G7, the dominant of Region 7's C.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, counter_line, split_at  # noqa: F401
from instruments import inst, pwm, fenv, vib
from trad import bass_pattern, afterbeats, drums

FPB6 = 32
FPB6_PUSH = 28
FPB6_JIG = 20

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies, quarter note = 1 beat.

# God Rest Ye Merry, Gentlemen (traditional English), C minor. A pickup bar and 19 bars = 80 beats.
GRY = ("r:3 C5:1 "
       "C5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:1 Bb4:1 C5:1 D5:1 Eb5:1 F5:1 G5:3 C5:1 "
       "C5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:1 Bb4:1 C5:1 D5:1 Eb5:1 F5:1 G5:3 G5:1 "
       "Ab5:1 F5:1 G5:1 Ab5:1 Bb5:1 C6:1 G5:1 F5:1 Eb5:1 C5:1 D5:1 Eb5:1 F5:2 Eb5:1 F5:1 "
       "G5:2 Ab5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:2 Eb5:0.5 D5:0.5 C5:1 F5:2 Eb5:1 F5:1 "
       "G5:1 Ab5:1 Bb5:1 C6:1 G5:1 F5:1 Eb5:1 D5:1 C5:3 r:1")
GRY_PROG = ("Cm:4 Cm:4 Ab:2 Bb:2 Ab:2 Fm:2 G7:3 Cm:1 Cm:4 Ab:2 Bb:2 Ab:2 Fm:2 Eb:4 "
            "Fm:2 Eb:2 Bb:1 Ab:1 Eb:1 Bb:1 Cm:2 Bb:1 Eb:1 Bb7:2 Eb:1 Bb:1 Eb:2 Ab:1 Eb:1 "
            "Eb:1 Bb:1 Cm:1 G:1 Cm:2 Ab:1 Fm:1 Bb7:2 Eb:1 Bb:1 Eb:1 Ab:1 Eb:1 Ab:1 Cm:1 Fm:1 Cm:1 G7:1 Cm:4")
TUNE = octave(GRY, -1)                     # the reed sings it in octaves 4-5, close above the bass

# I Saw Three Ships (traditional English), E-flat, 6/8 (one bar = 3 beats).
TS_A = ("Eb5:1 Eb5:0.5 F5:1 G5:0.5 Bb5:1 G5:0.5 F5:1 Ab5:0.5 "
        "G5:1 Eb5:0.5 Eb5:1 G5:0.5 F5:1 D5:0.5 Bb4:1 Bb4:0.5")
TS_B = ("Eb5:1 Eb5:0.5 F5:1 G5:0.5 Bb5:1 G5:0.5 F5:1 Ab5:0.5 "
        "G5:1 Eb5:0.5 Eb5:0.5 F5:0.5 G5:0.5 F5:1.5 Eb5:1 r:0.5")
TS = TS_A + " " + TS_B
TS_PROG = "Eb:3 Eb:1.5 Bb7:1.5 Eb:3 Bb:3 Eb:3 Eb:1.5 Bb7:1.5 Eb:3 Bb7:1.5 Eb:1.5"

INTRO = "Cm:4 Cm:4 Ab:4 G7:4"
LINK = "Cm:4 Ab:4 Bb7:4 Bb7:4"            # into the jig's E-flat
CODA = "Cm:4 Ab:4 Fm:4 G7:4"

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # The reed: a silent master oscillator carries the pitch (and the vibrato) on SID 6 voice 2; the audible sawtooth
    # on voice 3 is hard-synced to it one octave up, through SID 6's low-pass. One fixed formant.
    "r06_master": inst("triangle", [0, 0, 0, 0], table=[{"wave": "none"}], vibrato=vib(0.07, 5.0, 30, 30)),
    "r06_reed": inst("sawtooth", [3, 6, 11, 8], table=[{"wave": "saw", "sync": True, "note": "+12"}],
                     filt=fenv("2200Hz", 2, "lowpass")),
    # The deep bass: a plucked sawtooth whose resonant low-pass opens for a moment on every note.
    "r06_bass": inst("sawtooth", [0, 8, 7, 7], filt=fenv("240Hz", 11, "lowpass", (24, 3), (-8, 9))),
    # The same bass, held, for the verse where it carries the tune.
    "r06_basstune": inst("sawtooth", [2, 7, 11, 8], filt=fenv("320Hz", 10, "lowpass", (16, 4), (-4, 12))),
    # Frame drum: a triangle that falls two octaves in four frames.
    "r06_drum": inst("triangle", [0, 7, 0, 6], table=[{"wave": "tri", "note": f"+{o}", "frames": 1} for o in (24, 17, 10, 5)]
                     + [{"wave": "tri", "note": "+0"}]),
    "r06_snare": inst("noise", [1, 5, 0, 5], table=[{"wave": "noise", "note": "C6"}]),
    "r06_tamb": inst("noise", [1, 3, 0, 3], table=[{"wave": "noise", "note": "E7"}]),
    # Drone fifth on the quiet SIDs 1 and 5.
    "r06_drone": inst("pulse", [10, 0, 15, 10], pw=0.5, filt=fenv("700Hz", 3, "lowpass")),
    # Viol counter-line on SID 2's filtered third voice.
    "r06_viol": inst("sawtooth", [6, 6, 11, 8], filt=fenv("800Hz", 2, "lowpass"), vibrato=vib(0.06, 4.8, 30, 40)),
    # Fiddle for the jig: a sawtooth through SID 6's low-pass, its vibrato on held notes only.
    "r06_fiddle": inst("sawtooth", [2, 6, 11, 7], filt=fenv("2400Hz", 2, "lowpass"), vibrato=vib(0.07, 5.5, 20, 20)),
    # After-beat chords in the jig: short soft squares.
    "r06_chord": inst("pulse", [0, 6, 1, 6], pw=0.5),
})


def _reed(b, line):
    b.line("bellR", with_inst(line, "r06_master"))
    b.line("brass", with_inst(line, "r06_reed"))


def _march(b, prog, total, push=False):
    b.line("bass", bass_pattern(prog, 24, ("R", "R", "8", "R", "5", "R", "8", "R"), F(1, 2), inst="r06_bass"))
    b.line("kick", drums("x.......x.......", total, note="C3"), inst="r06_drum")
    b.line("percL", drums("....x.......x.x." if push else "....x.......x...", total, note="C6"), inst="r06_snare")


def build():
    # Intro, 4 bars: the plucked bass and the drums; the drone fifth.
    b = P.block("w-intro", 4, fpb=FPB6)
    _march(b, INTRO, 16)
    b.line("keysL1", "C2:16", inst="r06_drone")
    b.line("keysR1", "G2:16", inst="r06_drone")
    b.dyn("bass", (0, 10), (4, 12)).dyn("kick", (0, 8), (4, 10)).dyn("percL", (2, 5), (4, 7))
    b.dyn(["keysL1", "keysR1"], (0, 6), (4, 9))
    b.fcurve("sid4", (0, -40), (4, 0))

    # Verse 1, 20 bars: the reed sings over the march.
    b = P.block("w-v1", 20, fpb=FPB6)
    _reed(b, TUNE)
    _march(b, GRY_PROG, 80)
    b.line("keysL1", "C2:32 Ab1:16 Eb2:16 Ab1:8 C2:8", inst="r06_drone")
    b.line("keysR1", "G2:32 Eb2:16 Bb2:16 Eb2:8 G2:8", inst="r06_drone")
    b.dyn("brass", (0, 11), (12, 12), (20, 11)).dyn("bass", (0, 12)).dyn("kick", (0, 9)).dyn("percL", (0, 6))
    b.dyn(["keysL1", "keysR1"], (0, 8), (20, 7))
    b.fcurve("sid6", (0, 0), (12, 120), (20, 0)).fcurve("sid4", (0, 0), (12, 60), (20, 0))
    b.tempo((19, 36))

    # Verse 2, 20 bars, pushed to 107 BPM: the viol adds a counter-line, the tambourine joins.
    b = P.block("w-v2", 20, fpb=FPB6_PUSH)
    _reed(b, TUNE)
    _march(b, GRY_PROG, 80, push=True)
    viol = counter_line(GRY_PROG, "G3", "Eb4", against=[TUNE], rhythm=[[2, 2], [4], [2, 1, 1], [2, 2]], start="C4",
                        inst="r06_viol")
    b.line("wind", viol)
    b.line("percR", drums("..x...x...x...x.", 80, note="E7"), inst="r06_tamb")
    b.line("keysL1", "C2:32 Ab1:16 Eb2:16 Ab1:8 C2:8", inst="r06_drone")
    b.line("keysR1", "G2:32 Eb2:16 Bb2:16 Eb2:8 G2:8", inst="r06_drone")
    b.dyn("brass", (0, 12), (12, 13), (20, 12)).dyn("wind", (0, 8), (12, 10), (20, 9)).dyn("bass", (0, 12))
    b.dyn("kick", (0, 10)).dyn("percL", (0, 7)).dyn("percR", (0, 4), (20, 5)).dyn(["keysL1", "keysR1"], (0, 7))
    b.fcurve("sid6", (0, 40), (12, 160), (20, 40)).fcurve("sid4", (0, 20), (12, 100), (20, 0))
    b.tempo((18, 32), (19, 36))

    # Link, 4 bars: drums alone, then the chords turn to E-flat.
    b = P.block("w-link", 4, fpb=FPB6_PUSH)
    _march(b, LINK, 16)
    b.dyn("bass", (0, 11)).dyn("kick", (0, 9)).dyn("percL", (0, 7))
    b.tempo((3, 32))

    # I Saw Three Ships, 16 bars of 6/8, three times through: the fiddle, bass on the dotted beats, after-beat chords.
    for k in (1, 2, 3):
        b = P.block(f"w-ships{k}", 16, meter="6/8", fpb=FPB6_JIG)
        tune = TS + " " + TS
        prog = TS_PROG + " " + TS_PROG
        b.line("brass", with_inst(tune, "r06_fiddle"))
        b.line("bass", bass_pattern(prog, 27, ("R", "-", "-", "5", "-", "-"), F(1, 2), inst="r06_bass"))
        b.line("pluckL1", afterbeats(prog, (F(1, 2), 1, 2, F(5, 2)), "Bb3", "G4", length=F(1, 2), speed=2, key="jL",
                                     inst="r06_chord", bar=3))
        b.line("kick", drums("x.....x.....", 48, note="C3", unit=F(1, 4)), inst="r06_drum")
        b.line("percR", drums("..x.x...x.x.", 48, note="E7", unit=F(1, 4)), inst="r06_tamb")
        if k >= 2:
            desc = counter_line(prog, "G5", "Eb6", against=[tune], rhythm=[[F(3, 2), F(3, 2)], [3]], start="Bb5",
                                inst="r06_viol")
            b.line("wind", octave(desc, -1))
        b.dyn("brass", (0, 12)).dyn("bass", (0, 11)).dyn("pluckL1", (0, 7)).dyn("kick", (0, 9)).dyn("percR", (0, 5))
        b.dyn("wind", (0, 8))
        b.fcurve("sid6", (0, 0))
        if k == 3:
            b.dyn("kick", (0, 10)).dyn("percR", (0, 6))
            b.tempo((14, 24), (15, 28))

    # Verse 3, 20 bars, back to C minor at 107 BPM: the tune in the deep bass, the reed answers an octave above
    # the bass with a slow counter-line; the drums. No drone: it would rub against the moving bass.
    b = P.block("w-v3", 20, fpb=FPB6_PUSH)
    bass_tune = octave(GRY, -3)
    b.line("bass", with_inst(bass_tune, "r06_basstune"))
    top = counter_line(GRY_PROG, "C4", "C5", against=[bass_tune], rhythm=[[4], [2, 2], [4], [2, 2]], start="G4")
    _reed(b, place(80, (4, split_at(top, 4)[1])))
    b.line("kick", drums("x.......x.......", 80, note="C3"), inst="r06_drum")
    b.line("percL", drums("....x.......x...", 80, note="C6"), inst="r06_snare")
    b.dyn("bass", (0, 13), (12, 14), (20, 13)).dyn("brass", (0, 10), (12, 11), (20, 10)).dyn("kick", (0, 9))
    b.dyn("percL", (0, 6))
    b.fcurve("sid4", (0, 40), (12, 140), (20, 40))
    b.tempo((18, 32), (19, 36))

    # Verse 4, 20 bars, everything, driven: the reed and the viol, march, tambourine and drone; it presses on to
    # 125 BPM (24 frames per beat) and holds back only for the last line.
    b = P.block("w-v4", 20, fpb=FPB6_PUSH)
    _reed(b, TUNE)
    _march(b, GRY_PROG, 80, push=True)
    viol = counter_line(GRY_PROG, "G3", "Eb4", against=[TUNE], rhythm=[[2, 2], [4], [2, 1, 1], [2, 2]], start="Eb4",
                        inst="r06_viol")
    b.line("wind", viol)
    b.line("percR", drums("..x...x...x...x.", 80, note="E7"), inst="r06_tamb")
    b.line("keysL1", "C2:32 Ab1:16 Eb2:16 Ab1:8 C2:8", inst="r06_drone")
    b.line("keysR1", "G2:32 Eb2:16 Bb2:16 Eb2:8 G2:8", inst="r06_drone")
    b.dyn("brass", (0, 12), (12, 13), (20, 12)).dyn("wind", (0, 9), (12, 10), (20, 9)).dyn("bass", (0, 12))
    b.dyn("kick", (0, 10)).dyn("percL", (0, 7)).dyn("percR", (0, 5)).dyn(["keysL1", "keysR1"], (0, 7))
    b.fcurve("sid6", (0, 60), (12, 180), (20, 40)).fcurve("sid4", (0, 40), (12, 120), (20, 0))
    b.tempo((4, 24), (16, 28), (18, 32), (19, 40))

    # Coda, 4 bars: "comfort and joy" once more on the reed, slowing; C minor to G7.
    b = P.block("w-coda", 4, fpb=FPB6)
    _reed(b, "G4:1 Ab4:1 Bb4:1 C5:1 G4:1 F4:1 Eb4:1 D4:1 C4:4 B3:4")
    b.line("bass", "C1:4 Ab0:4 F1:4 G1:4", inst="r06_basstune")
    b.line("keysL1", "C2:8 Ab1:4 G1:4", inst="r06_drone")
    b.line("keysR1", "G2:8 F2:4 D2:4", inst="r06_drone")
    b.line("kick", "C3:1 r:3 C3:1 r:3 C3:1 r:7", inst="r06_drum")
    b.dyn("brass", (0, 11), (4, 9)).dyn("bass", (0, 12), (4, 10)).dyn(["keysL1", "keysR1"], (0, 7), (4, 5))
    b.dyn("kick", (0, 9))
    b.tempo((1, 36), (2, 40), (3, 48))
