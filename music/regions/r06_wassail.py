"""Region 6: Wassail. A dark procession over a drone, C Aeolian to E-flat, 57.7 BPM (52 frames per beat), heavy 4/4
then 6/8.

The region begins with an open fifth (C and G) on two square-wave drones whose pulse narrows from 50 % to 20 % over
half a minute, so the drone grows reedier without changing pitch, and a frame drum (a triangle that falls two
octaves in four frames). The deepest moving bass of the cycle is a sawtooth through a resonant low-pass whose
cutoff opens over whole phrases and closes again.

God Rest Ye Merry, Gentlemen stays Aeolian (flat seventh, minor fifth, minor fourth; no leading note anywhere),
played by one hard-sync fiddle: a silent master oscillator carries the pitch and the audible sawtooth is synced to
it at a pitch that climbs from a fourth to a twelfth above it over each note, so the formant sweeps upwards like a bow pressing harder. E-flat major
appears only at "O tidings of comfort and joy". The second verse puts the tune in the bass, with the fiddle above
it, and where the C-minor cadence is due the tune stops on E-flat over C-flat major (the flat sixth of E-flat):
the moment to look up. I Saw Three Ships follows in 6/8 as a dance on frame-drum and tambourine programs, the
second time over the God Rest Ye chorus in long notes as a cantus firmus in the bass. The region ends on G7, the
dominant of Region 7's C. See NOTES-r06.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, counter_line, split_at, augment  # noqa: F401
from instruments import inst, pwm, pw_sweep, fenv, vib, sync

FPB6 = 52

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies, quarter note = 1 beat.

# God Rest Ye Merry, Gentlemen (traditional English), transposed so that E minor becomes C Aeolian. One pickup bar
# and 19 bars = 80 beats.
GRY = ("r:3 C5:1 "
       "C5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:1 Bb4:1 C5:1 D5:1 Eb5:1 F5:1 G5:3 C5:1 "
       "C5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:1 Bb4:1 C5:1 D5:1 Eb5:1 F5:1 G5:3 G5:1 "
       "Ab5:1 F5:1 G5:1 Ab5:1 Bb5:1 C6:1 G5:1 F5:1 Eb5:1 C5:1 D5:1 Eb5:1 F5:2 Eb5:1 F5:1 "
       "G5:2 Ab5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:2 Eb5:0.5 D5:0.5 C5:1 F5:2 Eb5:1 F5:1 "
       "G5:1 Ab5:1 Bb5:1 C6:1 G5:1 F5:1 Eb5:1 D5:1 C5:3 r:1")
GRY_DECEPTIVE = GRY[:GRY.rindex("C5:3 r:1")] + "Eb5:3 r:1"      # the second verse stops on E-flat
_, GRY_CHORUS = split_at(GRY, 52)                               # "O tidings of comfort and joy", 28 beats

# I Saw Three Ships (traditional English), E-flat, 6/8 (one bar = 3 beats).
TS_A = ("Eb5:1 Eb5:0.5 F5:1 G5:0.5 Bb5:1 G5:0.5 F5:1 Ab5:0.5 "
        "G5:1 Eb5:0.5 Eb5:1 G5:0.5 F5:1 D5:0.5 Bb4:1 Bb4:0.5")
TS_B = ("Eb5:1 Eb5:0.5 F5:1 G5:0.5 Bb5:1 G5:0.5 F5:1 Ab5:0.5 "
        "G5:1 Eb5:0.5 Eb5:0.5 F5:0.5 G5:0.5 F5:1.5 Eb5:1 r:0.5")
TS = TS_A + " " + TS_B

# Harmony. Verse 1: Aeolian over the C pedal (bars 1-8), E-flat only at "tidings" (bar 13).
V1 = ("Cm:4 Cm9:4 Bb/C:4 Abmaj7/C:4 Gm7/C:4 Cm9:4 Bb/C:4 Fm9/C:4 Gm7:4 "
      "Fm7:4 Bb9sus4:4 Cm9:4 Fm9:4 Ebmaj7/G:4 Gm7:4 Cm9:2 Abmaj7:2 Fm9:4 Ebmaj9/G:2 Abmaj9:2 Gm7:2 Bb9sus4:2 Cm9:4")
# Verse 2: E-flat colours, and C-flat major 7 where the cadence is due.
V2 = ("Abmaj9:4 Cm9:4 Ebmaj9/Bb:4 Abmaj9:4 Eb69/G:4 Cm9:4 Ebmaj9/Bb:4 Abmaj9:4 Gm7:4 "
      "Abmaj9:4 Eb69/G:4 Cm9:4 Fm9:4 Eb69/G:4 Bb9sus4:4 Cm9:2 Abmaj7:2 Fm9:4 Ebmaj9/G:2 Abmaj9:2 Gm7:2 Bb9sus4:2 "
      "Cbmaj7:4")
TS_PROG = ("Bb9sus4:3 Eb69:3 Eb69:1.5 Bb9sus4:1.5 Cm9:3 Bb9:3 Abmaj9:3 Eb69/G:1.5 Bb9sus4:1.5 Abmaj9:1.5 Fm9:1.5 "
           "Bb9:1.5 Eb69:1.5")
TS_PROG_CF = "Eb69/G:3 Ab69:3 Eb69/G:3 Ebmaj9/G:3 Fm9:3 Eb69:1.5 Abmaj9/Eb:1.5 Bb/D:1.5 Cm9:1.5 Cm11:3"
# The chorus in long notes (G Ab G G F Eb D C), the cantus firmus under the second dance.
CF = "G2:3 Ab2:3 G2:3 G2:3 F2:3 Eb2:3 D2:3 C2:3"
CODA = "Eb69:4 Cm9:4 Abmaj7:4 Fm9:4 Dm7b5:4 G7sus4:4 G7:8"

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Drones (SIDs 1 and 5): a square narrowing to a reedy 20 % over 8 seconds, through a warm low-pass.
    "r06_drone": inst("pulse", [12, 0, 15, 13], pulse=pw_sweep(0.5, 0.2, 400), filt=fenv("650Hz", 5, "lowpass")),
    # The sync fiddle (SID 6 channel 3, filtered): a sawtooth synced to the silent master on bellR; its own
    # pitch climbs from a fourth to a twelfth above the note, so the formant sweeps up through each note.
    "r06_fiddle": inst("sawtooth", [6, 8, 11, 9], table=[{"wave": "saw", "sync": True, "note": f"+{o}", "frames": f}
                                                        for o, f in ((5, 6), (7, 6), (10, 8), (12, 10), (15, 30))]
                       + [{"wave": "saw", "sync": True, "note": "+19"}],
                       filt=fenv("1400Hz", 6, "lowpass"), vibrato=vib(0.12, 5.2, 35, 30)),
    "r06_master": inst("triangle", [0, 0, 0, 0], table=[{"wave": "none"}], vibrato=vib(0.12, 5.2, 35, 30)),
    # Deep bass (SID 4 channel 1): sawtooth through a resonant low-pass (the phrase sweeps are section ramps).
    "r06_bass": inst("sawtooth", [4, 8, 12, 9], filt=fenv("300Hz", 12, "lowpass")),
    # Frame drum (kick voice): a triangle falling two octaves in four frames.
    "r06_frame": inst("triangle", [0, 7, 0, 6], table=[{"wave": "tri", "note": f"+{o}", "frames": 1} for o in (24, 17, 10, 5)]
                      + [{"wave": "tri", "note": "+0"}], hr=("test", 2)),
    # Tambourine (percL, percR): noise at two fixed rates with a soft 8 ms attack.
    "r06_tamb": inst("noise", [1, 5, 0, 5], table=[{"wave": "noise", "note": "A6"}]),
    "r06_jingle": inst("noise", [1, 3, 0, 3], table=[{"wave": "noise", "note": "E7"}]),
    # The pipe (Three Ships): a narrow pulse, quick breathing, a grace note from below.
    "r06_pipe": inst("pulse", [2, 7, 10, 7], pulse=pwm(0.12, 0.22, 25, start=0.15),
                     table=[{"wave": "pulse", "note": "-2", "frames": 2}, {"wave": "pulse", "note": "+0"}]),
    # Viol (wind role, SID 2 channel 3, filtered): low triangle-saw countermelody.
    "r06_viol": inst("sawtooth", [7, 6, 11, 9], filt=fenv("700Hz", 4, "lowpass")),
})


def framedrum(pattern, total):
    """A procession rhythm from a bar pattern (x = stroke, . = rest; one character a quarter beat)."""
    one = " ".join("C3:0.25" if c == "x" else "r:0.25" for c in pattern)
    bar = beats_of(one)
    n = int(total // bar)
    return " ".join([one] * n) + (f" r:{total - n * bar}" if total > n * bar else "")


def fiddle(b, line):
    """The sync fiddle: master (silent) on bellR carries the pitch, the slave on brass."""
    b.line("bellR", with_inst(line, "r06_master"))
    b.line("brass", with_inst(line, "r06_fiddle"))


def build():
    # Drone, 8 bars: the open fifth narrows; the frame drum starts the procession; the bass enters on C.
    b = P.block("w-drone", 8, seg=2, fpb=FPB6)
    b.line("keysL1", "C2:32", inst="r06_drone")
    b.line("keysR1", "r:2 G2:30", inst="r06_drone")
    b.line("kick", "r:8 " + framedrum("x.......x...x...", 24), inst="r06_frame")
    b.line("bass", "r:16 C1:16", inst="r06_bass")
    b.dyn(["keysL1", "keysR1"], (0, 7), (8, 11)).dyn("kick", (2, 8), (8, 10)).dyn("bass", (4, 9), (8, 12))
    b.fcurve("sid4", (4, -100), (8, 0)).fcurve("sid1", (0, -50), (8, 50)).fcurve("sid5", (0, -50), (8, 50))

    # Verse 1, 20 bars: the sync fiddle sings God Rest Ye over the C drone; the bass moves under bars 9-19.
    b = P.block("w-verse1", 20, seg=2, fpb=FPB6)
    fiddle(b, GRY)
    b.line("keysL1", "C2:36 r:44", inst="r06_drone")
    b.line("keysR1", "G2:36 r:44", inst="r06_drone")
    b.line("bass", "C1:36 " + _bass(V1, 36), inst="r06_bass")
    b.line("wind", "r:36 " + counter_line(_from(V1, 36), "G3", "Eb4", against=[_tail(GRY, 36)], inst="r06_viol",
                                          rhythm=[[4], [2, 2], [4], [4], [4], [2, 2], [2], [2], [4], [2], [2], [2], [2], [4]]))
    b.line("kick", framedrum("x.......x...x...", 80), inst="r06_frame")
    b.dyn("brass", (0, 10), (12, 12), (20, 11)).dyn(["keysL1", "keysR1"], (0, 11), (9, 9))
    b.dyn("bass", (0, 12), (20, 12)).dyn("wind", (9, 8), (20, 10)).dyn("kick", (0, 10), (20, 9))
    b.fcurve("sid4", (0, 0), (9, 0), (13, 300), (19, 50)).fcurve("sid6", (0, -100), (13, 200), (20, 0))

    # Verse 2, 20 bars: the tune two octaves down in the bass; the fiddle above it with a counter-line; the
    # tambourine joins; the cadence turns to C-flat major 7 (the tune stops on E-flat).
    b = P.block("w-verse2", 20, seg=2, fpb=FPB6)
    tune = octave(GRY_DECEPTIVE, -3)
    b.line("bass", with_inst(tune, "r06_bass"))
    top = counter_line(V2, "C5", "C6", against=[tune], start="G5", inst="r06_fiddle",
                       rhythm=[[4], [2, 2], [3, 1], [4], [2, 2], [2, 2], [3, 1], [4]] * 2 + [[4], [2], [2], [4], [2], [2], [2], [2], [4]])
    b.line("brass", top)
    b.line("bellR", top.replace("@r06_fiddle", "@r06_master"))
    b.line("wind", counter_line(V2, "G3", "G4", against=[tune, top], inst="r06_viol"))
    b.line("keysL1", inner_voices(V2, 1, "C3", "C4", against=[tune, top], key="v2L", inst="r06_drone")[0])
    b.line("keysR1", inner_voices(V2, 1, "Eb3", "Eb4", against=[tune, top], key="v2R", inst="r06_drone")[0])
    b.line("kick", framedrum("x.......x...x.x.", 80), inst="r06_frame")
    b.line("percL", "r:16 " + framedrum("....x.......x...", 64), inst="r06_tamb")
    b.dyn("bass", (0, 12), (20, 13)).dyn("brass", (0, 10), (12, 12), (19, 13), (20, 11)).dyn("wind", (0, 8), (20, 10))
    b.dyn(["keysL1", "keysR1"], (0, 7), (20, 9)).dyn("kick", (0, 10), (20, 11)).dyn("percL", (4, 6), (20, 8))
    b.fcurve("sid4", (0, -50), (12, 200), (19, 300), (20, 0)).fcurve("sid6", (0, 0), (19, 250), (20, 0))
    b.fcurve("sid1", (0, 0), (20, 150)).fcurve("sid5", (0, 0), (20, 150))

    # Three Ships, 17 bars of 6/8: a bar of drums, then the tune on the pipe twice; the second time over the
    # God Rest Ye chorus in long notes in the bass.
    b = P.block("w-ships", 17, meter="6/8", seg=2, fpb=FPB6)
    tune = "r:3 " + TS + " " + TS
    b.line("lead", with_inst(tune, "r06_pipe"))
    b.line("bass", with_inst("Bb1:3 " + _bass(TS_PROG[len("Bb9sus4:3 "):], 0, 25) + " " + CF, "r06_bass"))
    prog = TS_PROG[len("Bb9sus4:3 "):] + " " + TS_PROG_CF
    b.line("wind", "r:3 " + counter_line(prog, "Bb3", "G4", against=[TS + " " + TS], inst="r06_viol",
                                          rhythm=[[1.5, 1.5], [1.5], [1.5], [1.5, 1.5], [1.5, 1.5]]))
    b.line("keysL1", "Eb2:51", inst="r06_drone")
    b.line("keysR1", "Bb2:51", inst="r06_drone")
    b.line("kick", framedrum("x.....x.....", 51), inst="r06_frame")
    b.line("percL", framedrum("......x.....", 51), inst="r06_tamb")
    b.line("percR", framedrum("..x.x...x.x.", 51), inst="r06_jingle")
    b.dyn("lead", (1, 11), (17, 12)).dyn("bass", (0, 11), (17, 12)).dyn("wind", (1, 8), (17, 10))
    b.dyn(["keysL1", "keysR1"], (0, 6), (17, 8)).dyn("kick", (0, 10), (17, 11)).dyn(["percL", "percR"], (0, 6), (17, 8))
    b.fcurve("sid4", (0, 0), (9, 150), (17, 50)).fcurve("sid1", (0, -100)).fcurve("sid5", (0, -100))

    # Coda, 8 bars: "O tidings" once more on the fiddle, slower; the drone returns; E-flat to G7.
    b = P.block("w-coda", 8, seg=2, fpb=FPB6)
    tid = "G5:4 Ab5:2 G5:2 G5:2 F5:2 Eb5:2 D5:2 C5:4 r:4 B4:8"
    fiddle(b, tid)
    b.line("bass", bass_line(CODA, 24, inst="r06_bass"))
    b.line("keysL1", "Eb2:16 G1:16", inst="r06_drone")
    b.line("keysR1", "Bb2:16 D2:16", inst="r06_drone")
    b.line("kick", framedrum("x.......x.......", 24) + " r:8", inst="r06_frame")
    b.dyn("brass", (0, 11), (8, 9)).dyn("bass", (0, 12), (8, 10)).dyn(["keysL1", "keysR1"], (0, 9), (8, 7))
    b.dyn("kick", (0, 9), (6, 6))
    b.fcurve("sid4", (0, 100), (8, -100)).fcurve("sid6", (0, 100), (8, -50))


def _from(prog, at):
    out, pos = [], F(0)
    for t in prog.split():
        if pos >= at:
            out.append(t)
        pos += F(t.rsplit(":", 1)[1])
    return " ".join(out)


def _tail(line, at):
    return _from(line, at)


def _bass(prog, at, lo=24):
    return bass_line(_from(prog, at), lo)
