"""Region 1: Embers. Jingle Bells (Pierpont, 1857) as a warm, happy sleigh ride, with Deck the Halls as its middle
dance (release 1.0.2, docs/briefs/release-1.0.2.md). D-flat major.

Character: warm, infectious happiness, a gentle swing. The tune is sung as everyone knows it; what changes from
verse to chorus to verse is the band around it.

Two arrangements share the same tune, harmony, counter-melodies and form (switch with JINGLE):
- "A", the swing band (chosen, reasons in docs/reviews/reference-1.0.2.md): 107 BPM (28 frames per beat), eighths
  swung 16 + 12 frames. A walking bass with chromatic approach notes and octave leaps, whose first note in each chord
  starts with one frame of noise (the kick lives on the bass voice, as in 1980s SID drivers); brushes on two and
  four; chord stabs on the off-beats as two-frame arpeggios; a resonant chord shimmer.
- "B", the chip-pop band: 125 BPM (24 frames per beat), straight eighths. An octave-bouncing pulse bass with a
  resonant filter that falls on every note; a kick and snare drum program on one voice and closed hi-hats on another;
  a sustained one-frame chord whose filter sweeps open over every chord; a running sixteenth arpeggio.

Form: intro (4 bars), verse 1, chorus 1, Deck the Halls (16 bars, its 1.0.1 dress, kept for now), verse 2,
chorus 2, tag and an E-flat suspended dominant that Region 2's A-flat resolves. How it develops:
- Verse 1: the tune (a pulse lead that breathes, with a one-frame noise onset), the band, and a xylophone on the
  left that answers in every bar where the tune holds a note. In every Jingle Bells block the tune is on the right and
  the bass, the chord shimmer and the answering lines are on the left, so the two sides talk to each other.
- Chorus 1: the tune becomes a bell-like lead with an octave strike; on the left a filtered sawtooth
  counter-melody answers the held notes and then moves in guide tones (Bb A Ab Gb F) under the second half; sleigh
  bells (SID noise, irregular, accented) join.
- Verse 2: reharmonised (Bb7 and the ii-V chain Ebm7-Ab7), the tune in a new voice (a sawtooth frame then a pulse),
  a descant on the left in long notes, and in the second half the left imitates the tune one bar later (a canon at
  the octave for four bars).
- Chorus 2: reharmonised with a falling bass (Db C Bb Ab, Gb Gbm6) and a counter-melody of its own; two chord
  arpeggios interlock across the sides at different speeds; the socket SIDs (optional) add glockenspiel answers
  (SID 9) and a high held line (SID 10).
- Tag: "jingle all the way" twice, the second time slower.

Samples (music/digi.py): only in chorus 2 and the tag, a few real sleigh-bell shakes at phrase starts; see SAMPLE
HOOK comments. The SID sleigh bells stay; the samples never carry a part.
"""
import os

from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, cut, place, octave, with_inst, split_at, transpose, counter_line  # noqa: F401
from instruments import inst, pwm, fenv, vib, strike, breath
from trad import bass_pattern, broken, drums, chorale
from idiom import swing, walking, stabs, chord_arp, tag

JINGLE = os.environ.get("SIDNOEL_JINGLE", "A")   # "A" swing band (chosen) or "B" chip-pop band
USE_SAMPLES = True           # sampler hits in chorus 2 and the tag (optional enhancement)

FPB_DECK = 32

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in D-flat, quarter note = 1 beat.

# Jingle Bells, verse ("Dashing through the snow"), 16 bars.
VERSE = ("Ab4:1 F5:1 Eb5:1 Db5:1 Ab4:3 Ab4:0.5 Ab4:0.5 Ab4:1 F5:1 Eb5:1 Db5:1 Bb4:4 "
         "Bb4:1 Gb5:1 F5:1 Eb5:1 C5:4 Ab5:1 Ab5:1 Gb5:1 Eb5:1 F5:4 "
         "Ab4:1 F5:1 Eb5:1 Db5:1 Ab4:4 Ab4:1 F5:1 Eb5:1 Db5:1 Bb4:3 Bb4:1 "
         "Bb4:1 Gb5:1 F5:1 Eb5:1 Ab5:1 Ab5:1 Ab5:1 Ab5:1 Bb5:1 Ab5:1 Gb5:1 Eb5:1 Db5:3 r:1")
# Jingle Bells, chorus, 16 bars.
CHORUS = ("F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4 "
          "Gb5:1 Gb5:1 Gb5:1.5 Gb5:0.5 Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 F5:1 Eb5:1 Eb5:1 F5:1 Eb5:2 Ab5:2 "
          "F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4 "
          "Gb5:1 Gb5:1 Gb5:1.5 Gb5:0.5 Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 Ab5:1 Ab5:1 Gb5:1 Eb5:1 Db5:4")
TAG_TUNE = "Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 Ab5:1 Ab5:1 Gb5:1 Eb5:1 Db5:4"                    # 3 bars

V_PROG1 = "Db:8 Gb:8 Ebm7/Gb:4 Ab7:8 Db:4 Db:8 Gb:8 Ebm7:4 Ab7:8 Db:4"
V_PROG2 = ("Db:4 Bbm7:4 Gbmaj7:4 Bb7:4 Ebm9:4 Ab13:4 Ab9:4 Db/F:2 Bb7:2 Ebm9:4 Ab7:4 Db/F:4 Gb:4 "
           "Ebm7:2 Ebm7/Db:2 Fm7:2 Bbm7:2 Ebm7:2 Ab7:2 Db:4")
C_PROG1 = ("Db:4 Db:4 Db:4 Db7:4 Gb:4 Db:4 Eb7:4 Ab7:4 Db:4 Db:4 Db:4 Db7:4 "
           "Gb:2 Gbm6:2 Db/Ab:2 Bb7:2 Ebm7:2 Ab7:2 Db:4")
C_PROG2 = ("Db:4 Db/C:4 Bbm7:4 Db/Ab:4 Gb:2 Gbm6:2 Db/F:2 Bb7:2 Ebm9:4 Ab7sus4:2 Ab7:2 "
           "Db:2 Db/C:2 Bbm7:2 Db7/Ab:2 Gbmaj7:2 Gbm6:2 Db/F:2 Bb7:2 Ebm7:2 Ebm7/Db:2 Db/Ab:2 Bb7:2 "
           "Ebm7:2 Ab7:2 Db:2 Gb/Db:2")
INTRO_PROG = "Db:4 Gb/Db:4 Db:4 Ab7sus4:2 Ab7:2"
TAG_PROG = "Db/Ab:2 Bb7:2 Ebm7:2 Ab7:2 Dbadd9:4 Eb7sus4:4"

# Chorus 1 counter-melody (left): answers the held notes, then guide tones under the second half.
COUNTER1 = ("r:13 Db5:1 Cb5:1 Bb4:1 Bb4:4 Ab4:4 G4:4 Gb4:1 F4:1 Eb4:1 C4:1 "
            "r:13 Ab4:1 Bb4:1 Cb5:1 Bb4:2 A4:2 Ab4:4 Gb4:4 F4:4")
# Verse 1 xylophone answers (right), in the bars where the tune holds.
FILLS1 = place(64, (4, "Db6:0.5 Ab5:0.5 F5:0.5 Db5:0.5"), (13, "Gb5:0.5 Bb5:0.5 Db6:1"),
               (21, "Eb5:0.5 Gb5:0.5 Ab5:0.5 C6:0.5"), (29, "Ab5:0.5 F5:0.5 Db5:1"),
               (37, "F5:0.5 Ab5:0.5 Db6:1"), (45, "Db6:0.5 Bb5:0.5 Gb5:1"), (61, "F5:0.5 Ab5:0.5 Db6:1"))
# Verse 2 descant (right), long notes against V_PROG2, then the canon (the tune a bar later, an octave up).
DESCANT2 = "Db6:4 Db6:4 Bb5:4 Ab5:4 Bb5:4 Ab5:2 Gb5:2 C6:4 Db6:2 D6:2"
# Socket SID 9 (optional): glockenspiel answers at the phrase ends of chorus 2.
GLOCK = place(64, (13, "Ab6:0.5 F6:0.5 Db6:1"), (30, "Eb6:0.5 Ab6:1.5"), (45, "Ab6:0.5 F6:0.5 Db6:1"),
              (61, "Db6:0.5 F6:0.5 Ab6:1"))

# Deck the Halls (Welsh traditional), 16 bars: A A B A. Kept from 1.0.1 for phase 1 (re-arranged in phase 2).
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
FALALA = "Eb5:0.5 F5:0.5 Gb5:0.5 Eb5:0.5 F5:1"

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # --- band A (swing) ---
    # Walking bass: a pulse through the SID 4 low-pass, resonant, the filter closing a little on every note.
    "r01_bass": inst("pulse", [1, 8, 6, 6], pw=0.42, filt=fenv("900Hz", 9, "lowpass", (-6, 40)), hr=("test", 2)),
    # The same bass with one frame of noise first: the kick of the band, on the bass voice.
    "r01_bassk": inst("pulse", [1, 8, 6, 6], pw=0.42, table=[{"wave": "noise", "note": "C6", "frames": 1},
                                                             {"wave": "pulse", "note": "+0"}],
                      filt=fenv("1100Hz", 9, "lowpass", (-8, 40)), hr=("test", 2)),
    # Brushes: noise with an instant decay to a level-scaled sustain and a soft release (short gates).
    "r01_brush": inst("noise", [1, 0, 9, 6], table=[{"wave": "noise", "note": "A6"}]),
    # Sleigh bells: very high noise, shorter.
    "r01_sleigh": inst("noise", [1, 0, 8, 4], table=[{"wave": "noise", "note": "A7"}]),
    # Off-beat stabs on the SID 5 filter: a square chord (two-frame arpeggio) that the filter shuts quickly.
    "r01_stab": inst("pulse", [0, 6, 0, 5], pw=0.5, filt=fenv("2000Hz", 5, "lowpass", (-25, 12))),
    # Chord shimmer on the SID 1 filter: a pulse chord, its width breathing, the resonant filter opening slowly.
    "r01_shimmer": inst("pulse", [4, 8, 9, 8], pulse=pwm(0.38, 0.5, 80), filt=fenv("500Hz", 10, "lowpass", (3, 120))),
    # Verse lead (right, SID 6 filter on channel 3): a breath of noise, then a pulse that breathes; late vibrato.
    "r01_lead": inst("pulse", [2, 7, 11, 8], pulse=pwm(0.38, 0.5, 60, start=0.45), table=breath("pulse"),
                     vibrato=vib(0.14, 5.5, 20, 24), filt=fenv("3200Hz", 1, "lowpass")),
    # Chorus lead (right): an octave strike on the first frame, then a wide pulse; delayed vibrato.
    "r01_bells": inst("pulse", [1, 7, 10, 8], pulse=pwm(0.40, 0.5, 50, start=0.46), table=strike("pulse", 12, 1),
                      vibrato=vib(0.12, 5.5, 18, 22)),
    # Verse 2 lead (right, SID 6 channel 1): one sawtooth frame, then a pulse; quicker vibrato.
    "r01_lead2": inst("pulse", [2, 7, 11, 8], pulse=pwm(0.40, 0.52, 70, start=0.44),
                      table=[{"wave": "saw", "frames": 1}, {"wave": "pulse"}], vibrato=vib(0.12, 6.0, 16, 20)),
    # Xylophone answers (left): a triangle struck with its octave, no sustain.
    "r01_xylo": inst("triangle", [0, 7, 0, 7], table=strike("tri", 12, 1)),
    # Counter-melody (left, SID 2 filter on channel 3): a sawtooth whose filter swells open on each note.
    "r01_trom": inst("sawtooth", [3, 7, 10, 8], filt=fenv("450Hz", 6, "lowpass", (14, 25), (-2, 70)),
                     vibrato=vib(0.08, 5.0, 30, 30)),
    # Descant (left): a soft triangle with a late vibrato.
    "r01_descant": inst("triangle", [4, 6, 12, 8], vibrato=vib(0.08, 5.2, 30, 30)),
    # Sixteenth broken chords on the SID 8 filter (chorus 2, right).
    "r01_run": inst("pulse", [0, 7, 3, 7], pw=0.5, filt=fenv("1400Hz", 6, "lowpass", (-2, 60))),
    # Optional sockets: glockenspiel (SID 9), a high held line (SID 10).
    "r01_glock": inst("triangle", [0, 8, 0, 8], table=strike("tri", 12, 1)),
    "r01_high": inst("triangle", [6, 6, 10, 8], vibrato=vib(0.06, 5.0, 30, 30)),
    # --- band B (chip-pop) ---
    # Octave-bouncing bass: pulse, resonant low-pass falling fast on every note, phase reset.
    "r01_bbass": inst("pulse", [0, 7, 5, 4], pulse=pwm(0.25, 0.45, 40), filt=fenv("1500Hz", 12, "lowpass", (-25, 30)),
                      hr=("test", 2)),
    # Kick: one noise frame, then a pulse falling from C3 to C1.
    "r01_kick": inst("pulse", [1, 8, 0, 8], pw=0.5, table=[{"wave": "noise", "note": "C5", "frames": 1},
                                                           {"wave": "pulse", "note": "C3", "slide_to": "C1",
                                                            "frames": 5},
                                                           {"wave": "pulse", "note": "C1"}]),
    # Snare: noise, a triangle frame of body, then noise.
    "r01_snare": inst("noise", [1, 7, 0, 7], table=[{"wave": "noise", "note": "A5", "frames": 1},
                                                    {"wave": "tri", "note": "E4", "frames": 2},
                                                    {"wave": "noise", "note": "C6"}]),
    # Closed hi-hat: very high noise, very short.
    "r01_hat": inst("noise", [1, 0, 6, 2], table=[{"wave": "noise", "note": "A7"}]),
    # One-frame chord whose resonant filter opens over the chord (SID 1).
    "r01_chord": inst("pulse", [3, 8, 10, 8], pulse=pwm(0.30, 0.5, 90),
                      filt=fenv("300Hz", 11, "lowpass", (5, 80), (-2, 80))),
    # --- Deck the Halls (kept from 1.0.1) ---
    "r01_celesta": inst("triangle", [0, 9, 0, 9], table=strike("tri", 12, 1)),
    "r01_harp": inst("triangle", [0, 8, 4, 8]),
    "r01_dbass": inst("triangle", [2, 8, 10, 8], filt=fenv("700Hz", 2, "lowpass")),
    "r01_tick": inst("noise", [1, 3, 0, 3], table=[{"wave": "noise", "note": "C7"}]),
    "r01_flute": inst("triangle", [3, 6, 12, 8], vibrato=vib(0.10, 5.0, 25, 30)),
    "r01_pad": inst("pulse", [9, 6, 11, 10], pulse=pwm(0.35, 0.5, 120), filt=fenv("900Hz", 3, "lowpass")),
})

A = JINGLE == "A"
FPB1 = 28 if A else 24


def sw(line):
    """Swing for band A, straight for band B."""
    return swing(line) if A else line


def _band(b, prog, bars, intro=False, sleigh=None, chorus=False, breathe=False):
    """The rhythm section of either band for one block: bass (+ kick), drums, comp."""
    n = 4 * bars
    if A:
        bass = walking(prog, 37, inst="r01_bass", accent_inst="r01_bassk",
                       pattern=("R", "~", "5", "~", "8", "~", "5", "~") if intro else ("R", "~", "3", "5", "8", "~",
                                                                                         "5", "3"))
        bass = sw(bass)
        if breathe:      # the bass rests on the last beat before a change of band (Deck): a clean new attack
            bass = cut(bass, 4 * bars - 1) + " r:1"
        b.line("bass", bass)
        b.line("percR", sw(drums("..x...x." if not intro else "......x.", n, note="C3", unit=F(1, 2),
                                 inst="r01_brush")))
        b.line("keysR1", sw(stabs(prog, (F(3, 2), F(7, 2)) if not chorus else (F(1, 2), F(3, 2), F(7, 2)),
                                  "Ab3", "F4", n=3, speed=2, length=F(1, 2), key="stab", inst="r01_stab")))
        b.dyn("bass", (0, 11)).dyn("percR", (0, 6)).dyn("keysR1", (0, 9))
    else:
        bass = walking(prog, 37, inst="r01_bbass", pattern=("R", "8", "R", "8", "5", "8", "R", "8"), approach=True)
        if breathe:
            bass = cut(bass, 4 * bars - 1) + " r:1"
        b.line("bass", bass)
        kit_ = drums("x.......x.x.....", n, note="C3", unit=F(1, 4), inst="r01_kick")
        snare = drums("....x.......x...", n, note="C3", unit=F(1, 4), inst="r01_snare")
        b.line("percR", _merge_drums(kit_, snare))
        b.line("percL", drums("x.x.xxx.x.x.x.xx" if chorus else "..x...x...x...x.", n, note="C3", unit=F(1, 4),
                              inst="r01_hat"))
        b.line("keysL1", chord_arp(prog, "Ab3", "F4", n=3, speed=1, key="chordB", inst="r01_chord"))
        b.dyn("bass", (0, 12)).dyn("percR", (0, 9)).dyn("percL", (0, 6)).dyn("keysL1", (0, 6))
    if sleigh and A:
        b.line("percL", sw(sleigh))
        b.dyn("percL", (0, 6))


def _band_tag(b, swung):
    """The tag's rhythm section: the bass in half notes, the comp once per chord, the brushes or drums on two
    and four; slower bars keep whole-frame onsets."""
    b.line("bass", walking(TAG_PROG, 37, inst="r01_bass" if swung else "r01_bbass", accent_inst="r01_bassk" if swung
                           else None, pattern=("R", "~", "~", "~"), unit=F(1, 2), approach=False))
    b.line("percR", drums("..x...x.", 16, note="C3", unit=F(1, 2), inst="r01_brush" if swung else "r01_snare"))
    if swung:
        b.line("keysR1", stabs(TAG_PROG, (F(1, 2),), "Ab3", "F4", n=3, speed=2, length=F(1, 2), key="stab",
                               inst="r01_stab", bar=2))
        b.dyn("keysR1", (0, 8))
    else:
        b.line("keysL1", chord_arp(TAG_PROG, "Ab3", "F4", n=3, speed=1, key="chordB", inst="r01_chord"))
        b.dyn("keysL1", (0, 6))
    b.dyn("bass", (0, 11), (4, 9)).dyn("percR", (0, 6), (4, 4))


def _merge_drums(a, b):
    """Two drum lines on one voice: the earlier attack wins at each position (they never coincide here)."""
    from kit import to_abs, from_abs, parse_line
    na, total = to_abs(parse_line(a))
    nb, _ = to_abs(parse_line(b))
    ev = from_abs(na + nb, total)
    return " ".join(f"{t}:{d}" for t, d in ev)


def _sleigh(n, pattern):
    return drums(pattern, n, note="C3", unit=F(1, 2), inst="r01_sleigh")


def build():
    # Intro, 4 bars: the bass and the brushes, the stabs; the sleigh bells shake into the verse.
    b = P.block("e-intro", 4, fpb=FPB1)
    _band(b, INTRO_PROG, 4, intro=True, sleigh=place(16, (8, _sleigh(8, "x.x.x.xx.x.xxxxx"))))
    b.line("vib", place(16, (12, sw("Ab4:0.5 Bb4:0.5 C5:0.5 Eb5:0.5 F5:2"))), inst="r01_xylo")
    b.dyn("bass", (0, 9), (4, 11)).dyn("vib", (0, 9))

    # Verse 1: the tune (right), the xylophone answers (left).
    b = P.block("e-verse1", 16, fpb=FPB1)
    _band(b, V_PROG1, 16)
    b.line("brass", sw(with_inst(VERSE, "r01_lead")))
    b.line("lead2", sw(tag(FILLS1, "r01_xylo")))
    b.dyn("brass", (0, 10), (4, 12), (8, 11), (12, 13), (16, 11)).dyn("lead2", (0, 9))
    if A:       # the tune is on the right in every Jingle Bells block; bass, shimmer and answers on the left
        b.line("keysL1", chord_arp(V_PROG1, "F3", "Db4", n=3, speed=2, key="shim", inst="r01_shimmer"))
        b.dyn("keysL1", (0, 4), (16, 5))

    # Chorus 1: the tune (right); the counter-melody (left); sleigh bells.
    b = P.block("e-jingle", 16, fpb=FPB1)
    _band(b, C_PROG1, 16, chorus=True, breathe=True, sleigh=_sleigh(64, "x.x.x.xxx.x.x.x." * 3 + "x.x.xxx.x.x.x.xx"))
    b.line("vib", sw(with_inst(CHORUS, "r01_bells")))
    b.line("wind", sw(tag(COUNTER1, "r01_trom")))
    if A:
        b.line("keysL1", chord_arp(C_PROG1, "F3", "Db4", n=3, speed=2, key="shim", inst="r01_shimmer"))
        b.dyn("keysL1", (0, 5), (16, 6))
    b.dyn("vib", (0, 11), (4, 12), (8, 12), (12, 13), (16, 12)).dyn("wind", (0, 9), (8, 10), (16, 10))

    _deck()

    # Verse 2: reharmonised; the tune in a new voice (right); a descant, then a canon a bar later (left).
    b = P.block("e-verse2", 16, fpb=FPB1)
    _band(b, V_PROG2, 16, sleigh=_sleigh(64, ("x...x...x...x.x." * 2 + "x.x.x.x.x...x...") * 2))
    b.line("pluckR1", sw(with_inst(VERSE, "r01_lead2")))
    canon = transpose(_span(VERSE, 32, 52), 12)
    b.line("lead2", sw(tag(place(64, (0, DESCANT2), (36, canon), (60, "Ab5:4")), "r01_descant")))
    if A:
        b.line("keysL1", chord_arp(V_PROG2, "F3", "Db4", n=3, speed=2, key="shim", inst="r01_shimmer"))
        b.dyn("keysL1", (0, 5), (16, 6))
    b.dyn("pluckR1", (0, 11), (4, 12), (8, 11), (12, 13), (16, 12)).dyn("lead2", (0, 7), (8, 8), (9, 10), (16, 9))

    # Chorus 2: reharmonised; a new counter-melody (left); interlocking arpeggios; sockets (optional).
    b = P.block("e-jingle2", 16, fpb=FPB1)
    _band(b, C_PROG2, 16, chorus=True, sleigh=_sleigh(64, "x.x.x.xxx.x.x.x." * 2 + "x.x.xxx.x.xxx.x." * 2))
    b.line("vib", sw(with_inst(CHORUS, "r01_bells")))
    c2 = counter_line(C_PROG2, "Db4", "Bb4", against=[CHORUS], rhythm=[[F(2), F(1), F(1)], [F(2), F(2)]],
                      start="Ab4", inst="r01_trom")
    b.line("wind", sw(c2))
    if A:
        b.line("keysL1", chord_arp(C_PROG2, "F3", "Db4", n=3, speed=2, key="shim", inst="r01_shimmer"))
        b.dyn("keysL1", (0, 5), (16, 6))
    b.line("padL1", sw(_runs(C_PROG2)))
    b.line("padR1", sw(tag(GLOCK, "r01_glock")))
    b.line("echo", counter_line(C_PROG2, "Ab5", "Eb6", against=[CHORUS, c2, GLOCK, _bass_line(C_PROG2)],
                                rhythm=[[F(4)], [F(2), F(2)]],
                                start="Ab5", inst="r01_high"))
    b.dyn("vib", (0, 12), (8, 13), (16, 12)).dyn("wind", (0, 10), (16, 11)).dyn("padL1", (0, 6), (16, 8))
    b.dyn("padR1", (0, 7)).dyn("echo", (0, 4), (12, 6), (16, 5))
    # SAMPLE HOOK: a real sleigh-bell shake under the downbeats of bars 1 and 9 (music/digi.py, sleigh_shake1/2).
    if USE_SAMPLES:
        _sample(b, 0, "sleigh_shake1", 18)
        _sample(b, 32, "sleigh_shake2", 18)

    # Tag, 4 bars: "jingle all the way" again, slowing; then the E-flat suspended dominant.
    # The tag is straight, not swung: it broadens, and swung eighths only land on frames at 28 frames per beat.
    b = P.block("e-coda", 4, fpb=FPB1)
    _band_tag(b, A)
    b.line("vib", with_inst(TAG_TUNE + " r:4", "r01_bells"))
    b.line("wind", tag("Ab4:2 Ab4:2 Gb4:2 Gb4:2 F4:4 G4:4", "r01_trom"))
    b.line("padR1", place(16, (8, "Ab6:1 F6:1 Db6:2")), inst="r01_glock")
    b.dyn("vib", (0, 12), (3, 11)).dyn("wind", (0, 10), (4, 8)).dyn("padR1", (0, 7))
    b.tempo((1, FPB1 + 4), (2, FPB1 + 8), (3, FPB1 + 12))
    # SAMPLE HOOK: one last sleigh-bell shake on the final D-flat.
    if USE_SAMPLES:
        _sample(b, 8, "sleigh_shake2", 14)

    # Half a bar of silence: the region's held voices are released before Region 2.
    P.block("e-rest", 1, meter="2/4", fpb=16)


def _bass_line(prog):
    """The chorus bass as written by _band (unswung), for counterpoint checks."""
    return walking(prog, 37, pattern=("R", "~", "3", "5", "8", "~", "5", "3"))


def _runs(prog):
    """Sixteenth broken chords (up, then down) on the SID 8 filter, one note each: they interlock with the left
    shimmer, which cycles the same chord at two frames per tone."""
    from trad import broken
    return broken(prog, [0, 1, 2, 3, 2, 1, 2, 3], "F4", "F5", unit=F(1, 4), n=4, key="runs", inst="r01_run")


def _deck():
    """Deck the Halls, 16 bars at 94 BPM: the celesta has the tune, the flute answers the phrase ends, harp, bass,
    pad and ticks (the 1.0.1 arrangement, phase 1 keeps it)."""
    b = P.block("e-deck", 16, fpb=FPB_DECK)
    ans = place(64, (12, octave(FALALA, 1)), (28, octave(FALALA, 1)), (60, "Db6:0.5 Eb6:0.5 F6:0.5 Db6:0.5 Ab5:2"))
    b.line("lead", with_inst(octave(DECK, 1), "r01_celesta"))
    b.line("pluckR2", with_inst(ans, "r01_flute"))
    b.line("pluckL1", broken(DECK_PROG, [0, 1, 2, 1], "Ab3", "F4", unit=F(1, 2), key="harp2", inst="r01_harp"))
    b.line("bass", bass_pattern(DECK_PROG, 37, ("R", "-", "5", "-"), 1, inst="r01_dbass"))
    pad = chorale(DECK_PROG, 3, "F3", "Db4", key="pad", avoid=[octave(DECK, 1)])
    for role, ln in zip(("padL1", "padL2", "padL3"), pad):
        b.line(role, ln, inst="r01_pad")
    b.line("percR", drums("....x.......x...", 64), inst="r01_tick")
    b.dyn("lead", (0, 11), (12, 12), (16, 11)).dyn("pluckR2", (0, 9)).dyn("pluckL1", (0, 8)).dyn("bass", (0, 10))
    b.dyn(["padL1", "padL2", "padL3"], (0, 5), (12, 7), (16, 5)).dyn("percR", (0, 5))
    b.fcurve("sid8", (0, 0), (12, 60), (16, 0))
    b.tempo((15, 36))


def _span(line, a, e):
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


def _sample(b, beat, name_, vol):
    """One sampler hit (optional enhancement; never a part). Quietly skipped while the sampler API is absent."""
    try:
        from digi import digi
    except ImportError:
        return
    digi(b, beat, name_, vol=vol, pan=8)
