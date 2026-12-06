"""Region 1: Embers. A music-box overture in D-flat, 94 BPM (32 frames per beat), 4/4.

Revision 5 (docs/briefs/recompose-traditional.md): the cycle opens like a music box being wound up by the fire.
Jingle Bells is played straight, as everyone sings it, on a celesta (a triangle with a one-frame octave strike that
decays), with its echo on the right a half beat later. A harp plays soft broken chords in eighths below it, a
round triangle bass walks the roots and fifths, and a sleigh-bell tick marks beats two and four. Deck the Halls
follows on a warm flute with a delayed vibrato, and the celesta answers each "fa la la" phrase. Jingle Bells
returns once more with a soft pulse pad under it and a gentle ritardando into an E-flat suspended dominant, which
Region 2's A-flat resolves.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, split_at, transpose  # noqa: F401
from instruments import inst, pwm, fenv, vib, strike
from trad import bass_pattern, broken, drums, chorale, echo_line

FPB1 = 32

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in D-flat, quarter note = 1 beat.

# Jingle Bells (Pierpont, 1857), chorus, 16 bars.
JB = ("F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4 "
      "Gb5:1 Gb5:1 Gb5:1.5 Gb5:0.5 Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 F5:1 Eb5:1 Eb5:1 F5:1 Eb5:2 Ab5:2 "
      "F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4 "
      "Gb5:1 Gb5:1 Gb5:1.5 Gb5:0.5 Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 Ab5:1 Ab5:1 Gb5:1 Eb5:1 Db5:4")
JB_PROG = ("Db:4 Bbm7:4 Db/Ab:2 Gb:2 Db:4 Gb:4 Db:2 Bbm7:2 Eb7:4 Ab7:4 "
           "Db:4 Bbm7:4 Db/Ab:2 Gb:2 Db7:4 Gb:2 Gbm6:2 Db/Ab:2 Bbm7:2 Ab7:4 Db:4")

# Deck the Halls (Welsh traditional), 16 bars: A A B A.
DECK_A = ("Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Eb4:0.5 F4:0.5 Gb4:0.5 Eb4:0.5 F4:1.5 Eb4:0.5 "
          "Db4:1 C4:1 Db4:2")
DECK_B = ("Eb4:1.5 F4:0.5 Gb4:1 Eb4:1 F4:1.5 Gb4:0.5 Ab4:1 Eb4:1 F4:0.5 G4:0.5 Ab4:1 Bb4:0.5 C5:0.5 Db5:1 "
          "C5:1 Bb4:1 Ab4:2")
DECK_A2 = ("Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Bb4:0.5 Bb4:0.5 Bb4:0.5 Bb4:0.5 Ab4:1.5 Gb4:0.5 "
           "F4:1 Eb4:1 Db4:2")
DECK = " ".join([DECK_A, DECK_A, DECK_B, DECK_A2])
A_PROG = "Db:4 Db:2 Gb:2 Ebm7:2 Db/F:2 Ab7:2 Db:2"
B_PROG = "Ebm7:2 Ab7:2 Db/F:2 Ab:2 Eb7/G:2 Ab:1 Bbm7:1 Eb7:2 Ab:2"
A2_PROG = "Db:4 Db:2 Gb:2 Gb:2 Db/F:1 Bbm7:1 Ebm7:1 Ab7:1 Db:2"
DECK_PROG = " ".join([A_PROG, A_PROG, B_PROG, A2_PROG])
# The celesta's answers in the rests of the flute: the "fa la la" figure an octave up, one per phrase end.
FALALA = "Eb5:0.5 F5:0.5 Gb5:0.5 Eb5:0.5 F5:1"

INTRO_PROG = "Db:4 Gb/Db:4 Db:4 Ab7sus4:2 Ab7:2"
CODA_PROG = "Gb:4 Db/F:4 Ebm7:4 Ab7sus4:4 Db:4 Gb/Db:4 Db:4 Eb7sus4:4"

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Celesta / music box: a triangle with a one-frame octave strike, decaying to silence.
    "r01_celesta": inst("triangle", [0, 9, 0, 9], table=strike("tri", 12, 1)),
    # The same, softer and shorter, for the echo on the quiet, filtered right SID.
    "r01_celecho": inst("triangle", [0, 8, 0, 8], table=strike("tri", 12, 1)),
    # Harp: a soft triangle pluck.
    "r01_harp": inst("triangle", [0, 8, 4, 8]),
    # Bass: round triangle through the SID 4 low-pass.
    "r01_bass": inst("triangle", [1, 8, 10, 8], filt=fenv("700Hz", 2, "lowpass")),
    # Sleigh-bell tick: a short high noise.
    "r01_tick": inst("noise", [1, 3, 0, 3], table=[{"wave": "noise", "note": "C7"}]),
    # Flute: triangle with a gentle vibrato that only starts on held notes.
    "r01_flute": inst("triangle", [3, 6, 12, 8], vibrato=vib(0.10, 5.0, 25, 30)),
    # Pad: square-ish pulse whose width breathes slowly, on the SID 8 low-pass (SID 9 doubles it, slightly detuned).
    "r01_pad": inst("pulse", [9, 6, 11, 10], pulse=pwm(0.35, 0.5, 120), filt=fenv("900Hz", 3, "lowpass")),
    # Filter owner on SID 5 (quiet right SID): sets a soft low-pass for the celesta echo.
    "r01_room": inst("triangle", [11, 0, 8, 11], filt=fenv("2400Hz", 2, "lowpass")),
})


def _harp(prog, key="harp"):
    return broken(prog, [0, 1, 2, 1], "Ab3", "F4", unit=F(1, 2), key=key, inst="r01_harp")


def build():
    # Intro, 4 bars: the harp and the bass alone; the celesta tries the first "jingle bells".
    b = P.block("e-intro", 4, fpb=FPB1)
    # (nothing at frame 0: the SIDWave trace drops a note at the very first frame of the stream)
    b.line("pluckL1", "r:1 " + split_at(_harp(INTRO_PROG), 1)[1])
    b.line("bass", bass_pattern(INTRO_PROG, 37, ("R", "-", "5", "-"), 1, inst="r01_bass"))
    b.line("lead", place(16, (8, "F5:1 F5:1 F5:2")), inst="r01_celesta")
    b.line("keysR1", "Db5:16", inst="r01_room")
    b.dyn("pluckL1", (0, 6), (4, 8)).dyn("bass", (0, 7), (4, 9)).dyn("keysR1", (0, 2))
    b.tempo((3, 36))

    # Jingle Bells, 16 bars: the celesta with its echo, harp, bass, sleigh-bell ticks.
    b = P.block("e-jingle", 16, fpb=FPB1)
    b.line("lead", with_inst(JB, "r01_celesta"))
    b.line("keysR2", with_inst(echo_line(JB, F(1, 2)), "r01_celecho"))
    b.line("keysR1", "Db5:64", inst="r01_room")
    b.line("pluckL1", _harp(JB_PROG))
    b.line("bass", bass_pattern(JB_PROG, 37, ("R", "-", "5", "-"), 1, inst="r01_bass"))
    b.line("percR", drums("....x.......x...", 64), inst="r01_tick")
    b.dyn("pluckL1", (0, 8), (16, 9)).dyn("bass", (0, 9), (16, 10)).dyn("keysR1", (0, 2)).dyn("percR", (0, 5), (16, 6))
    b.tempo((15, 36))

    # Deck the Halls, 16 bars: the flute sings, the celesta answers each phrase end, the pad enters at the B part.
    b = P.block("e-deck", 16, fpb=FPB1)
    b.line("lead", with_inst(octave(DECK, 1), "r01_flute"))
    ans = place(64, (12, octave(FALALA, 1)), (28, octave(FALALA, 1)), (60, "Db6:0.5 Eb6:0.5 F6:0.5 Db6:0.5 Ab5:2"))
    b.line("pluckR2", with_inst(ans, "r01_celesta"))
    b.line("pluckL1", _harp(DECK_PROG))
    b.line("bass", bass_pattern(DECK_PROG, 37, ("R", "5"), 1, inst="r01_bass"))
    pad = chorale(DECK_PROG, 3, "F3", "Db4", key="pad", avoid=[octave(DECK, 1)])
    for role, ln in zip(("padL1", "padL2", "padL3"), pad):
        b.line(role, place(64, (32, split_at(ln, 32)[1])), inst="r01_pad")
    b.line("percR", drums("....x.......x...", 64), inst="r01_tick")
    b.dyn("lead", (0, 11), (8, 12), (12, 13), (16, 11)).dyn("pluckL1", (0, 8), (16, 8)).dyn("bass", (0, 10))
    b.dyn(["padL1", "padL2", "padL3"], (8, 4), (12, 6), (16, 5)).dyn("percR", (0, 5), (16, 5))
    b.fcurve("sid8", (8, -60), (12, 40), (16, 0))
    b.tempo((15, 36))

    # Deck the Halls 2, 16 bars: the celesta has the tune, the flute answers the phrase ends, the pad throughout.
    b = P.block("e-deck2", 16, fpb=FPB1)
    b.line("lead", with_inst(octave(DECK, 1), "r01_celesta"))
    b.line("pluckR2", with_inst(ans, "r01_flute"))
    b.line("pluckL1", _harp(DECK_PROG, key="harp2"))
    b.line("bass", bass_pattern(DECK_PROG, 37, ("R", "-", "5", "-"), 1, inst="r01_bass"))
    for role, ln in zip(("padL1", "padL2", "padL3"), pad):
        b.line(role, ln, inst="r01_pad")
    b.line("percR", drums("....x.......x...", 64), inst="r01_tick")
    b.dyn("lead", (0, 11), (12, 12), (16, 11)).dyn("pluckR2", (0, 9)).dyn("pluckL1", (0, 8)).dyn("bass", (0, 10))
    b.dyn(["padL1", "padL2", "padL3"], (0, 5), (12, 7), (16, 5)).dyn("percR", (0, 5))
    b.fcurve("sid8", (0, 0), (12, 60), (16, 0))
    b.tempo((15, 36))

    # Jingle Bells again, 16 bars: the celesta over the pad, the flute adds a low harmony in thirds below.
    b = P.block("e-jingle2", 16, fpb=FPB1)
    b.line("lead", with_inst(JB, "r01_celesta"))
    b.line("keysR2", with_inst(echo_line(JB, F(1, 2)), "r01_celecho"))
    b.line("keysR1", "Db5:64", inst="r01_room")
    b.line("pluckL1", _harp(JB_PROG))
    b.line("bass", bass_pattern(JB_PROG, 37, ("R", "-", "5", "-"), 1, inst="r01_bass"))
    pad = chorale(JB_PROG, 3, "F3", "Db4", key="pad", avoid=[JB])
    for role, ln in zip(("padL1", "padL2", "padL3"), pad):
        b.line(role, ln, inst="r01_pad")
    b.line("percR", drums("....x.......x...", 64), inst="r01_tick")
    b.dyn("pluckL1", (0, 8)).dyn("bass", (0, 10), (16, 10)).dyn(["padL1", "padL2", "padL3"], (0, 5), (12, 7), (16, 5))
    b.dyn("keysR1", (0, 2)).dyn("percR", (0, 6), (14, 6), (16, 4))
    b.fcurve("sid8", (0, 0), (12, 80), (16, 0))

    # Coda, 8 bars: the pad and harp slow down; the celesta plays "jingle all the way" once more; E-flat sus.
    b = P.block("e-coda", 8, fpb=FPB1)
    b.line("lead", place(32, (0, "F5:1 F5:1 F5:2 F5:1 F5:1 F5:2"), (8, "F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4"),
                         (20, "Ab5:1 Gb5:1 Eb5:1 Db5:1 Eb5:6")), inst="r01_celesta")
    b.line("pluckL1", _harp(CODA_PROG))
    b.line("bass", bass_pattern(CODA_PROG, 37, ("R", "-", "-", "-"), 1, inst="r01_bass"))
    pad = chorale(CODA_PROG, 3, "F3", "Db4", key="pad")
    for role, ln in zip(("padL1", "padL2", "padL3"), pad):
        b.line(role, ln, inst="r01_pad")
    b.dyn("pluckL1", (0, 8), (8, 5)).dyn("bass", (0, 9), (8, 7)).dyn(["padL1", "padL2", "padL3"], (0, 6), (8, 4))
    b.fcurve("sid8", (0, 0), (8, -120))
    b.tempo((5, 36), (6, 40), (7, 44))

    # Half a bar of silence: the region's held voices are released before Region 2 (and before a loop of Region 1
    # built alone).
    P.block("e-rest", 1, meter="2/4", fpb=FPB1)
