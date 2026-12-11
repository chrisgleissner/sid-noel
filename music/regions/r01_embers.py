"""Region 1: Embers. Jingle Bells (Pierpont, 1857) as a warm, happy sleigh ride, with Deck the Halls as its middle
dance (release 1.0.2, docs/briefs/release-1.0.2.md). D-flat major.

Character: warm, infectious happiness, a gentle swing. The tune is sung as everyone knows it; what changes from
verse to chorus to verse is the band around it.

Two arrangements share the same tune, harmony, counter-melodies and form (switch with JINGLE):
- "A", the swing band (chosen, reasons in docs/reviews/reference-1.0.2.md): 107 BPM (28 frames per beat), eighths
  swung 18 + 10 frames. The bass walks (in two in verse 1, in quarters later: root, third, fifth, sixth, octave and a
  chromatic approach to the next chord); its notes on beats 1 and 3 start with one frame of noise, the kick of the
  band on the bass voice, as in 1980s SID drivers. Brushes on two and four; off-beat one-frame chord stabs through a
  rising resonant high-pass (a "chick" with no body).
- "B", the chip-pop band: 125 BPM (24 frames per beat), straight eighths. An octave-bouncing pulse bass with a
  resonant filter that falls on every note; a kick and snare drum program on one voice and closed hi-hats on another;
  a sustained one-frame chord whose filter sweeps open over every chord.

Form: intro (4 bars), verse 1, chorus 1, Deck the Halls (22 bars, a Renaissance dance band, see _deck), verse 2,
chorus 2, tag and an E-flat suspended dominant that Region 2's A-flat resolves. How it develops:
- Verse 1: the tune on a pulse that opens from narrow on every note (a "wah" of pulse width) after a breath of
  noise; a woodblock-xylophone (noise click, narrowing pulse) answers on the left where the tune holds; the bass in
  two. In the last two bars the sleigh bells and a trombone walk-up arrive early.
- Chorus 1: the tune on a wave-sequenced lead (noise, sawtooth an octave up, then a square that narrows), a slide
  trombone counter-melody (narrow pulse opening, resonant low-pass) answers and then moves in guide tones; the bass
  walks in quarters; SID sleigh bells; a one-frame triangle chord glows on the left.
- Verse 2: reharmonised (Gbmaj7, Bb7 and the ii-V chain Ebm7-Ab7); the tune slurs and glides into its leaps on a
  pulse whose breath runs across the notes; a descant floats four levels under it, then the trombone imitates the tune
  a bar later an octave below.
- Chorus 2: reharmonised with a falling bass (Db C Bb Ab, Gb Gbm6); a hand-written counter-melody from the tune's own
  repeated-note motif with slurs, a glide and rests; the chord glow becomes a true one-frame chord; the socket SID 9
  (optional) adds glockenspiel answers.
- Tag: "jingle all the way" twice, the second time slower.

Samples (music/digi.py): two real sleigh-bell shakes in exposed places, the pickup into verse 1 and the final
D-flat, at volume 30 (about 7 dB under the full SID mix); see SAMPLE HOOK. The SID sleigh bells stay; the samples
never carry a part.
"""
import os

from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, cut, place, octave, with_inst, split_at, transpose  # noqa: F401
from instruments import inst, pwm, pw_sweep, fenv, vib, strike, breath, grace, flip
from trad import bass_pattern, broken, drums, chorale, afterbeats
from idiom import swing, walking, stabs, chord_arp, tag, slur, midi, name

JINGLE = os.environ.get("SIDNOEL_JINGLE", "A")   # "A" swing band (chosen) or "B" chip-pop band
USE_SAMPLES = True           # sampler hits in chorus 2 and the tag (optional enhancement)

FPB_DECK = 24       # Deck the Halls dances at 125 BPM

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

# I stays under "dashing through the snow" for three bars; IV arrives with "sleigh" (bar 4) in both halves.
V_PROG1 = "Db:12 Gb:4 Ebm7/Gb:4 Ab7:8 Db:4 Db:12 Gb:4 Ebm7:4 Ab7:8 Db:4"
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
# Chorus 2 counter-melody (left, slide trombone), hand-written from the tune's own motifs: the repeated-note "jingle"
# in the tune's rests, a chromatic inner line (Bb A, Gb F) under the held notes, slurs and glides. Below the tune.
COUNTER2 = ("r:2 Ab4:1 Ab4:1 ( Ab4:2 ) r:1 Ab4:0.5 Bb4:0.5 Bb4:2 Ab4:2 r:1 Ab4:0.5 Bb4:0.5 Ab4:1 F4:1 "
            "( Bb4:2 A4:2 ) Ab4:2 Ab4:2 Gb4:3 r:1 ( Db4:2 C4:2 ) "
            "r:2 Ab4:1 Ab4:1 Ab4:1 r:1 /Cb5:2 ( Bb4:2 A4:2 ) Ab4:1 F4:1 Ab4:2 "
            "( Bb4:2 Gb4:2 ) Ab4:2 Ab4:2 Gb4:2 Gb4:1 F4:0.5 Eb4:0.5 F4:2 Gb4:1 F4:1")
# Verse 1 xylophone answers (right), in the bars where the tune holds.
FILLS1 = place(64, (4, "Db6:0.5 Ab5:0.5 F5:0.5 Db5:0.5"), (13, "Gb5:0.5 Bb5:0.5 Db6:1"),
               (21, "Eb5:0.5 Gb5:0.5 Ab5:0.5 C6:0.5"), (29, "Ab5:0.5 F5:0.5 Db5:1"),
               (37, "F5:0.5 Ab5:0.5 Db6:1"), (45, "Db6:0.5 Bb5:0.5 Gb5:1"), (61, "F5:0.5 Ab5:0.5 Db6:1"))
# Verse 2 descant (right), long notes against V_PROG2, then the canon (the tune a bar later, an octave up).
DESCANT2 = "Db6:4 Db6:4 Bb5:4 Ab5:4 Bb5:4 Ab5:2 Gb5:2 C6:4 Db6:2 D6:2"
# Socket SID 9 (optional): glockenspiel answers at the phrase ends of chorus 2.
GLOCK = place(64, (13, "Ab6:0.5 F6:0.5 Db6:1"), (30, "Eb6:0.5 Ab6:1.5"), (45, "Ab6:0.5 F6:0.5 Db6:1"),
              (61, "Db6:0.5 F6:0.5 Ab6:1"))

# Deck the Halls (Welsh traditional), 16 bars: A A B A.
DECK_A = ("Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Eb4:0.5 F4:0.5 Gb4:0.5 Eb4:0.5 F4:1.5 Eb4:0.5 "
          "Db4:1 C4:1 Db4:2")
DECK_B = ("Eb4:1.5 F4:0.5 Gb4:1 Eb4:1 F4:1.5 Gb4:0.5 Ab4:1 Eb4:1 F4:0.5 G4:0.5 Ab4:1 Bb4:0.5 C5:0.5 Db5:1 "
          "C5:1 Bb4:1 Ab4:2")
DECK_A2 = ("Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Bb4:0.5 Bb4:0.5 Bb4:0.5 Bb4:0.5 Ab4:1.5 Gb4:0.5 "
           "F4:1 Eb4:1 Db4:2")
DECK = " ".join([DECK_A, DECK_A, DECK_B, DECK_A2])
A_PROG = "Db:4 Db:2 Gb:2 Ebm7:2 Db/F:2 Db/Ab:1 Ab7:1 Db:2"
B_PROG = "Ebm7:2 Ab7:2 Db/F:2 Ab:2 Eb7/G:2 Ab:1 Bbm7:1 Eb7:2 Ab:2"
A2_PROG = "Db:4 Db:2 Gb:2 Gb:2 Db/F:1 Bbm7:1 Ebm7:1 Ab7:1 Db:2"
DECK_PROG = " ".join([A_PROG, A_PROG, B_PROG, A2_PROG])
# The recorder's counter-melody under the second A (long notes below the shawm, moving by step).
DECK_RC = "F4:3 Ab4:1 Bb4:2 Bb4:2 Gb4:2 Ab4:2 Gb4:1 Eb4:1 F4:2"
# The shawm's counter-melody under the recorder's B (the tune changes sides; the shawm moves to the alto).
DECK_SC = "Bb4:2 C5:2 Db5:2 C5:2 Bb4:1 Db5:1 Eb5:1 F5:1 Eb5:1 Db5:1 C5:2"
# "Fa la la": the figure in imitation, recorder (left) and shawm (right) a half bar apart; Db Gb Ebm7 Ab7.
FALA_PROG = "Db:4 Gb:4 Ebm7:2 Ab7:2 Ab7:4"
FALA_REC = ("Db5:0.5 Eb5:0.5 F5:0.5 Db5:0.5 Eb5:1.5 Db5:0.5 Gb5:1 F5:0.5 Eb5:0.5 Db5:2 "
            "Gb5:0.5 Ab5:0.5 Bb5:0.5 Gb5:0.5 Ab5:1 Gb5:1 F5:2 Eb5:2")
FALA_SHAWM = ("r:2 Ab4:0.5 Bb4:0.5 C5:0.5 Ab4:0.5 Bb4:1.5 Ab4:0.5 Gb4:2 "
              "Bb4:2 C5:0.5 Db5:0.5 Eb5:0.5 C5:0.5 C5:1 Bb4:1 C5:2")
DB_MAJOR = [61, 63, 65, 66, 68, 70, 72]       # Db Eb F Gb Ab Bb C


def third_below(line, scale=DB_MAJOR):
    """The line a diatonic third lower (parallel thirds, the faburden of a Renaissance band)."""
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
    # Off-beat "chick" on the SID 5 filter: a one-frame square chord through a resonant high-pass that rises, so
    # the stab is all bite and no body (the bass owns the low end).
    "r01_stab": inst("pulse", [0, 6, 0, 5], pw=0.5, filt=fenv("450Hz", 7, "highpass", (30, 10))),
    # The tag's stabs: the same chord through a closing low-pass (warmer as the music slows). It also leaves the SID 5
    # filter in low-pass at the end of the region, which is how Region 2 and a region render's lead-in find it.
    "r01_stab_end": inst("pulse", [0, 6, 0, 5], pw=0.5, filt=fenv("1800Hz", 4, "lowpass", (-20, 14))),
    # Chord shimmer on the SID 1 filter: a pulse chord, its width breathing, the resonant filter opening slowly.
    # Chord glow on the SID 1 filter: a one-frame triangle chord (the C64 organ), the filter opening slowly.
    "r01_shimmer": inst("triangle", [6, 8, 9, 8], filt=fenv("900Hz", 4, "lowpass", (4, 120))),
    # Verse lead (right, SID 6 filter on channel 3): a breath of noise, then a pulse that breathes; late vibrato.
    # Verse lead (right, SID 6 filter on channel 3): a breath of noise, then a narrow pulse that opens on every note
    # (a "wah" made of pulse width); late vibrato.
    "r01_lead": inst("pulse", [2, 7, 11, 8], pulse=pw_sweep(0.20, 0.48, 24), table=breath("pulse"),
                     vibrato=vib(0.14, 5.5, 20, 24), filt=fenv("3200Hz", 1, "lowpass")),
    # Chorus lead (right): an octave strike on the first frame, then a wide pulse; delayed vibrato.
    # Chorus lead (right): a three-step wave sequence on every attack (noise, sawtooth an octave up, square) and a
    # square that narrows as it sounds, so each "jingle" brightens; delayed vibrato.
    "r01_bells": inst("pulse", [1, 7, 10, 8], pulse=pw_sweep(0.50, 0.34, 40),
                      table=[{"wave": "noise", "note": "G7", "frames": 1}, {"wave": "saw", "note": "+12", "frames": 1},
                             {"wave": "pulse", "note": "+0"}],
                      vibrato=vib(0.12, 5.5, 18, 22)),
    # Verse 2 lead (right, SID 6 channel 1): one sawtooth frame, then a pulse; quicker vibrato.
    # Verse 2 lead (right, SID 6 channel 1): one sawtooth frame, then a pulse whose breath runs on across the notes
    # (no reset), slurred and gliding into the leaps.
    "r01_lead2": inst("pulse", [2, 7, 11, 8], pulse=pwm(0.36, 0.52, 70, start=0.44, reset=False),
                      table=[{"wave": "saw", "frames": 1}, {"wave": "pulse"}], vibrato=vib(0.12, 6.0, 16, 20)),
    # Xylophone answers (left): a triangle struck with its octave, no sustain.
    # Woodblock-xylophone answers (left): a noise click, then a pulse that narrows to a thin, wooden ring.
    "r01_xylo": inst("pulse", [1, 6, 0, 6], pulse=pw_sweep(0.42, 0.22, 10),
                     table=[{"wave": "noise", "note": "G7", "frames": 1}, {"wave": "pulse", "note": "+0"}]),
    # Counter-melody (left, SID 2 filter on channel 3): a sawtooth whose filter swells open on each note.
    # Slide trombone (left, SID 2 filter on channel 3): a pulse that opens from narrow, a resonant low-pass, glides
    # ("/") and slurs written in the lines.
    "r01_trom": inst("pulse", [3, 7, 10, 7], pulse=pw_sweep(0.14, 0.42, 30), filt=fenv("800Hz", 9, "lowpass"),
                     vibrato=vib(0.10, 4.6, 30, 30)),
    # Descant (left): a soft triangle with a late vibrato.
    "r01_descant": inst("triangle", [4, 6, 12, 8], vibrato=vib(0.10, 4.4, 36, 40)),
    # Sixteenth broken chords on the SID 8 filter (chorus 2, right).
    "r01_run": inst("pulse", [0, 7, 3, 7], pw=0.5, filt=fenv("1400Hz", 6, "lowpass", (-2, 60))),
    # Optional sockets: glockenspiel (SID 9), a high held line (SID 10).
    "r01_glock": inst("triangle", [0, 8, 0, 8], table=strike("tri", 12, 1, first="pulse")),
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
    # --- Deck the Halls: a Renaissance dance band (shawm, recorder, lute, sackbut, tabor, musette drone) ---
    # Shawm (right, SID 6 filter on channel 3): a pulse whose width shakes fast (a 10-frame loop, the buzz of a
    # double reed), a one-semitone lip into every note, a bright resonant low-pass; no vibrato (shawms do not waver).
    "r01_shawm": inst("pulse", [2, 5, 12, 7], pulse=pwm(0.38, 0.50, 5), table=grace("pulse", -1, 2),
                      filt=fenv("2600Hz", 5, "lowpass")),
    # Recorder (left, SID 3 channel 3, unfiltered): a soft triangle; cadence notes trill from the upper note
    # (a looping wavetable, three frames per note), the Renaissance ornament.
    "r01_recorder": inst("triangle", [2, 5, 11, 7]),
    "r01_trill": inst("triangle", [2, 5, 11, 7], table=flip("tri", (2, 0), 3)),
    # Lute (left, SID 1 filter): a plucked pulse through a resonant low-pass that closes after the pluck.
    "r01_lute": inst("pulse", [0, 8, 4, 7], pw=0.46, filt=fenv("1500Hz", 8, "lowpass", (-12, 25)), hr=("test", 2)),
    # Sackbut (bass, SID 4 filter): a sawtooth whose low-pass blats open on the attack and settles.
    "r01_sackbut": inst("sawtooth", [1, 7, 9, 6], filt=fenv("280Hz", 9, "lowpass", (18, 5), (-5, 20)), hr=("test", 2)),
    # Musette drone (SID 8 filter): root and fifth alternating every frame, one buzzing timbre, a low resonant
    # low-pass: the bagpipe under a dance.
    "r01_drone": inst("pulse", [6, 0, 15, 8], pw=0.5, table=flip("pulse", (0, 7), 1), filt=fenv("650Hz", 6, "lowpass")),
    # Tabor (right, SID 7 voice 2): a breath of noise, then a fixed triangle falling a fourth in four frames.
    "r01_tabor": inst("triangle", [1, 7, 0, 6], table=[{"wave": "noise", "note": "E6", "frames": 1},
                                                      {"wave": "tri", "note": "A3", "slide_to": "E3", "frames": 4},
                                                      {"wave": "tri", "note": "E3"}]),
})

A = JINGLE == "A"
FPB1 = 28 if A else 24


SWING = F(9, 14)      # eighths of 18 + 10 frames at 28 frames per beat


def sw(line):
    """Swing for band A, straight for band B."""
    return swing(line, SWING) if A else line


def _kick13(line, kick="r01_bassk"):
    """The bass note on beats 1 and 3 of every bar starts with the noise kick: the groove follows the metre."""
    out, pos = [], F(0)
    for tok in line.split():
        if ":" not in tok:
            out.append(tok)
            continue
        n, d = tok.rsplit(":", 1)
        if not n.startswith("r") and pos % 2 == 0:
            n = n.split("@")[0] + "@" + kick
        out.append(f"{n}:{d}")
        pos += F(d)
    return " ".join(out)


def _glide_leaps(line, min_leap=7):
    """A glide ("/") into every upward leap of at least `min_leap` semitones (the verse's "dash-ing")."""
    from arrange import midi as _m
    out, prev = [], None
    for tok in line.split():
        if ":" not in tok:
            out.append(tok)
            continue
        n, d = tok.rsplit(":", 1)
        base = n.split("@")[0]
        if base not in ("r", "~", "(", ")") and base[0] in "ABCDEFG":
            if prev is not None and _m(base) - prev >= min_leap:
                n = "/" + n
            prev = _m(base)
        out.append(f"{n}:{d}")
    return " ".join(out)


def _band(b, prog, bars, intro=False, sleigh=None, chorus=False, breathe=False, two=False):
    """The rhythm section of either band for one block: bass (+ kick), drums, comp. Band A's bass walks in
    quarters (root, third, fifth, sixth, octave, then a chromatic approach to the next chord) or, with `two`, in
    half notes (a two-feel); the kick is on beats 1 and 3."""
    n = 4 * bars
    if A:
        if intro or two:
            bass = walking(prog, 37, inst="r01_bass", pattern=("R", "5"), unit=2)
        else:
            bass = walking(prog, 37, inst="r01_bass", unit=1, pattern=("R", "3", "5", "6", "8", "6", "5", "3"))
        bass = sw(_kick13(bass))
        if breathe:      # the bass rests on the last beat before a change of band (Deck): a clean new attack
            bass = cut(bass, 4 * bars - 1) + " r:1"
        b.line("bass", bass)
        b.line("percR", sw(drums("..x...x." if not intro else "......x.", n, note="C3", unit=F(1, 2),
                                 inst="r01_brush")))
        b.line("keysR1", sw(stabs(prog, (F(3, 2), F(7, 2)) if not chorus else (F(1, 2), F(3, 2), F(7, 2)),
                                  "Ab3", "F4", n=3, speed=1, length=F(1, 2), key="stab", inst="r01_stab")))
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
        b.line("keysR1", stabs(TAG_PROG, (F(1, 2),), "Ab3", "F4", n=3, speed=1, length=F(1, 2), key="stab",
                               inst="r01_stab_end", bar=2))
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
    # SAMPLE HOOK: a real sleigh-bell shake on the pickup into the verse, alone with the bass and the brushes.
    if USE_SAMPLES:
        _sample(b, 12, "sleigh_shake1", 30)

    # Verse 1: the tune (right), the xylophone answers (left); the bass in two (half notes), kick on 1 and 3.
    # In the last two bars the sleigh bells and a trombone walk-up arrive early, so the chorus is entered, not cut to.
    b = P.block("e-verse1", 16, fpb=FPB1)
    _band(b, V_PROG1, 16, two=True, sleigh=place(64, (56, _sleigh(8, "x.x.x.xxx.x.xxxx"))) if A else None)
    b.line("brass", sw(with_inst(VERSE, "r01_lead")))
    b.line("lead2", sw(tag(FILLS1, "r01_xylo")))
    b.line("wind", sw(place(64, (62, "Ab3:0.5 Bb3:0.5 C4:0.5 /Db4:0.5"))), inst="r01_trom")
    b.dyn("brass", (0, 9), (4, 11), (8, 10), (12, 12), (16, 10)).dyn("lead2", (0, 9)).dyn("wind", (0, 9))
    if A:       # the chord glow, two frames per tone and quiet: the left side's bed under the answers
        b.line("keysL1", chord_arp(V_PROG1, "F3", "Db4", n=3, speed=2, key="shim", inst="r01_shimmer"))
        b.dyn("keysL1", (0, 5), (16, 6))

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
    b.line("pluckR1", sw(_glide_leaps(with_inst(VERSE, "r01_lead2"))))
    # The descant floats above (four levels under the tune); then the trombone imitates the tune a bar later an
    # octave below, so the tune stays the top line.
    canon = transpose(_span(VERSE, 32, 52), -12)
    b.line("lead2", sw(tag(place(64, (0, DESCANT2)), "r01_descant")))
    b.line("wind", sw(tag(place(64, (36, canon), (60, "Ab3:2 /Db4:2")), "r01_trom")))
    b.dyn("wind", (0, 9), (9, 10), (16, 9))
    if A:
        b.line("keysL1", chord_arp(V_PROG2, "F3", "Db4", n=3, speed=2, key="shim", inst="r01_shimmer"))
        b.dyn("keysL1", (0, 5), (16, 6))
    b.dyn("pluckR1", (0, 11), (4, 12), (8, 11), (12, 13), (16, 12)).dyn("lead2", (0, 7), (8, 8), (9, 7))

    # Chorus 2: reharmonised; a new counter-melody (left); interlocking arpeggios; sockets (optional).
    b = P.block("e-jingle2", 16, fpb=FPB1)
    _band(b, C_PROG2, 16, chorus=True, sleigh=_sleigh(64, "x.x.x.xxx.x.x.x." * 2 + "x.x.xxx.x.xxx.x." * 2))
    b.line("vib", sw(with_inst(CHORUS, "r01_bells")))
    b.line("wind", sw(slur(COUNTER2, "r01_trom")))
    if A:       # the chord glow becomes a true one-frame C64 chord in the last chorus
        b.line("keysL1", chord_arp(C_PROG2, "F3", "Db4", n=3, speed=1, key="shim", inst="r01_shimmer"))
        b.dyn("keysL1", (0, 6), (16, 7))
    b.line("padR1", sw(tag(GLOCK, "r01_glock")))
    b.dyn("vib", (0, 12), (8, 13), (16, 12)).dyn("wind", (0, 10), (16, 11)).dyn("padR1", (0, 7))

    # Tag, 4 bars: "jingle all the way" again, slowing; then the E-flat suspended dominant.
    # The tag is straight, not swung: it broadens, and swung eighths only land on frames at 28 frames per beat.
    b = P.block("e-coda", 4, fpb=FPB1)
    _band_tag(b, A)
    b.line("vib", with_inst(TAG_TUNE + " r:4", "r01_bells"))
    b.line("wind", tag("Ab4:2 Ab4:2 Gb4:2 Gb4:2 F4:4 G4:4", "r01_trom"))
    b.line("padR1", place(16, (8, "Ab6:1 F6:1 Db6:2")), inst="r01_glock")
    b.dyn("vib", (0, 12), (3, 11)).dyn("wind", (0, 10), (4, 8)).dyn("padR1", (0, 7))
    b.tempo((1, FPB1 + 4), (2, FPB1 + 8), (3, FPB1 + 12))
    # SAMPLE HOOK: one last sleigh-bell shake on the final D-flat, where the band has thinned to the held chord.
    if USE_SAMPLES:
        _sample(b, 8, "sleigh_shake2", 30)

    # Half a bar of silence: the region's held voices are released before Region 2.
    P.block("e-rest", 1, meter="2/4", fpb=16)


def _deck():
    """Deck the Halls, a Renaissance dance at 125 BPM (24 frames per beat), 22 bars: the tabor and the drone, the
    tune on a shawm; in the second A a lute, a sackbut and the recorder's counter-melody join; in B the tune changes
    sides to the recorder (left) while the shawm takes the alto; in the last A the recorder sings in thirds under the
    shawm; then "fa la la" in imitation between them, slowing into Jingle Bells' second verse."""
    # Intro, 2 bars: tabor, drone and the lute; a real tambourine on the downbeat.
    b = P.block("e-deck-in", 2, fpb=FPB_DECK)
    b.line("percR", drums("x..xx.x.x..xx.xx", 8, note="C3", unit=F(1, 2), inst="r01_tabor"))
    b.line("padL1", "Db2:8", inst="r01_drone")
    b.line("keysL1", _lute("Db:4 Ab7/Db:4"))
    b.dyn("percR", (0, 6), (2, 7)).dyn("padL1", (0, 4), (2, 6)).dyn("keysL1", (0, 6), (2, 7))
    # SAMPLE HOOK: a real tambourine on the dance's first downbeat, with only the tabor, drone and lute.
    if USE_SAMPLES:
        _sample(b, 0, "tambourine", 30)

    # The tune, 16 bars (A A B A).
    T = 64
    b = P.block("e-deck", 16, fpb=FPB_DECK)
    shawm = place(T, (0, octave(DECK_A + " " + DECK_A, 1)), (32, DECK_SC), (48, octave(DECK_A2, 1)))
    b.line("brass", shawm, inst="r01_shawm")
    fab = third_below(octave(DECK_A2, 1)).rsplit(" ", 1)[0] + " Ab4:2"
    rec = place(T, (16, DECK_RC), (32, octave(DECK_B, 1).rsplit(" ", 1)[0] + " Ab5@r01_trill:2"), (48, fab))
    b.line("lead2", tag(rec, "r01_recorder"))
    b.line("padL1", "Db2:32 r:16 Db2:16", inst="r01_drone")
    b.line("keysL1", place(T, (16, _lute(" ".join([A_PROG, B_PROG, A2_PROG])))))
    b.line("bass", place(T, (16, walking(" ".join([A_PROG, B_PROG, A2_PROG]), 37, inst="r01_sackbut", unit=1, approach=False,
                                        pattern=("R", "5", "8", "5")))))
    b.line("percR", drums("x.x.xxx." * 15 + "x.x.x.xx", T, note="C3", unit=F(1, 2), inst="r01_tabor"))
    b.dyn("brass", (0, 11), (8, 12), (9, 9), (12, 9), (13, 12), (16, 12))
    b.dyn("lead2", (4, 8), (8, 8), (9, 11), (12, 11), (13, 8), (16, 8))
    b.dyn("padL1", (0, 6), (8, 5), (12, 5), (16, 6)).dyn("keysL1", (4, 6), (16, 7)).dyn("bass", (4, 10), (16, 11))
    b.dyn("percR", (0, 6), (16, 7))
    b.fcurve("sid4", (4, -20), (12, 40), (16, 0))

    # Fa la la, 4 bars: the figure in imitation; the last bar already at Jingle Bells' tempo.
    b = P.block("e-deck-fa", 4, fpb=FPB_DECK)
    b.line("lead2", FALA_REC, inst="r01_recorder")
    b.line("brass", FALA_SHAWM, inst="r01_shawm")
    b.line("keysL1", _lute(FALA_PROG))
    b.line("bass", "Db2:2 Ab1:2 Gb1:2 Bb1:2 Eb2:2 Ab1:1 C2:1 Eb2:3 r:1", inst="r01_sackbut")
    b.line("percR", drums("x.x.xxx.x.x.xxx.x.x.x.x.x.......", 16, note="C3", unit=F(1, 2), inst="r01_tabor"))
    b.dyn("lead2", (0, 10), (4, 9)).dyn("brass", (0, 10), (4, 9)).dyn("keysL1", (0, 7), (4, 5))
    b.dyn("bass", (0, 10), (4, 9)).dyn("percR", (0, 7), (3, 5))
    b.tempo((3, FPB1))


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


def _lute(prog):
    """The lute: a low strummed chord (two frames per string) on the galliard rhythm 1, 2-and, 4, unlike the
    cittern's broken eighths in Region 2."""
    return afterbeats(prog, (0, F(3, 2), 3), "Db3", "Bb3", n=3, speed=2, length=F(1, 2), key="lute", inst="r01_lute",
                      bar=4)


def _sample(b, beat, name_, vol):
    """One sampler hit (optional enhancement; never a part). Quietly skipped while the sampler API is absent."""
    try:
        from digi import digi
    except ImportError:
        return
    digi(b, beat, name_, vol=vol, pan=8)
