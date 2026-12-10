"""Region 10: Return. Silent Night in 6/8, D-flat, then Joy to the World in 2/4, and a music-box goodnight
(release 1.0.2).

Character: peace, warmth, intimacy; the sophistication is in the harmony and the voice leading, not in the volume.
Gruber's tune stays in its own rhythm (6/8, dotted quarter = 50, 40 frames per beat) and is never decorated.

Form and development (docs/reviews/reference-1.0.2.md has the full description):
- Intro, 4 bars: a harp whose every string is plucked (a new gate per eighth, the square's filter closing after each
  pluck), its chord broken from the bass upwards. Right side.
- Verse 1: the plainest dress. A singing pulse voice (left) that thins slowly on held notes and sings its dotted turns
  legato ("Si-i-lent"), over the harp (right); one held inner voice (left) moves by step. Harmony I - V7 - IV with
  added sixths and ninths.
- Verse 2: the tune crosses to the right on a pulse through a resonant low-pass that opens over the phrase without
  restarting on each note; a cello line answers on the left in contrary motion; the bass walks down by step (Db C Bb
  Ab Gb) under inversions, passing chords and two secondary dominants (Bb7/D to E-flat minor, F7/A to B-flat minor).
- Verse 3: the emotional peak, still quiet. The tune sinks to the tenor (left), the harp plays below it (right), a
  descant floats two octaves above it four levels under the tune and rises to the high D-flat at "sleep in heavenly
  peace"; the harmony borrows (Abm7 - Db7b9 as ii-V of IV, Gbm6 over the tonic pedal) and a one-frame chord through a
  high-pass (only its glitter) glows under the last line. Socket SID 9 (optional) adds a bell figure in the rests.
- Verse 4: voice and harp again, but verse 2's cello returns for the second half and the verse closes on verse 3's
  Gbm6 over the tonic; then "sleep in heavenly peace" once more, slower, with the descant's last high D-flat. Tempo
  rubato at the phrase ends (Block.tempo), never random.
- Joy to the World (Handel, arranged by Lowell Mason), 2/4 at 83 BPM (36 frames per beat), D-flat: restrained but
  unmistakable optimism after the lullaby; hymn harmony, no climax. Two bells open it (a real glockenspiel on the
  first beat, a one-frame shining chord through SID 8's low-pass). Verse 1: a reed pipe (left, SID 2) whose low-pass
  opens on each note sings the tune over a plucked bass walking in quarters and a guitar's after-beats (right).
  Verse 2: a flugelhorn (right, SID 6: a sawtooth whose low-pass opens from 1 kHz into the note) takes the tune; a glass bell
  (left) answers the falling scale a bar later an octave up; at "and heaven and nature sing" the cello imitates the
  repeated-note figure a beat ahead and a third below (after Mason), two soft inner horns fill the hymn harmony;
  the last line broadens into the goodnight.
- Goodnight: a music box (a two-octave pulse tine, then the triangle) plays the falling scale of Joy to the World; the
  right side answers a bar later in the lower octave; the last D-flat chord dies away and a short silence releases
  every voice before Region 1.

Stereo: the tune changes side by verse (L, R, L, L), its counterpoint is always on the other side, the harp
changes side when the tune does. Samples: none in Silent Night; one real glockenspiel note opens Joy to the World.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, augment, counter_line  # noqa: F401
from instruments import inst, pwm, pw_sweep, fenv, vib, strike
from idiom import HARP_SHAPES, walking, chord_arp, tag, slur
from kit import voiced, bass_of, name, held_arp

FPB10 = 40
FPB_JOY = 36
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
# Verse 4 keeps verse 1's harmony but closes on the minor plagal colour of verse 3 (Gbm6 over the tonic pedal).
PROG4 = PROG1.replace("Ab7:1.5 Dbadd9:3", "Ab7:1.5 Gbm6/Db:1.5 Dbadd9:1.5")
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

# Joy to the World, the whole tune in 2/4 (19 bars, 38 beats), D-flat.
JOY_TUNE = ("Db5:1 C5:0.75 Bb4:0.25 Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1.5 Ab4:0.5 Bb4:1.5 Bb4:0.5 C5:1.5 C5:0.5 "
            "Db5:1.5 Db5:0.5 Db5:0.5 C5:0.5 Bb4:0.5 Ab4:0.5 Ab4:0.75 Gb4:0.25 F4:0.5 Db5:0.5 Db5:0.5 C5:0.5 Bb4:0.5 "
            "Ab4:0.5 Ab4:0.75 Gb4:0.25 F4:0.5 F4:0.5 F4:0.5 F4:0.5 F4:0.5 F4:0.25 Gb4:0.25 Ab4:1.5 Gb4:0.25 F4:0.25 "
            "Eb4:0.5 Eb4:0.5 Eb4:0.5 Eb4:0.25 F4:0.25 Gb4:1.5 F4:0.25 Eb4:0.25 F4:0.5 Db5:1 Bb4:0.5 "
            "Ab4:0.75 Gb4:0.25 F4:0.5 Gb4:0.5 F4:1 Eb4:1 Db4:2")
# Hymn harmony, one chord per bar mostly (the passing eighths stay passing).
JOY_TPROG = ("Db:2 Db:1.5 Gb/Db:0.5 Db/F:1 Ab7:1 Db:2 Gb:2 Ab:2 Db:2 Db:1 Gb:0.5 Db/F:0.5 Db:2 Db:1 Gb:0.5 Db/F:0.5 "
             "Db:2 Db:2 Db/F:2 Ab7:2 Ab7:2 Db:0.5 Gb:1.5 Db/Ab:1.5 Ab7:0.5 Db/Ab:1 Ab7:1 Db:2")
# Verse 2: "and heaven and nature sing" (bars 12-15) imitated by the cello a beat ahead, a third below; rests elsewhere.
JOY_CELLO = place(38, (21, "Db4:0.5 Db4:0.5 Db4:0.25 Eb4:0.25 F4:1.5 Eb4:0.25 Db4:0.25 "
                           "C4:0.5 C4:0.5 C4:0.25 Db4:0.25 Eb4:1.5 Db4:0.25 C4:0.25 Db4:2"))
# Verse 2: the glass bell answers the falling scale a bar later, an octave up (bars 2-5), and once more at the end.
JOY_BELL = place(38, (2, "Db6:1 C6:0.75 Bb5:0.25 Ab5:1.5 Gb5:0.5 F5:1 Eb5:1 Db5:2"), (32, "Db6:1 Bb5:1 Ab5:2"))

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # The harp: every string plucked (a new gate per note, eighths), a square whose filter closes after each
    # pluck, so every note of the broken chord is struck and dies away.
    "r10_harp": inst("pulse", [0, 9, 3, 10], pw=0.5, filt=fenv("1300Hz", 5, "lowpass", (-8, 30))),
    # Verse 2's and verse 3's harp: a plucked triangle, softer, so the tune stays in front.
    "r10_harp2": inst("triangle", [0, 9, 3, 10], filt=fenv("1400Hz", 2, "lowpass")),
    # The singing voice: a triangle onset, then a pulse that slowly narrows as the note is held (the tone thins like
    # a held breath); vibrato only once the note has settled; slurred groups are sung legato.
    "r10_voice": inst("pulse", [4, 6, 12, 9], pulse=pw_sweep(0.50, 0.36, 150),
                      table=[{"wave": "tri", "frames": 2}, {"wave": "pulse"}], vibrato=vib(0.07, 4.6, 36, 40),
                      filt=fenv("2200Hz", 2, "lowpass")),
    # A held inner voice on the SID 1 filter: a wide pulse, slow swell.
    "r10_breath": inst("pulse", [7, 6, 11, 10], pulse=pwm(0.44, 0.50, 220), filt=fenv("800Hz", 3, "lowpass")),
    # Verse 2's tune (SID 6 filter): a pulse through a resonant low-pass that opens slowly and is not restarted by
    # the next note (reset off), so a phrase opens as one breath; slurs are legato.
    "r10_horn": inst("pulse", [5, 7, 10, 9], pw=0.32,
                     filt=fenv("520Hz", 6, "lowpass", (5, 40), (-1, 160), reset=False),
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
    # The stars: a one-frame chord through the SID 8 high-pass, very soft: only the glitter of the chord remains.
    "r10_stars": inst("pulse", [9, 6, 9, 10], pw=0.5, filt=fenv("1800Hz", 6, "highpass")),
    # The goodnight's last chord: the same glitter through a low-pass that closes, so SID 8 also ends the cycle in
    # low-pass, as Region 1 (and a region render's lead-in) expects to find it.
    "r10_stars_end": inst("pulse", [9, 6, 9, 10], pw=0.5, filt=fenv("1600Hz", 5, "lowpass", (-3, 60))),
    # Optional bell on socket SID 9: a triangle struck with its fifth for two frames.
    "r10_bell": inst("triangle", [0, 9, 0, 9], table=[{"wave": "tri", "note": "+7", "frames": 2},
                                                      {"wave": "tri", "note": "+0"}]),
    # --- Joy to the World ---
    # Reed pipe (left, SID 2 filter on channel 3): a pulse whose low-pass opens on each note, late vibrato.
    "r10_jpipe": inst("pulse", [3, 6, 11, 7], pulse=pw_sweep(0.50, 0.40, 40),
                      filt=fenv("900Hz", 4, "lowpass", (8, 12), (-1, 60)), vibrato=vib(0.06, 5.4, 26, 24)),
    # Flugelhorn (right, SID 6 filter on channel 3): a sawtooth whose low-pass swells into the note.
    "r10_jhorn": inst("sawtooth", [4, 6, 11, 8], filt=fenv("1000Hz", 3, "lowpass", (5, 16), (1, 60)),
                      vibrato=vib(0.07, 5.0, 28, 26)),
    # Plucked bass (SID 4 filter): walking quarters.
    "r10_jbass": inst("triangle", [0, 7, 4, 7], filt=fenv("650Hz", 2, "lowpass"), hr=("test", 2)),
    # Guitar after-beats (right, SID 5 filter): a square strum under a closing low-pass.
    "r10_jguitar": inst("pulse", [0, 6, 2, 6], pw=0.5, filt=fenv("1600Hz", 3, "lowpass", (-6, 30))),
    # Glass bell (left, SID 3 voice 3, unfiltered): a one-frame pulse an octave up, then a triangle that rings.
    "r10_jbell": inst("triangle", [0, 9, 2, 9], table=[{"wave": "pulse", "note": "+12", "frames": 1},
                                                      {"wave": "tri", "note": "+0"}]),
    # The shine (SID 8 filter owner): the chord as a one-frame arpeggio through a soft low-pass.
    "r10_jshine": inst("pulse", [6, 6, 9, 9], pw=0.5, filt=fenv("2000Hz", 3, "lowpass")),
    # Inner horns (SID 8 voices 2 and 3, under the shine's low-pass): wide soft squares.
    "r10_jinner": inst("pulse", [6, 6, 11, 9], pulse=pwm(0.44, 0.50, 160, start=0.48)),
    # Music box for the goodnight: a two-octave pulse tine for one frame, then the triangle.
    "r10_box": inst("triangle", [0, 9, 0, 9], table=[{"wave": "pulse", "note": "+24", "frames": 1},
                                                     {"wave": "tri", "note": "+0"}]),
})


def _harp(prog, key, ins="r10_harp", lo="Ab3", hi="F4", bass=True):
    """The harp, every string plucked: per chord its bass an octave below the voicing (with `bass`), then the chord
    broken upwards and back in eighths, each a separate note (a new gate, so every tone gets its pluck)."""
    out = []
    for sym, beats, notes in voiced(prog, 3, lo, hi, key=key):
        if notes is None:
            out.append(f"r:{beats}")
            continue
        k = int(F(beats) / F(1, 2))
        shape = HARP_SHAPES.get(k) or HARP_SHAPES[max(x for x in HARP_SHAPES if x <= k)]
        seq = [bass_of(sym, 36) + 12 * (i + 1) if i < 0 else notes[i % len(notes)] for i in shape]
        if not bass:
            seq = [notes[0] if m < notes[0] else m for m in seq]
        rem = F(beats) - F(1, 2) * (len(seq) - 1)
        out += [f"{name(m)}@{ins}:0.5" for m in seq[:-1]] + [f"{name(seq[-1])}@{ins}:{rem}"]
    return " ".join(out)


def sung(line):
    """Slur the dotted turns of the tune ("Si-i-lent", "ho-o-ly"): a 0.75 + 0.25 + 0.5 figure is sung legato."""
    toks = line.split()
    out, i = [], 0
    while i < len(toks):
        d = [t.rsplit(":", 1)[1] if ":" in t else None for t in toks[i:i + 3]]
        if d == ["0.75", "0.25", "0.5"]:
            out += ["("] + toks[i:i + 3] + [")"]
            i += 3
        else:
            out.append(toks[i])
            i += 1
    return " ".join(out)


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
    b.line("wind", slur(sung(SN), "r10_voice"))
    b.line("keysR1", _harp(PROG1, "harpR"))
    b.line("keysL1", tag(_inner(PROG1, "in1", [SN]), "r10_breath"))
    b.dyn("wind", (0, 9), (3, 11), (4, 10), (8, 10), (10, 12), (12, 10))
    b.dyn("keysR1", (0, 8), (12, 8)).dyn("keysL1", (0, 4), (8, 5), (12, 4))
    b.tempo((3, 44), (7, 44), (11, 48))

    # Verse 2: the brass (right) sings; the cello (left) answers in contrary motion; the harp crosses to the left;
    # the bass (right) walks down by step.
    b = P.block("r-silent2", 12, meter=M, fpb=FPB10)
    b.line("brass", slur(sung(SN), "r10_horn"))
    b.line("keysL1", _harp(PROG2, "harpL", ins="r10_harp2"))
    bass = walking(PROG2, 37, inst="r10_bass", approach=False, unit=F(3, 2), pattern=("R",))
    b.line("pluckR2", bass)
    cello = counter_line(PROG2, "F3", "Db4", against=[SN, bass], rhythm=[[F(3, 2)], [F(1), F(1, 2)]], start="Ab3",
                         inst="r10_cello")
    b.line("lead2", place(36, (3, _span(cello, 3, 36))))
    b.dyn("brass", (0, 10), (3, 12), (4, 11), (9, 12), (12, 11))
    b.dyn("keysL1", (0, 8)).dyn("pluckR2", (0, 8), (12, 9)).dyn("lead2", (1, 7), (6, 9), (9, 10), (12, 8))
    b.tempo((3, 44), (7, 44), (11, 48))

    # Verse 3: tenor tune (left), descant (right), harp below the tenor (right), bass (right), the glitter from "sleep" (right),
    # optional bells on socket SID 9.
    b = P.block("r-silent-box", 12, meter=M, fpb=FPB10)
    low = octave(SN, -1)
    b.line("lead", slur(sung(low), "r10_tenor"))
    b.line("vib", tag(DESCANT, "r10_flute"))
    b.line("keysR1", _harp(PROG3, "harpR3", ins="r10_harp2", lo="Gb2", hi="Eb3", bass=False))   # below the tenor
    b.line("pluckR2", walking(PROG3, 37, inst="r10_bass", approach=False, unit=F(3, 2), pattern=("R",)))
    stars = chord_arp(_span_prog(PROG3, 24), "Ab4", "F5", n=3, speed=1, key="stars", inst="r10_stars")
    b.line("padL1", place(36, (24, stars)))
    b.line("padR1", tag(BELLS9, "r10_bell"))
    b.dyn("lead", (0, 10), (4, 11), (8, 10), (10, 12), (12, 10)).dyn("vib", (0, 6), (8, 7), (11, 8), (12, 7))
    b.dyn("keysR1", (0, 9)).dyn("pluckR2", (0, 9)).dyn("padL1", (8, 3), (10, 6), (12, 4)).dyn("padR1", (0, 6))
    b.tempo((3, 44), (7, 44), (9, 44), (10, 48), (11, 48))

    # Verse 4 and the tag: the voice and the harp; "sleep in heavenly peace" twice, the second time slower.
    b = P.block("r-silent3", 14, meter=M, fpb=FPB10)
    tune = SN + " " + LAST
    prog = PROG4 + " " + TAG_PROG
    b.line("wind", slur(sung(tune), "r10_voice"))
    b.line("keysR1", _harp(prog, "harpR4"))
    # the cello of verse 2 returns for the second half, in contrary motion again, quieter
    cello4 = counter_line(PROG4, "F3", "Db4", against=[SN], rhythm=[[F(3, 2)], [F(1), F(1, 2)]], start="Ab3",
                          inst="r10_cello")
    b.line("lead2", place(42, (18, _span(cello4, 18, 36))))
    b.dyn("lead2", (6, 6), (10, 8), (12, 6))
    b.line("keysL1", tag(_inner(prog, "in4", [tune]), "r10_breath"))
    b.line("pluckR2", place(42, (24, walking(_span_prog(prog, 24), 37, inst="r10_bass", approach=False,
                                             unit=F(3, 2), pattern=("R",)))))
    b.line("vib", place(42, (36, "Ab5:1.5 Gb5:1.5 F5:3")), inst="r10_flute")
    b.dyn("wind", (0, 9), (4, 10), (8, 10), (10, 12), (12, 10), (14, 9)).dyn("keysR1", (0, 8), (14, 7))
    b.dyn("keysL1", (0, 4), (14, 3)).dyn("pluckR2", (8, 7)).dyn("vib", (12, 7))
    b.tempo((3, 44), (7, 44), (11, 44), (12, 48), (13, 52))

    _joy()

    # Goodnight, 6 bars: the music box plays the falling scale of Joy to the World (left); the right answers a bar
    # later in the lower octave; the last D-flat chord dies away.
    b = P.block("r-goodnight", 6, meter=M, fpb=FPB10)
    b.line("lead2", place(18, (0, JOY)), inst="r10_box")
    b.line("vib", place(18, (3, octave("Db5:1.5 C5:1 Bb4:0.5 Ab4:1.5", -1)), (9, "Ab4:1.5 F4:1.5 Db4:6")),
           inst="r10_flute")
    b.line("keysR1", _harp(JOY_PROG + " Db69:6", "harpR5"))
    b.line("padL1", place(18, (12, chord_arp("Db69:6", "Ab4", "F5", n=3, speed=1, key="stars", inst="r10_stars_end"))))
    b.dyn("lead2", (0, 9)).dyn("vib", (0, 7), (6, 6)).dyn("keysR1", (0, 7), (6, 5)).dyn("padL1", (4, 5), (6, 3))
    b.tempo((2, 44), (3, 48), (4, 52))

    # Half a bar of silence: every voice is released before the cycle starts again.
    P.block("r-rest", 1, meter="2/4", fpb=16)


def _joy():
    """Joy to the World: a 1-bar opening, two verses (the second with its last line broadened)."""
    from trad import afterbeats, bass_pattern
    from kit import inner_voices
    b = P.block("r-joy-in", 1, meter="2/4", fpb=FPB_JOY)
    b.line("padL1", held_arp(["Db5", "F5", "Ab5"], 2, speed=1, inst="r10_jshine"))
    b.line("bass", "r:1 Ab2:1", inst="r10_jbass")
    b.dyn("padL1", (0, 6)).dyn("bass", (0, 8))
    # SAMPLE HOOK: one real glockenspiel note (retuned to D-flat 6) opens the carol, over the shining chord alone.
    _sample(b, 0, "glock_c6", 30, note=85)

    for k in (1, 2):
        b = P.block(f"r-joy{k}", 19, meter="2/4", fpb=FPB_JOY)
        tune_role, tune_inst = ("wind", "r10_jpipe") if k == 1 else ("brass", "r10_jhorn")
        b.line(tune_role, JOY_TUNE, inst=tune_inst)
        b.line("bass", bass_pattern(JOY_TPROG, 37, ("R", "5"), 1, inst="r10_jbass"))
        av = sounding_per_chord(JOY_TPROG, [parse_line(JOY_TUNE)] + ([parse_line(JOY_CELLO)] if k == 2 else []))
        b.line("keysR1", afterbeats(JOY_TPROG, (F(1, 2), F(3, 2)), "Ab3", "F4", n=3, speed=2, length=F(1, 2),
                                    key=f"jg{k}", inst="r10_jguitar", bar=2, avoid=av))
        b.line("padL1", chord_arp(JOY_TPROG, "Ab4", "F5", n=3, speed=1, key="jshine", inst="r10_jshine", avoid=av))
        if k == 2:
            alto, tenor = inner_voices(JOY_TPROG, 2, "F3", "Db5", against=[JOY_TUNE, JOY_CELLO], key="jinner")
            b.line("padL2", with_inst(alto, "r10_jinner"))
            b.line("padL3", with_inst(tenor, "r10_jinner"))
            b.line("lead2", JOY_BELL, inst="r10_jbell")
            b.line("vib", JOY_CELLO, inst="r10_cello")
            b.dyn(["padL2", "padL3"], (0, 5), (10, 6), (19, 5)).dyn("lead2", (0, 7)).dyn("vib", (9, 8), (19, 8))
            b.tempo((16, FPB_JOY + 4), (17, FPB_JOY + 8), (18, FPB_JOY + 12))
        else:
            b.tempo((18, FPB_JOY + 4))
        b.dyn(tune_role, (0, 10), (9, 11), (13, 11), (19, 10))       # intimate: leaves headroom for Regions 7 and 9
        b.dyn("bass", (0, 8 + k)).dyn("keysR1", (0, 5 + k), (19, 5 + k)).dyn("padL1", (0, 3 + k), (19, 3))


def _sample(b, beat, name_, vol, note=None):
    """One sampler hit (optional enhancement; never a part)."""
    try:
        from digi import digi
    except ImportError:
        return
    digi(b, beat, name_, vol=vol, pan=8, note=note)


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
