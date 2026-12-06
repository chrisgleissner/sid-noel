"""Region 10: Return. Silent Night as a guitar lullaby in 6/8, D-flat, and a music box goodnight.

Revision 5 (docs/briefs/recompose-traditional.md). Silent Night in Gruber's own 6/8 at a dotted-quarter pulse of
50 (40 frames per beat): a fingerpicked guitar (bass on the two pulses of the bar, the chord broken in eighths above
it) with the plainest harmony, D-flat, A-flat 7 and G-flat. Verse 1 is the guitar alone, its tune on a second
plucked string. In verse 2 a warm voice sings, and a soft string pad enters at "sleep in heavenly peace". In
verse 3 the music box of Region 1 plays the tune over the guitar and the strings. In verse 4 the voice sings an
octave lower and a flute descant floats above it; the last line slows. Then the celesta plays the first phrase of
Joy to the World, slowing to a last D-flat chord, and a short silence (two beats, 0.6 s) releases every voice before the cycle
starts again.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, augment, counter_line, split_at  # noqa: F401
from instruments import inst, pwm, fenv, vib, strike
from trad import bass_pattern, broken, chorale

FPB10 = 40
M = "6/8"

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in D-flat.

# Silent Night (Franz Gruber, 1818), written here in 3/4 values and halved to 6/8 (eighth = half a beat).
SN_34 = ("Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 C5:3 Db5:2 Db5:1 Ab4:3 "
         "Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 "
         "Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 Gb5:1.5 Eb5:0.5 C5:1 Db5:3 F5:3 Db5:1.5 Ab4:0.5 F4:1 "
         "Ab4:1.5 Gb4:0.5 Eb4:1 Db4:6")                                                       # 72 values
SN_PROG_34 = "Db:9 Db:3 Ab7:6 Db:6 Gb:6 Db:6 Gb:6 Db:6 Ab7:6 Db:3 Bbm:3 Db/Ab:3 Ab7:3 Db:6"
SN = augment(SN_34, F(1, 2))                       # 36 beats = 12 bars of 6/8
SN_PROG = augment(SN_PROG_34, F(1, 2))
# Verse 3: the same tune, two colours (G-flat 6 and B-flat minor 7).
SN_PROG3 = augment("Db:9 Bbm7:3 Ab7:6 Db:6 Gb:6 Db:6 Gb6:6 Db:6 Ab7:6 Db:3 Bbm7:3 Db/Ab:3 Ab7:3 Db:6", F(1, 2))
# Joy to the World (Handel arr. Lowell Mason, 1839): its first phrase, the falling scale, in 6/8 values.
JOY = "Db5:1.5 C5:1 Bb4:0.5 Ab4:1.5 r:1.5 Gb4:1 F4:0.5 Eb4:1.5 Db4:3"                      # 12 beats
JOY_PROG = "Db:3 Db/F:1.5 Gb:1.5 Db/Ab:1.5 Ab7:1.5 Db:3"
INTRO = "Db:3 Gb/Db:3 Db:3 Ab7sus4:1.5 Ab7:1.5"

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # The guitar: a plucked pulse near square, its bass strings through the SID 4 low-pass.
    "r10_guitar": inst("pulse", [0, 9, 2, 9], pw=0.42),
    "r10_gbass": inst("triangle", [0, 9, 4, 9], filt=fenv("600Hz", 2, "lowpass")),
    # The guitar's melody string: a little brighter and longer.
    "r10_gtune": inst("pulse", [0, 9, 6, 9], pw=0.46),
    # The voice: a soft pulse breathing slowly, vibrato only once a note has settled.
    "r10_voice": inst("pulse", [4, 6, 12, 8], pulse=pwm(0.42, 0.5, 200, start=0.46), vibrato=vib(0.07, 4.6, 36, 40)),
    # Flute descant on SID 3.
    "r10_flute": inst("triangle", [4, 5, 12, 8], vibrato=vib(0.07, 4.8, 36, 40)),
    # String pad on SID 8.
    "r10_strings": inst("sawtooth", [10, 6, 11, 11], filt=fenv("800Hz", 2, "lowpass")),
    # The celesta of Region 1.
    "r10_celesta": inst("triangle", [0, 9, 0, 9], table=strike("tri", 12, 1)),
})

PAD = ("padL1", "padL2", "padL3")


def _guitar(b, prog):
    """Fingerpicking in 6/8: the bass on each dotted quarter, the chord broken above it in eighths."""
    b.line("bass", bass_pattern(prog, 37, ("R", "-", "-", "5", "-", "-"), F(1, 2), inst="r10_gbass"))
    b.line("pluckL2", broken(prog, [0, 1, 2, 0, 1, 2], "F3", "Db4", unit=F(1, 2), key="gtr", inst="r10_guitar"))


def build():
    # Intro, 4 bars: the guitar alone.
    b = P.block("r-intro", 4, meter=M, fpb=FPB10)
    _guitar(b, INTRO)
    b.dyn("bass", (0, 8)).dyn("pluckL2", (0, 6), (4, 7))
    b.tempo((3, 44))

    # Verse 1, 12 bars: the guitar plays the tune on its melody string.
    b = P.block("r-silent1", 12, meter=M, fpb=FPB10)
    b.line("pluckR2", with_inst(SN, "r10_gtune"))
    _guitar(b, SN_PROG)
    b.dyn("pluckR2", (0, 11)).dyn("bass", (0, 8)).dyn("pluckL2", (0, 6))
    b.tempo((11, 44))

    # Verse 2, 12 bars: the voice; the strings from "sleep in heavenly peace" (bar 9).
    b = P.block("r-silent2", 12, meter=M, fpb=FPB10)
    b.line("lead", with_inst(SN, "r10_voice"))
    _guitar(b, SN_PROG)
    for role, ln in zip(PAD, chorale(SN_PROG, 3, "F3", "Db4", key="p2", avoid=[SN])):
        b.line(role, place(36, (24, split_at(ln, 24)[1])), inst="r10_strings")
    b.dyn("lead", (0, 11), (8, 12), (12, 11)).dyn("bass", (0, 8)).dyn("pluckL2", (0, 6))
    b.dyn(list(PAD), (8, 4), (12, 6))
    b.tempo((11, 44))

    # Verse 3, 12 bars: the music box (Region 1's celesta) plays the tune an octave up over the guitar and the strings.
    b = P.block("r-silent-box", 12, meter=M, fpb=FPB10)
    b.line("pluckR2", with_inst(octave(SN, 1), "r10_celesta"))
    _guitar(b, SN_PROG)
    for role, ln in zip(PAD, chorale(SN_PROG, 3, "F3", "Db4", key="pb", avoid=[SN])):
        b.line(role, ln, inst="r10_strings")
    b.dyn("pluckR2", (0, 10)).dyn("bass", (0, 8)).dyn("pluckL2", (0, 6)).dyn(list(PAD), (0, 5), (12, 5))
    b.tempo((11, 44))

    # Verse 4, 12 bars: the voice an octave lower, the flute's descant, the strings throughout; the last line slows.
    b = P.block("r-silent3", 12, meter=M, fpb=FPB10)
    low = octave(SN, -1)
    b.line("lead", with_inst(low, "r10_voice"))
    desc = counter_line(SN_PROG3, "Ab4", "F5", against=[low], rhythm=[[F(3, 2), F(3, 2)], [3], [F(3, 2), 1, F(1, 2)]],
                        start="Db5", inst="r10_flute")
    b.line("lead2", desc)
    _guitar(b, SN_PROG3)
    for role, ln in zip(PAD, chorale(SN_PROG3, 3, "Bb2", "Gb3", key="p3", avoid=[low, desc])):
        b.line(role, ln, inst="r10_strings")
    b.dyn("lead", (0, 12)).dyn("lead2", (0, 8), (8, 10), (12, 8)).dyn("bass", (0, 8)).dyn("pluckL2", (0, 6))
    b.dyn(list(PAD), (0, 6), (8, 8), (12, 6))
    b.tempo((9, 44), (10, 48), (11, 52))

    # Goodnight, 6 bars: the celesta plays the first phrase of Joy to the World over the guitar, then the last chord.
    b = P.block("r-goodnight", 6, meter=M, fpb=FPB10)
    b.line("lead", place(18, (0, JOY)), inst="r10_celesta")
    b.line("pluckR2", place(18, (12, "Db5:6")), inst="r10_celesta")
    _guitar(b, JOY_PROG + " Db:6")
    # the strings hold the last D-flat chord, fading, so the region does not end in a dead silence
    for role, ln in zip(PAD, ("r:12 Db3:6", "r:12 F3:6", "r:12 Ab3:6")):
        b.line(role, ln, inst="r10_strings")
    b.dyn(list(PAD), (4, 6), (6, 3))
    b.dyn("lead", (0, 10)).dyn("pluckR2", (0, 9)).dyn("bass", (0, 8), (6, 6)).dyn("pluckL2", (0, 6), (6, 4))
    b.tempo((2, 44), (3, 48), (4, 52))

    # One silent bar: every voice is released before the cycle starts again.
    P.block("r-rest", 1, meter="2/4", fpb=16)
