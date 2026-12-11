"""Region 6: Wassail. God Rest Ye Merry, Gentlemen over a very deep bass (C minor: mystery and momentum), and I
Saw Three Ships as a buoyant jig (E-flat major). Release 1.0.2.

The user loves this region's very deep bass under a melody; it stays: a plucked sawtooth in octaves 1 and 2 whose
resonant filter opens on every note. The tune is sung by a reed (a sawtooth hard-synced one octave above a silent
master: one fixed, warm formant that never sweeps).
- Intro: the deep bass and the frame drum; a wind of band-pass noise turns slowly in the dark (SID 5); one real
  chime rings in the silence.
- Verse 1 (94 BPM): the reed alone over the bass, the drum, a low drone fifth (now quiet: SIDs 1 and 5 play at
  volume 15), the wind.
- Verse 2 (pushed to 107 BPM): momentum. Two one-frame minor chords interlock on the off-beats, left on "one-and"
  and "three-and", right on "two-and" and "four-and", their resonant low-pass shutting at once; a viol sings a
  hand-written counter-line below the reed (falling tetrachords from "comfort and joy").
- I Saw Three Ships, 6/8, three times: the fiddle (its quarter notes cut from a tone above in the last time, an
  Irish ornament), a bodhran, a reedy accordion on the after-beats; the second time a tin whistle has the tune alone
  first, then sings the folk "seconds" (a third below the fiddle); a real tambourine in the link before the jig.
- Verse 3: the tune in the deep bass, the reed above it on a hand-written line from "comfort and joy", the wind.
- Verse 4: everything, the counter-line and the interlocking chords, pressing on to 125 BPM; the coda slows into
  G7, the dominant of Region 7's C.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, counter_line, split_at  # noqa: F401
from instruments import inst, pwm, fenv, vib, grace
from idiom import stabs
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
    # After-beat chords in the jig: a reedy accordion, short squares whose width shakes fast.
    "r06_chord": inst("pulse", [0, 6, 1, 6], pulse=pwm(0.36, 0.50, 6, start=0.44)),
    # The fiddle's cut: the same fiddle entering from a tone above for two frames (Irish ornament).
    "r06_fiddle_cut": inst("sawtooth", [2, 6, 11, 7], table=grace("saw", 2, 2), filt=fenv("2400Hz", 2, "lowpass"),
                           vibrato=vib(0.07, 5.5, 20, 20)),
    # Tin whistle seconds (right, SID 6 voice 1): a soft triangle, small vibrato.
    "r06_whistle": inst("triangle", [2, 5, 11, 7], vibrato=vib(0.05, 5.8, 18, 20)),
    # Interlocking off-beat chords (SID 1 left, SID 5 right): one-frame minor chords, the resonant low-pass shuts.
    "r06_lock": inst("pulse", [0, 6, 3, 5], pw=0.5, filt=fenv("1300Hz", 10, "lowpass", (-10, 15))),
    # Wind (SID 5 filter): noise through a resonant band-pass that turns slowly up and down, very soft.
    "r06_wind": inst("noise", [8, 0, 15, 10], table=[{"wave": "noise", "note": "C5"}],
                     filt=fenv("700Hz", 12, "bandpass", (3, 60), (-3, 60), loop=1)),
})

# The viol's counter-line for verses 2 and 4, written below the reed against GRY_PROG: falling tetrachords from
# "comfort and joy", a B natural under each G7, rests at the line ends.
COUNTER = ("r:4 Eb3:2 G3:2 Ab3:2 F3:2 Eb3:2 F3:1 Ab3:1 D3:1 F3:1 B2:1 C3:1 Eb3:1 D3:0.5 C3:0.5 G3:2 Ab3:2 F3:2 "
           "Eb3:1 C3:1 Ab3:2 G3:2 Bb3:2 C4:2 Bb3:2 D4:1 Eb4:1 Eb4:1 D4:1 C4:1 G3:1 F3:1 G3:1 Ab3:2 G3:1 F3:1 "
           "Eb3:2 C3:1 Bb2:1 Bb2:1 D3:1 Eb3:1 B2:1 C3:2 C3:1 Ab2:1 D3:2 Eb3:1 F3:1 Bb3:1 C4:1 Bb3:1 Ab3:1 "
           "Eb3:1 C3:1 G3:1 F3:1 Eb3:3 r:1")
# Verse 3's reed line above the tune in the bass, hand-written from "comfort and joy" (the falling G F Eb D C), with
# breaths at the line ends.
V3_TOP = ("r:4 G4:2 Eb4:1 r:1 C5:2 D5:1 r:1 Eb5:1 C5:1 Ab4:2 B4:2 D5:1 C5:1 "
          "r:1 G4:1 Eb4:1 D4:0.5 C4:0.5 C4:2 D4:1 r:1 Eb4:1 Ab4:1 F4:2 G4:3 r:1 Ab4:2 G4:2 "
          "F4:1 Eb4:1 G4:1 F4:1 Eb4:2 D4:1 Eb4:1 Ab4:2 G4:1 F4:1 G4:1 r:1 C5:1 Bb4:1 "
          "G4:1 F4:1 Eb4:1 D4:1 C4:2 r:1 Ab4:1 Ab4:2 G4:1 F4:1 G4:1 Ab4:1 Bb4:1 C5:1 Eb5:1 C5:1 G4:1 B4:1 C5:3 r:1")
# Verse 4: the viol's last line rises instead of repeating verse 2's.
COUNTER4 = split_at(COUNTER, 60)[0] + " C3:1 Eb3:1 Eb3:1 F3:1 Ab3:2 G3:1 F3:1 G3:1 Ab3:1 Bb3:1 C4:1 G3:1 Ab3:1 G3:1 F3:0.5 D3:0.5 Eb3:3 r:1"
EB_MAJOR = [63, 65, 67, 68, 70, 72, 74]


def third_below(line, scale=EB_MAJOR):
    """The folk "seconds": the line a diatonic third lower."""
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        if n == "r":
            out.append(tok)
            continue
        m = midi(n)
        oc, pc = divmod(m - scale[0], 12)
        deg = min(range(7), key=lambda i: abs((scale[i] - scale[0]) - pc))
        o2, d2 = divmod(deg - 2, 7)
        out.append(f"{name(scale[d2] + 12 * (oc + o2))}:{d}")
    return " ".join(out)


def _lock(b, prog):
    """Interlocking off-beat chords: left on 1-and and 3-and, right on 2-and and 4-and."""
    b.line("keysL1", stabs(prog, (F(1, 2), F(5, 2)), "G3", "Eb4", n=3, speed=1, length=F(1, 2), key="lkL", inst="r06_lock"))
    b.line("keysR1", stabs(prog, (F(3, 2), F(7, 2)), "C4", "G4", n=3, speed=1, length=F(1, 2), key="lkR", inst="r06_lock"))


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
    b.dyn("bass", (0, 10), (4, 12)).dyn("kick", (0, 8), (4, 10)).dyn("percL", (2, 5), (4, 7))
    b.line("keysR1", "C4:16", inst="r06_wind")
    b.dyn("keysL1", (0, 3), (4, 5)).dyn("keysR1", (0, 3), (4, 4))
    b.fcurve("sid4", (0, -40), (4, 0)).fcurve("sid5", (0, -40), (4, 40))
    # SAMPLE HOOK: one real chime (retuned to C3) in the dark, with only the bass, the drum and the wind.
    _sample(b, 0, "chime_b2", 30, note=48)

    # Verse 1, 20 bars: the reed sings over the march.
    b = P.block("w-v1", 20, fpb=FPB6)
    _reed(b, TUNE)
    _march(b, GRY_PROG, 80)
    b.line("keysL1", "C2:32 Ab1:16 Eb2:16 Ab1:8 C2:8", inst="r06_drone")
    b.line("keysR1", "C4:80", inst="r06_wind")
    b.dyn("brass", (0, 11), (12, 12), (20, 11)).dyn("bass", (0, 12)).dyn("kick", (0, 9)).dyn("percL", (0, 6))
    b.dyn("keysL1", (0, 5), (20, 4)).dyn("keysR1", (0, 3), (12, 4), (20, 2))
    b.fcurve("sid5", (0, 0), (10, 80), (20, 0))
    b.fcurve("sid6", (0, 0), (12, 120), (20, 0)).fcurve("sid4", (0, 0), (12, 60), (20, 0))
    b.tempo((19, 36))

    # Verse 2, 20 bars, pushed to 107 BPM: the viol adds a counter-line, the tambourine joins.
    b = P.block("w-v2", 20, fpb=FPB6_PUSH)
    _reed(b, TUNE)
    _march(b, GRY_PROG, 80, push=True)
    b.line("wind", COUNTER, inst="r06_viol")
    b.line("percR", drums("..x...x...x...x.", 80, note="E7"), inst="r06_tamb")
    _lock(b, GRY_PROG)
    b.dyn("brass", (0, 12), (12, 13), (20, 12)).dyn("wind", (0, 8), (12, 10), (20, 9)).dyn("bass", (0, 12))
    b.dyn("kick", (0, 10)).dyn("percL", (0, 7)).dyn("percR", (0, 4), (20, 5)).dyn(["keysL1", "keysR1"], (0, 5), (12, 6), (20, 5))
    b.fcurve("sid6", (0, 40), (12, 160), (20, 40)).fcurve("sid4", (0, 20), (12, 100), (20, 0))
    b.tempo((18, 32), (19, 36))

    # Link, 4 bars: drums alone, then the chords turn to E-flat.
    b = P.block("w-link", 4, fpb=FPB6_PUSH)
    _march(b, LINK, 16)
    b.dyn("bass", (0, 11)).dyn("kick", (0, 9)).dyn("percL", (0, 7))
    b.tempo((3, 32))
    # SAMPLE HOOK: a real tambourine in the link's last bar, announcing the jig.
    _sample(b, 12, "tambourine", 30)

    # I Saw Three Ships, 16 bars of 6/8, three times through: the fiddle, bass on the dotted beats, after-beat chords.
    for k in (1, 2, 3):
        b = P.block(f"w-ships{k}", 16, meter="6/8", fpb=FPB6_JIG)
        tune = TS + " " + TS
        prog = TS_PROG + " " + TS_PROG
        if k == 2:      # the whistle alone has the first time; then the fiddle, the whistle a third below it
            b.line("brass", place(48, (24, TS)), inst="r06_fiddle")
            b.line("pluckR1", octave(TS, 1) + " " + third_below(TS), inst="r06_whistle")
            b.dyn("pluckR1", (0, 11), (8, 11), (9, 8), (16, 9))
        else:
            b.line("brass", _cuts(tune) if k == 3 else with_inst(tune, "r06_fiddle"))
        b.line("bass", bass_pattern(prog, 27, ("R", "-", "-", "5", "-", "-"), F(1, 2), inst="r06_bass"))
        b.line("pluckL1", afterbeats(prog, (F(1, 2), 1, 2, F(5, 2)), "Bb3", "G4", length=F(1, 2), speed=2, key="jL",
                                     inst="r06_chord", bar=3))
        b.line("kick", drums("x.....x.....", 48, note="C3", unit=F(1, 4)), inst="r06_drum")
        b.line("percR", drums("..x.x...x.x.", 48, note="E7", unit=F(1, 4)), inst="r06_tamb")
        if k == 3:
            b.line("pluckR1", third_below(tune), inst="r06_whistle")
            b.dyn("pluckR1", (0, 8), (16, 9))
        b.dyn("brass", (0, 12)).dyn("bass", (0, 11)).dyn("pluckL1", (0, 6)).dyn("kick", (0, 9)).dyn("percR", (0, 5))
        b.fcurve("sid6", (0, 0))
        if k == 3:
            b.dyn("kick", (0, 10)).dyn("percR", (0, 6))
            b.tempo((14, 24), (15, 28))

    # Verse 3, 20 bars, back to C minor at 107 BPM: the tune in the deep bass, the reed answers an octave above
    # the bass with a slow counter-line; the drums. No drone: it would rub against the moving bass.
    b = P.block("w-v3", 20, fpb=FPB6_PUSH)
    bass_tune = octave(GRY, -3)
    b.line("bass", with_inst(bass_tune, "r06_basstune"))
    _reed(b, V3_TOP)
    b.line("kick", drums("x.......x.......", 80, note="C3"), inst="r06_drum")
    b.line("percL", drums("....x.......x...", 80, note="C6"), inst="r06_snare")
    b.line("keysR1", "C4:80", inst="r06_wind")
    b.dyn("bass", (0, 13), (12, 14), (20, 13)).dyn("brass", (0, 10), (12, 11), (20, 10)).dyn("kick", (0, 9))
    b.dyn("percL", (0, 6)).dyn("keysR1", (0, 3), (12, 5), (20, 3))
    b.fcurve("sid5", (0, -40), (12, 120), (20, 0))
    b.fcurve("sid4", (0, 40), (12, 140), (20, 40))
    b.tempo((18, 32), (19, 36))

    # Verse 4, 20 bars, everything, driven: the reed and the viol, march, tambourine and drone; it presses on to
    # 125 BPM (24 frames per beat) and holds back only for the last line.
    b = P.block("w-v4", 20, fpb=FPB6_PUSH)
    _reed(b, TUNE)
    _march(b, GRY_PROG, 80, push=True)
    b.line("wind", COUNTER4, inst="r06_viol")
    b.line("percR", drums("..x...x...x...x.", 80, note="E7"), inst="r06_tamb")
    _lock(b, GRY_PROG)
    b.dyn("brass", (0, 12), (12, 13), (20, 12)).dyn("wind", (0, 9), (12, 10), (20, 9)).dyn("bass", (0, 12))
    b.dyn("kick", (0, 10)).dyn("percL", (0, 7)).dyn("percR", (0, 5)).dyn(["keysL1", "keysR1"], (0, 6), (12, 7), (20, 6))
    b.fcurve("sid6", (0, 60), (12, 180), (20, 40)).fcurve("sid4", (0, 40), (12, 120), (20, 0))
    b.tempo((4, 24), (16, 28), (18, 32), (19, 40))

    # Coda, 4 bars: "comfort and joy" once more on the reed, slowing; C minor to G7.
    b = P.block("w-coda", 4, fpb=FPB6)
    _reed(b, "G4:1 Ab4:1 Bb4:1 C5:1 G4:1 F4:1 Eb4:1 D4:1 C4:4 B3:4")
    b.line("bass", "C1:4 Ab0:4 F1:4 G1:4", inst="r06_basstune")
    b.line("keysL1", "C2:8 Ab1:4 G1:4", inst="r06_drone")
    b.line("keysR1", "G2:8 F2:4 D2:4", inst="r06_drone")
    b.line("kick", "C3:1 r:3 C3:1 r:3 C3:1 r:7", inst="r06_drum")
    b.dyn("brass", (0, 11), (4, 9)).dyn("bass", (0, 12), (4, 10)).dyn(["keysL1", "keysR1"], (0, 4), (4, 3))
    b.dyn("kick", (0, 9))
    b.tempo((1, 36), (2, 40), (3, 48))


def _cuts(line):
    """The fiddle's last time through: quarter notes (and longer) cut from a tone above."""
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        out.append(tok if n == "r" else f"{n}@{'r06_fiddle_cut' if F(d) >= 1 else 'r06_fiddle'}:{d}")
    return " ".join(out)


def _sample(b, beat, name_, vol, note=None):
    """One sampler hit (optional enhancement; never a part)."""
    try:
        from digi import digi
    except ImportError:
        return
    digi(b, beat, name_, vol=vol, pan=8, note=note)
