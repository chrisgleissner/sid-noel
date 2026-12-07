"""Region 10: Return. Silent Night in 6/8, D-flat, and a music-box goodnight (release 1.0.2).

Character: peace, warmth, intimacy; the sophistication is in the harmony and the voice leading, not in the volume.
Gruber's tune stays in its own rhythm (6/8, dotted quarter = 50, 40 frames per beat) and is never decorated.

Form and development (docs/reviews/reference-1.0.2.md has the full description):
- Intro, 4 bars: a harp that is one SID voice: one gate per chord, the wavetable breaks the chord from its bass
  upwards in eighths and the voice's filter closes over the bar (a plucked string). Right side.
- Verse 1: the plainest dress. A singing pulse voice (left) over the harp (right); one held inner voice (left)
  moves by step. Harmony I - V7 - IV with added sixths and ninths.
- Verse 2: the tune crosses to the right on a SID brass whose filter swells on every note; a cello line answers it
  on the left in contrary motion; the bass walks down by step (Db C Bb Ab Gb) under inversions, passing chords and
  two secondary dominants (Bb7/D to E-flat minor, F7/A to B-flat minor).
- Verse 3: the emotional peak, still quiet. The tune sinks to the tenor (left), a descant floats two octaves
  above it (right) and rises to the high D-flat at "sleep in heavenly peace"; the harmony borrows (Abm7 - Db7b9 as
  ii-V of IV, Gbm6 over the tonic pedal) and a two-frame chord shimmer on the right glows under the last line.
  Socket SID 9 (optional) adds a falling-fourth bell figure in the phrase rests.
- Verse 4: back to simplicity: the voice and the harp, then "sleep in heavenly peace" once more, slower, with the
  descant's last high D-flat. Tempo rubato at the phrase ends (Block.tempo), never random.
- Goodnight: a music box plays the falling scale of Joy to the World; the right side answers a bar later in the
  lower octave; the last D-flat chord dies away and a short silence releases every voice before Region 1.

Stereo: the tune changes side by verse (L, R, L, L), its counterpoint is always on the other side, the harp
changes side when the tune does. Samples: none (this carol stays SID-only; see the brief's rules).
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, augment, counter_line  # noqa: F401
from instruments import inst, pwm, fenv, vib, strike
from idiom import harp, walking, chord_arp, tag

FPB10 = 40
M = "6/8"

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in D-flat.

# Silent Night (Franz Gruber, 1818), written in 3/4 values and halved to 6/8 (eighth = half a beat).
SN_34 = ("Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 C5:3 Db5:2 Db5:1 Ab4:3 "
         "Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 "
         "Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 Gb5:1.5 Eb5:0.5 C5:1 Db5:3 F5:3 Db5:1.5 Ab4:0.5 F4:1 "
         "Ab4:1.5 Gb4:0.5 Eb4:1 Db4:6")
SN = augment(SN_34, F(1, 2))                       # 36 beats = 12 bars of 6/8
LAST = "Db5:0.75 Ab4:0.25 F4:0.5 Ab4:0.75 Gb4:0.25 Eb4:0.5 Db4:3"      # "sleep in heavenly peace", 2 bars

# Verse 1: plain, with added sixths and ninths.
PROG1 = ("Dbadd9:3 Db6:3 Ab7sus4:1.5 Ab7:1.5 Db:3 Gbmaj7:3 Db/F:3 Gb6:3 Db:3 "
         "Ab7sus4:1.5 Ab7:1.5 Db:1.5 Bbm7:1.5 Db/Ab:1.5 Ab7:1.5 Dbadd9:3")
# Verse 2: the bass walks down by step under inversions; Bb7/D and F7/A are secondary dominants.
PROG2 = ("Db:1.5 Db/C:1.5 Bbm7:1.5 Bbm7/Ab:1.5 Gbmaj7:1.5 Ab7:1.5 Db/F:1.5 Bb7/D:1.5 Ebm7:3 "
         "Db/Ab:1.5 F7/A:1.5 Bbm7:1.5 Bbm7/Ab:1.5 Gbmaj9:1.5 Db/F:1.5 Ebm9:1.5 Ab13:1.5 "
         "Dbmaj7:1.5 Bbm7:1.5 Gbmaj7:1.5 Ab7sus4:0.75 Ab7:0.75 Dbadd9:3")
# Verse 3: ii-V of IV (Abm7 Db7b9), V/V (Eb7/G), the minor iv over the tonic pedal at the end.
PROG3 = ("Db69:3 Gbmaj7/Db:1.5 Db:1.5 Fm7:1.5 Ab7/C:1.5 Dbmaj7:1.5 Db7:1.5 Gbmaj7:1.5 Ebm7:1.5 "
         "Abm7:1.5 Db7b9:1.5 Gbmaj9:1.5 Eb7/G:1.5 Ab9sus4:1.5 Db/F:1.5 Gbmaj7:1.5 Ab7sus4:0.75 Ab7:0.75 "
         "Dbmaj9/F:1.5 Bbm9:1.5 Gbmaj7:1.5 Ab9sus4:0.75 Ab7:0.75 Db:1.5 Gbm6/Db:1.5")
# Verse 4 and its tag (two more bars: "sleep in heavenly peace" again).
PROG4 = PROG1
TAG_PROG = "Bbm7:1.5 Ebm9:1.5 Gbm6/Db:1.5 Db:1.5"

# The descant of verse 3, written against the tenor tune and PROG3 (two octaves above it).
DESCANT = ("r:1.5 F5:1.5 Gb5:1.5 F5:1.5 Ab5:1.5 Gb5:1.5 F5:1.5 Cb5:1.5 Bb4:1.5 Db5:1.5 Eb5:1.5 D5:1.5 "
           "Db5:3 Db5:1.5 F5:1.5 Bb5:1.5 Ab5:1.5 Ab5:1.5 Db6:1.5 Db6:1.5 Bb5:0.75 C6:0.75 Db6:3")
# Socket SID 9 (optional): a bell's falling fourth in the rests of the tenor tune (bars 1, 2, 6 and 8 of verse 3).
BELLS9 = place(36, (1.5, "Db6:1.5"), (4.5, "Ab5:1.5"), (16.5, "Ab5:0.75 F5:0.75"), (22.5, "Ab5:0.75 Eb5:0.75"))

# Joy to the World (Handel arr. Lowell Mason, 1839): its first phrase, the falling scale, in 6/8 values.
JOY = "Db5:1.5 C5:1 Bb4:0.5 Ab4:1.5 r:1.5 Gb4:1 F4:0.5 Eb4:1.5 Db4:3"                      # 12 beats
JOY_PROG = "Db:3 Gb/Db:1.5 Db:1.5 Gbmaj7:1.5 Ab7sus4:1.5 Db:3"
INTRO = "Db69:3 Gbmaj7/Db:3 Db69:3 Ab9sus4:3"

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # The harp: one pulse gate per chord, broken by the arpeggio table; the filter closes over the bar.
    "r10_harp": inst("pulse", [0, 10, 5, 10], pw=0.5, filt=fenv("1200Hz", 5, "lowpass", (-4, 100))),
    # Verse 2's harp on the left: a triangle, softer than the pulse harp, so the brass tune stays in front.
    "r10_harp2": inst("triangle", [0, 10, 5, 10], filt=fenv("1400Hz", 2, "lowpass")),
    # The singing voice: a triangle frame softens the onset, then a pulse whose width breathes; vibrato only once
    # the note has settled.
    "r10_voice": inst("pulse", [4, 6, 12, 9], pulse=pwm(0.40, 0.50, 160, start=0.46),
                      table=[{"wave": "tri", "frames": 2}, {"wave": "pulse"}], vibrato=vib(0.07, 4.6, 36, 40),
                      filt=fenv("2200Hz", 2, "lowpass")),
    # A held inner voice on the SID 1 filter: a wide pulse, slow swell.
    "r10_breath": inst("pulse", [7, 6, 11, 10], pulse=pwm(0.44, 0.50, 220), filt=fenv("800Hz", 3, "lowpass")),
    # SID brass for verse 2: a sawtooth whose filter swells open on each note and settles.
    "r10_horn": inst("sawtooth", [5, 7, 10, 9], filt=fenv("520Hz", 4, "lowpass", (14, 30), (-2, 90)),
                     vibrato=vib(0.07, 4.8, 38, 40)),
    # Cello line: a triangle (it must stay under the tune), long attack, late vibrato.
    "r10_cello": inst("triangle", [6, 6, 12, 9], vibrato=vib(0.08, 4.4, 40, 50)),
    # Tenor tune in verse 3: a warm wide pulse with a triangle onset.
    "r10_tenor": inst("pulse", [4, 6, 12, 9], pulse=pwm(0.45, 0.50, 200, start=0.48),
                      table=[{"wave": "tri", "frames": 3}, {"wave": "pulse"}], vibrato=vib(0.06, 4.4, 40, 50)),
    # Bass: a soft triangle through the SID 4 or SID 7 low-pass, phase reset by the test bit.
    "r10_bass": inst("triangle", [2, 9, 8, 9], filt=fenv("500Hz", 2, "lowpass"), hr=("test", 2)),
    # Descant: a triangle with a slow, late vibrato.
    "r10_flute": inst("triangle", [5, 6, 12, 9], vibrato=vib(0.06, 4.8, 40, 50)),
    # The stars: a two-frame chord shimmer through the SID 8 low-pass, very soft.
    "r10_stars": inst("pulse", [9, 6, 9, 10], pw=0.5, filt=fenv("1100Hz", 5, "lowpass")),
    # Optional bell on socket SID 9: a triangle with an octave strike.
    "r10_bell": inst("triangle", [0, 9, 0, 9], table=strike("tri", 12, 1)),
    # Music box for the goodnight.
    "r10_box": inst("triangle", [0, 9, 0, 9], table=strike("tri", 12, 1)),
})


def _harp(prog, key, ins="r10_harp", lo="Ab3", hi="F4"):
    return harp(prog, F(1, 2), FPB10, lo=lo, hi=hi, key=key, inst=ins)


def _inner(prog, key, against, lo="F3", hi="Db4"):
    """One held inner voice, voice-led (the middle of a three-voice voicing), avoiding semitones against `against`."""
    from kit import inner_voices
    return inner_voices(prog, 3, lo, hi, against=against, key=key)[1]


def build():
    # Intro, 4 bars: the harp alone (right), a soft breath enters on the left.
    b = P.block("r-intro", 4, meter=M, fpb=FPB10)
    b.line("keysR1", _harp(INTRO, "harpR"))
    b.line("keysL1", place(12, (6, "Ab3:6")), inst="r10_breath")
    b.dyn("keysR1", (0, 7), (4, 8)).dyn("keysL1", (2, 4), (4, 5))
    b.tempo((3, 44))

    # Verse 1: the voice (left), the harp (right), a held inner voice (left).
    b = P.block("r-silent1", 12, meter=M, fpb=FPB10)
    b.line("wind", with_inst(SN, "r10_voice"))
    b.line("keysR1", _harp(PROG1, "harpR"))
    b.line("keysL1", tag(_inner(PROG1, "in1", [SN]), "r10_breath"))
    b.dyn("wind", (0, 9), (3, 11), (4, 10), (8, 10), (10, 12), (12, 10))
    b.dyn("keysR1", (0, 8), (12, 8)).dyn("keysL1", (0, 4), (8, 5), (12, 4))
    b.tempo((3, 44), (7, 44), (11, 48))

    # Verse 2: the brass (right) sings; the cello (left) answers in contrary motion; the harp crosses to the left;
    # the bass (right) walks down by step.
    b = P.block("r-silent2", 12, meter=M, fpb=FPB10)
    b.line("brass", with_inst(SN, "r10_horn"))
    b.line("keysL1", _harp(PROG2, "harpL", ins="r10_harp2"))
    bass = walking(PROG2, 37, inst="r10_bass", approach=False, unit=F(3, 2), pattern=("R",))
    b.line("pluckR2", bass)
    cello = counter_line(PROG2, "F3", "Db4", against=[SN, bass], rhythm=[[F(3, 2)], [F(1), F(1, 2)]], start="Ab3",
                         inst="r10_cello")
    b.line("lead2", place(36, (3, _span(cello, 3, 36))))
    b.dyn("brass", (0, 12), (3, 14), (4, 13), (9, 15), (12, 13))
    b.dyn("keysL1", (0, 8)).dyn("pluckR2", (0, 8), (12, 9)).dyn("lead2", (1, 7), (6, 9), (9, 10), (12, 8))
    b.tempo((3, 44), (7, 44), (11, 48))

    # Verse 3: tenor tune (left), descant (right), harp (right), bass (left), the shimmer from "sleep" (right),
    # optional bells on socket SID 9.
    b = P.block("r-silent-box", 12, meter=M, fpb=FPB10)
    low = octave(SN, -1)
    b.line("lead", with_inst(low, "r10_tenor"))
    b.line("vib", tag(DESCANT, "r10_flute"))
    b.line("keysR1", _harp(PROG3, "harpR3", lo="Db4", hi="Bb4"))
    b.line("bass", walking(PROG3, 37, inst="r10_bass", approach=False, unit=F(3, 2), pattern=("R",)))
    stars = chord_arp(_span_prog(PROG3, 24), "Ab4", "F5", n=3, speed=2, key="stars", inst="r10_stars")
    b.line("padL1", place(36, (24, stars)))
    b.line("padR1", tag(BELLS9, "r10_bell"))
    b.dyn("lead", (0, 11), (4, 12), (8, 11), (10, 13), (12, 11)).dyn("vib", (0, 7), (8, 9), (11, 11), (12, 9))
    b.dyn("keysR1", (0, 7)).dyn("bass", (0, 8)).dyn("padL1", (8, 3), (10, 6), (12, 4)).dyn("padR1", (0, 6))
    b.tempo((3, 44), (7, 44), (9, 44), (10, 48), (11, 48))

    # Verse 4 and the tag: the voice and the harp; "sleep in heavenly peace" twice, the second time slower.
    b = P.block("r-silent3", 14, meter=M, fpb=FPB10)
    tune = SN + " " + LAST
    prog = PROG4 + " " + TAG_PROG
    b.line("wind", with_inst(tune, "r10_voice"))
    b.line("keysR1", _harp(prog, "harpR4"))
    b.line("keysL1", tag(_inner(prog, "in4", [tune]), "r10_breath"))
    b.line("pluckR2", place(42, (24, walking(_span_prog(prog, 24), 37, inst="r10_bass", approach=False,
                                             unit=F(3, 2), pattern=("R",)))))
    b.line("vib", place(42, (36, "Ab5:1.5 Gb5:1.5 F5:3")), inst="r10_flute")
    b.dyn("wind", (0, 9), (4, 10), (8, 10), (10, 12), (12, 10), (14, 9)).dyn("keysR1", (0, 8), (14, 7))
    b.dyn("keysL1", (0, 4), (14, 3)).dyn("pluckR2", (8, 7)).dyn("vib", (12, 7))
    b.tempo((3, 44), (7, 44), (11, 44), (12, 48), (13, 52))

    # Goodnight, 6 bars: the music box plays the falling scale of Joy to the World (left); the right answers a bar
    # later in the lower octave; the last D-flat chord dies away.
    b = P.block("r-goodnight", 6, meter=M, fpb=FPB10)
    b.line("lead2", place(18, (0, JOY)), inst="r10_box")
    b.line("vib", place(18, (3, octave("Db5:1.5 C5:1 Bb4:0.5 Ab4:1.5", -1)), (9, "Ab4:1.5 F4:1.5 Db4:6")),
           inst="r10_flute")
    b.line("keysR1", _harp(JOY_PROG + " Db69:6", "harpR5"))
    b.line("padL1", place(18, (12, chord_arp("Db69:6", "Ab4", "F5", n=3, speed=2, key="stars", inst="r10_stars"))))
    b.dyn("lead2", (0, 9)).dyn("vib", (0, 7), (6, 6)).dyn("keysR1", (0, 7), (6, 5)).dyn("padL1", (4, 5), (6, 3))
    b.tempo((2, 44), (3, 48), (4, 52))

    # Half a bar of silence: every voice is released before the cycle starts again.
    P.block("r-rest", 1, meter="2/4", fpb=16)


# ---------------------------------------------------------------------------------------------------------------------
# Local helpers

def _span(line, a, e):
    """The part of a line between beats a and e (notes crossing the edges are shortened)."""
    out, pos = [], F(0)
    a, e = F(a), F(e)
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        s0, s1 = pos, pos + F(d)
        pos = s1
        lo, hi = max(s0, a), min(s1, e)
        if hi > lo:
            out.append(f"{'r' if s0 < a else n}:{hi - lo}")
    return " ".join(out)


def _span_prog(prog, a):
    """The chords of a progression from beat a to its end."""
    return _span(prog, a, sum(F(t.rsplit(":", 1)[1]) for t in prog.split()))
