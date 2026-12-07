# Reference carols, release 1.0.2 (phase 1)

## Summary

Four carols were rewritten as the reference for the 1.0.2 sound: Jingle Bells (Region 1), Carol of the Bells
(Region 5), O Holy Night (Region 7, rebalanced, form kept) and Silent Night (Region 10). They use a new SID
layout: all eight UltiSIDs play at chip volume 15 for the whole cycle, each has its own filter, SIDs 1-4 are
panned left and SIDs 5-8 right, and the socket SIDs 9-10 carry only optional lines.

- Every rendered region verifies against the score: 0 unallowed discrepancies, 0 harsh note starts and 0
  beating episodes, except for six short octave-vibrato flags in Region 7 (about 0.3 s each).
- The loudest-SID share of each carol fell from 34-61% to 33-43%. The effective number of SIDs rose from
  2.0-4.1 to 3.4-5.2 in the measured excerpts. The left/right balance moved from +2.0 to +6.6 dB (left-heavy)
  to between -1.8 and +2.1 dB.
- Jingle Bells and Carol of the Bells each have two candidate arrangements, switchable by a module constant
  or environment variable. Candidate A is chosen for both; reasons below.
- Samples are used in two places only: sleigh-bell shakes in Jingle Bells and one retuned bell in Carol of the
  Bells. They are marked `SAMPLE HOOK` and carry no part. Silent Night and O Holy Night use none. The previews
  cannot play sampler hits yet, so the WAVs are SID-only.
- Nobody has listened to these renders. Every statement about sound below comes from the score, the render
  oracle and the metrics, not from hearing.

Open questions for a human listener are at the end. Phase-2 notes cover the regions not rewritten yet, whose
balance changed with the new layout.

Preview WAVs (SID-only, model gains Left 3 / Right 3):

- `build/ref102/r01.wav` (Jingle Bells, candidate A, Deck the Halls in the middle)
- `build/ref102/r05.wav` (Carol of the Bells, candidate A, then Ding Dong Merrily)
- `build/ref102/r07.wav` (O Holy Night)
- `build/ref102/r10.wav` (Silent Night)

## SID layout and levels (music/instruments.py)

| SID | Side | Filter owner, routing | Main roles |
|---|---|---|---|
| 1 | L | voice 1, channels 1-3 | left pads, arpeggio shimmer |
| 2 | L | voice 6, channel 3 | wind (left counter-lines) |
| 3 | L | voice 7, channel 1 (new) | pluckL2 (left bells, harp) |
| 4 | L | voice 10, channel 1 | lead, lead 2 |
| 5 | R | voice 13, channels 1-3 | right pads, pedal |
| 6 | R | voice 18, channel 3 | brass (right lines) |
| 7 | R | voice 19, channel 1 (new) | pluckR2 (right bells) |
| 8 | R | voice 22, channels 1-3 | bass, right keys |
| 9, 10 | socket | none | optional independent lines only |

Previous behaviour: SID volumes differed by region (SID 1 and SID 5 at 5, SID 8 at 10) and the loudest SID
carried most of the signal. The chip volume now stays at 15 for the whole cycle, so the DC step of a volume
change never happens. Balance is set by voice levels (`LEVELS`: 13 for most roles, 14 for bass and leads,
10 for atmosphere) and by filters. The padR unison copy on SID 9 (kit.py) was removed; SID 9 now plays its
own lines.

## Jingle Bells (Region 1, music/regions/r01_embers.py)

**Form.** Intro (4 bars), verse 1, chorus 1, Deck the Halls (16 bars, the 1.0.1 arrangement), verse 2,
chorus 2, coda with "jingle all the way" twice, the second time slower (32/36/40 frames per beat), and a
suspended E-flat dominant that Region 2's A-flat resolves. D-flat major, 208 s (1.0.1: 201 s).

**Harmony.** Verse 1 and chorus 1 use plain I-IV-V with added sixths. Verse 2 is reharmonised with Bb7 and
the ii-V chain Ebm7-Ab7. Chorus 2 has a falling bass (Db C Bb Ab, Gb Gbm6).

**Layers (candidate A, swing band, 28 frames per beat, eighths swung 16 + 12 frames):**

- Tune, always on the right. Verse 1 uses a breathing pulse lead with a one-frame noise onset (SID 6).
  The choruses use a bell lead with an octave strike. Verse 2 uses a new voice, a sawtooth frame and then a
  pulse. The tune is never ornamented.
- Answers, always on the left. In verse 1 a xylophone answers in each bar where the tune holds a note. In
  chorus 1 a filtered sawtooth counter-melody answers and then moves in guide tones (Bb A Ab Gb F). Verse 2
  has a long-note descant, then a four-bar canon at the octave one bar behind the tune. Chorus 2 has its own
  counter-melody and broken sixteenth runs.
- Bass: a walking bass with chromatic approach notes and octave leaps. The first note of each chord starts
  with one frame of noise, so the kick lives on the bass voice, as in 1980s SID drivers. A test-bit hard
  restart keeps every attack clean.
- Rhythm: brushes on two and four, and off-beat chord stabs as two-frame arpeggios. SID sleigh bells (noise,
  irregular, accented) play in the choruses.
- Chorus 2 colour: two chord arpeggios interlock across the sides at different speeds. On the sockets,
  SID 9 plays glockenspiel answers and SID 10 a high held line.

**Expressive purpose.** The swing and the walking bass give the warmth, and the left/right dialogue gives
the happiness. Each verse and chorus adds one new idea (answers, counter-melody, reharmonisation, canon,
interlocking arpeggios), so no repeat sounds the same.

**Candidates.**

- A, swing band (chosen): 107 BPM with written swing, walking bass, brushes, stabs.
- B, chip-pop band: 125 BPM, straight eighths, an octave-bouncing resonant bass, a kick/snare program on one
  voice, hi-hats, and a sustained one-frame chord with a filter sweep.

A was chosen for three reasons. The brief asks for a gentle swing. B reads as generic chip-pop at this
tempo. A measured more effective SIDs in the choruses. Select B with `SIDNOEL_JINGLE=B` or by changing
`JINGLE`.

**Samples.** Real sleigh shakes (`sleigh_shake1/2`) on chorus-2 bars 1 and 9 and in the coda.

## Carol of the Bells (Region 5, music/regions/r05_bells.py)

**Form.** 60 bars of 3/4, about 86 s at 125 BPM (24 frames per beat), followed by Ding Dong Merrily on High
(the 1.0.1 arrangement, kept for phase 1). The region lasts 289 s (1.0.1: 290 s) and still ends on G7 for
Region 6's C minor.

1. The cell alone (4 bars), on one SID on the left.
2. The descending bass G F Eb D and the cell thrown between left and right note by note (a hocket), 8 bars.
3. The upper bell D C D Bb (right), the tenor (left) and an arpeggio shimmer (right), 8 bars.
4. A canon of the cell, left and right a beat and a half apart. The two bells cross in a hemiola against the
   bar and never meet a semitone apart. The left adds the "ding, dong" in octaves. 8 bars.
5. "Gaily they ring", 8 bars: a singing pulse lead (left), a rising counter-line (right), interlocking chord
   arpeggios at two speeds (left 2 frames, right 3 frames), a tom on every downbeat, and an articulate
   root-octave-fifth bass.
6. The line low and dark on a filtered sawtooth (left), under the cell an octave up on a darker band-pass
   bell (right), 8 bars.
7. The line in canon a bar apart (left lead, right SID brass), reharmonised as Gm - Bb/F - Cm/Eb - D7sus4 -
   D7, 8 bars.
8. The cell walks around four SIDs, fades and slows into Ding Dong Merrily, 8 bars.

**Harmony.** The classic descending bass (Gm Gm/F Ebmaj7 D7) is used in the first half. The climax uses
Cm/Eb and a suspended dominant. The canon uses the brighter Bb/F.

**SID techniques per layer (candidate A, bell tower):**

- The bell is a square wave through a resonant band-pass filter that closes on every stroke. The filter
  belongs to SIDs 3 and 7, whose cutoff curves open the tower over each section. This is a struck bell made
  from plain SID features, with no ring modulation.
- The upper bell is a triangle struck with its own octave.
- The tenor and counter-lines are sawtooths whose filter swells on every note, with delayed vibrato.
- The arpeggios are pulse chords with breathing pulse width and an opening resonant low-pass. They run at
  2 and 3 frames per step, so the left and right arpeggios interlock at different speeds.
- The bass is a resonant pulse with a test-bit hard restart.
- The tom is one frame of noise and then a triangle that falls an octave onto the note.

**Expressive purpose.** The ostinato never stops. What evolves is how many SIDs ring it and where they
stand: one bell, then a hocket, then a canon, then a walk around the room. The climax adds song and drive,
and the low verse adds darkness, before the bells recede.

**Candidates.**

- A, bell tower (chosen): described above.
- B, arpeggio machine: 150 BPM (20 frames per beat). The cell and its upper third are one voice playing a
  one-frame two-tone arpeggio per note. It is driven by an octave-bouncing bass, noise hi-hats, a sustained
  one-frame chord with a filter sweep and a running sixteenth arpeggio.

Both verify cleanly. B measured slightly more effective SIDs (4.5-5.8 against 4.4-5.2). A was chosen
because the brief asks for resonant bells and evolving ostinati, and A's ostinato evolves in space and
counterpoint while B's stays one timbre throughout. A also keeps the tempo of the carol's tradition, and B's
hi-hat drive pulls it towards dance music. Select B with `SIDNOEL_BELLS=B` or by changing `BELLS`.

**Samples.** One `bell_f3` hit retuned to G3 on the first downbeat of each canon phrase in section 7.

## O Holy Night (Region 7, music/regions/r07_holynight.py)

The compositional structure the user liked is unchanged: aria on one SID in verse 1, the a cappella choirs
of verse 2, the full ensemble in refrain 2, and the solo "born" before the top. C major, A-flat, D-flat;
304 s. Changes for the new layout:

- The 32-foot pedal rank moved to the right (SID 5), so the cathedral pedal is no longer all on the left.
- The right halo arpeggio runs at 8 frames per step and the left at 11. They are now two speeds that
  interlock rather than one doubled shimmer. The halo is a triangle with a looping filter at 1700 Hz.
- Refrain 2 no longer doubles the tune and bass in octaves. Two counter-melodies move against the tune:
  lead 2 (left) in bars 1-8 and 17-24, then pluck (left) and vibraphone (right). This is the main source of
  the higher line count and the lower top-SID share.
- On the sockets, a triangle obbligato (SID 9) and an organ mixture arpeggio (SID 10) are optional.

Verse 1 remains 89% SID 4 by design: one SID singing alone.

## Silent Night (Region 10, music/regions/r10_return.py)

**Form.** 6/8, D-flat, 40 frames per beat; 155 s (1.0.1: 147 s). Intro, four verses and a goodnight. The
tune stays in Gruber's rhythm and is never decorated. Rubato at phrase ends uses `Block.tempo`.

**Harmony and development.**

- Verse 1: I-V7-IV with added sixths and ninths. A singing pulse voice (left) over a harp (right) and one
  held inner voice that moves by step.
- Verse 2: the tune crosses to a SID brass on the right whose filter swells on each note. A cello line
  answers in contrary motion on the left. The bass walks down by step (Db C Bb Ab Gb) under inversions and
  two secondary dominants (Bb7/D to E-flat minor, F7/A to B-flat minor).
- Verse 3: the tune sinks to the tenor (left). A descant two octaves above (right) rises to the high D-flat.
  The harmony borrows Abm7 - Db7b9 (ii-V of IV) and Gbm6 over the tonic pedal. A two-frame chord shimmer
  glows under the last line. SID 9 adds an optional falling-fourth bell figure.
- Verse 4: voice and harp again, then "sleep in heavenly peace" once more, slower, with the descant's last
  high D-flat.
- Goodnight: a music box plays the falling scale of Joy to the World and the right side answers a bar later
  an octave lower. The last chord dies away and a short silence releases every voice before Region 1.

**SID techniques.** The harp is one voice per chord: the wavetable breaks the chord in eighths and the
filter closes over the bar (`idiom.harp`). The bass uses a test-bit hard restart. The horn and cello use
filter swells and delayed vibrato, and the stars use a two-frame arpeggio shimmer.

**Expressive purpose.** Warmth and intimacy come from the side changes of the tune and the counter-line, and
from the harmony, not from added volume. No samples.

## Metrics against 1.0.1

Measured with `tools/multisid_report.py` on the rendered REU (30 s excerpts unless stated). "Top SID" is
the loudest SID's share of the signal. "Eff SIDs" is 1/sum(share^2). "L-R" is in dB under the model gains,
and a positive value means the left side is louder. "Lines" is the median/p90 number of independent lines.

| Carol | Excerpt | Lines 1.0.1 | Lines 1.0.2 | Top SID 1.0.1 | Top SID 1.0.2 | Eff 1.0.1 | Eff 1.0.2 | L-R 1.0.1 | L-R 1.0.2 |
|---|---|---|---|---|---|---|---|---|---|
| Jingle Bells | chorus 1 | 3.0/5 | 4.0/7 | SID4 61% | SID7 43% | 2.0 | 3.4 | +5.9 | +0.1 |
| Carol of the Bells | upper bell | 3.0/7 | 4.0/8 | SID4 34% | SID8 33% | 4.1 | 5.2 | +2.0 | -1.8 |
| O Holy Night | refrain 2 | 6.0/8 | 6.0/10 | SID4 59% | SID4 39% | 2.6 | 4.4 | +4.8 | +2.1 |
| Silent Night | verse 2 | 4.0/6 | 3.0/4 | SID4 61% | SID6 36% | 2.1 | 3.8 | +6.6 | -0.5 |

Other measurements:

- The plain-instrument share (instruments with no filter, PWM, wavetable or vibrato) fell in Jingle Bells
  from 59% to 27% and in Carol of the Bells from 43% to 36%.
- In O Holy Night refrain 2, the number of near-silent level cells fell from 60/234 to 19/247 and the peak
  rose from 0.71 to 0.81.
- The median line count of Silent Night fell from 4 to 3. The 1.0.1 count included octave doublings, and
  verses 1 and 4 are now deliberately sparse. Verse 3 is the densest.
- Carol of the Bells candidate B: upper bell 5.4 effective SIDs, climax 5.8, canon 4.5.

## Verification

Each region was rendered with `tools/render_stream.mjs` (4-bar windows): verified, 0 retries, 0 unallowed
discrepancies. `tools/check_attacks.py` reported 0 harsh starts. `tools/beating_check.py` reported 0
episodes, except for the six short flags in Region 7.

Three tool changes were needed:

- `tools/render_fidelity.py` read pattern lengths written as floats (1/7 beat in the swung grid) as slightly
  short, so a pattern repeated one extra entry and the oracle reported a wrong ADSR at the next section.
  Lengths are now converted with `limit_denominator(4096)`. A new test,
  `test_oracle_seventh_beat_grid_fills_the_section_exactly`, fails without the fix.
- `tools/score_checks.check_grid` accepted only quarter-beat onsets. Written swing places notes on fourteenths
  of a beat (two frames at 28 frames per beat), so the check now also accepts that grid. A test checks that
  4/7 and 3/7 eighths pass and a fifth of a beat still fails.
- `tools/analyze_score.silent_instruments` now also leaves out unpitched drums: noise without a wavetable,
  or a wavetable whose every step is noise or a fixed pitch. Their written note is only a trigger, so a brush
  written as C3 is not a minor ninth against a D-flat. Without this, Region 1 counted 157 harmony clashes, all
  between drums and pitched voices. A test checks that a pitched instrument with the same written note still
  counts as a clash.

Three test and build fixes came out of the CI run:

- `tests/fixtures/carols.json`: the Jingle Bells golden melody now reads `r01_embers.CHORUS`. The old
  constant `JB` no longer exists. The chorus has exactly the same intervals and durations as the old golden
  entry, because swing is applied when the line is placed, not in the constant. The verse ("Dashing through the
  snow", `r01_embers.VERSE`) is a new golden entry, and `test_known_melodic_facts` checks its opening.
- `music/kit.emit` writes instruments grouped by region (shared first, then `r01_` to `r10_`), each group in
  definition order. Region modules register their instruments on import, so a test that imported Region 10
  before the cycle fixture changed the instrument order and failed `test_cycle_build_is_deterministic`.
- `tests/test_kit_idioms.py::test_emit_writes_score_and_voice_delay` resets the sampler schedule first.
  Sampler hits scheduled by region modules imported in earlier tests otherwise outlived their blocks.

Test state: lint passes, and the music and tool tests (test_carols, test_score, test_kit_idioms,
test_instrument_builders, test_region_metrics, test_legato_levels, test_tempo_blocks, test_expr,
test_render_fidelity, test_analysis_tools, test_digi) pass: 182 tests. The full `./build.sh ci` run was
stopped because `tests/test_song_skip.py` hung (another agent's area). `test_seek_table` fails against the
stale `build/cycle.reu` until the next full render.

## Phase-2 notes

- SIDs 1, 5 and 8 used to play at reduced volume. Regions 2-4, 6, 8 and 9 are not rewritten yet, so their
  balance changed with the new layout and needs checking when they are rewritten.
- The filter owners of SIDs 3 and 7 are new. A filter holds its last cutoff while its owner is silent, so a
  region inherits the previous region's cutoff on these SIDs until its own owner plays. Region 5 gives the
  Ding Dong parts on these SIDs an open low-pass for this reason.
- Swing must be written into the score (`idiom.swing`) because SIDWave's swing ignores the frame-grid tempo.
  Swung blocks need 28 or 56 frames per beat, and a ritardando inside a swung block breaks the frame grid, so
  the Jingle Bells tag is straight.

## Open questions for a human listener

1. Jingle Bells: does the 16 + 12 frame swing feel gentle or lopsided? Is the walking bass's one-frame noise
   kick audible as a kick or only as a click?
2. Jingle Bells: with the tune always on the right and the answers on the left, does the dialogue read as
   conversation, or does the right side feel like the "main" speaker?
3. Carol of the Bells: does the band-pass square read as a bell? It may sound like a wood block if the
   resonance is too low or the filter closes too fast.
4. Carol of the Bells: in the canon a beat and a half apart, is the cell still recognisable, or does it blur?
5. O Holy Night: do the refrain-2 counter-melodies add grandeur, or do they compete with the tune at the top?
6. Silent Night: is verse 1 warm enough with only voice, harp and one inner line? Is the descant's high
   D-flat in verse 3 too bright for "intimate"?
7. All carols: with every SID at volume 15, is anything too loud on the C64U, and is the SID 9-10 material
   audible enough to be worth its place?
