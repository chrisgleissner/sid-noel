# Reference carols, release 1.0.2 (phase 1, revision 2)

## Summary

Four carols were rewritten as the reference for the 1.0.2 sound: Jingle Bells (Region 1), Carol of the Bells
(Region 5), O Holy Night (Region 7, form kept) and Silent Night (Region 10). They use a new SID layout. All eight
UltiSIDs play at chip volume 15 for the whole cycle, and each has its own filter. SIDs 1-4 are panned left and
SIDs 5-8 right. The socket SIDs 9-10 carry only optional lines.

Revision 2 applies the independent review in `docs/reviews/reference-1.0.2-review.md` (saved verbatim). The
section "Response to the review" lists each point, what changed, and the two points handled differently.

- Every rendered region verifies against the score: 0 unallowed discrepancies, 0 routing problems and 0 harsh
  note starts. Regions 1, 5 and 10 have 0 beating episodes. Region 7 has six short vibrato flags; the longest is
  0.9 s, between the aria and counter B in refrain 2.
- The loudest SID's share of the measured excerpts is 28-54%, against 34-61% in 1.0.1. The effective number of SIDs
  is 2.8-5.1, against 2.0-4.1. The left/right difference is -2.2 to +0.6 dB, against +2.0 to +6.6 dB (left-heavy).
  The excerpts are chorus 1, the upper-bell section, refrain 2 and Silent Night verse 2.
- Jingle Bells and Carol of the Bells each keep two candidate arrangements, switchable by a module constant or
  an environment variable. Candidate A is chosen for both; the reasons are given below.
- Samples are used only in exposed moments: two sleigh-bell shakes in Jingle Bells and three retuned bell hits in
  Carol of the Bells, at volume 30-36. On the shipped mixer, volume 32 is about 7 dB below the full SID mix. The hits
  are marked `SAMPLE HOOK` and carry no part. O Holy Night and Silent Night use none. The previews cannot play
  sampler hits yet, so the WAVs are SID-only.
- Nobody has listened to these renders. Every statement about sound below comes from the score, the render
  oracle and the metrics, not from hearing.

Open questions for a human listener are at the end.

Preview WAVs (SID-only, model gains Left 3 / Right 3):

- `build/ref102/r01.wav` (Jingle Bells, candidate A, Deck the Halls in the middle)
- `build/ref102/r05.wav` (Carol of the Bells, candidate A, then Ding Dong Merrily)
- `build/ref102/r07.wav` (O Holy Night)
- `build/ref102/r10.wav` (Silent Night)

## SID layout and levels (music/instruments.py)

| SID | Side | Filter owner, routing | Main use in the reference carols |
|---|---|---|---|
| 1 | L | voice 1, channels 1-3 | left arpeggios and chord glow |
| 2 | L | voice 6, channel 3 | wind: left counter-melodies |
| 3 | L | voice 7, channel 1 (new) | pluckL2: left bell, xylophone |
| 4 | L | voice 10, channel 1 | lead, bass |
| 5 | R | voice 13, channels 1-3 | right arpeggios, stabs, harp, 32-foot pedal |
| 6 | R | voice 18, channel 3 | brass: right tune or counter-melody |
| 7 | R | voice 19, channel 1 (new) | pluckR2: right bell, choir chord |
| 8 | R | voice 22, channels 1-3 | bass, harp, 16-foot pedal |
| 9, 10 | socket | none | optional independent lines only |

In 1.0.1 the SID volumes differed by region (SID 1 and SID 5 at 5, SID 8 at 10). The chip volume now stays at 15
for the whole cycle, so the DC step of a volume change never happens. Balance is set by voice levels (`LEVELS`)
and by filters. The SID 9 unison copy of the right pad (kit.py) was removed.

## Jingle Bells (Region 1, music/regions/r01_embers.py)

**Form.** The region runs 208 s (1.0.1: 201 s) in D-flat major:

- intro (4 bars), verse 1, chorus 1;
- Deck the Halls (16 bars, the 1.0.1 arrangement);
- verse 2, chorus 2;
- a coda with "jingle all the way" twice, the second time slower, ending on a suspended E-flat dominant that
  Region 2's A-flat resolves.

**Harmony.** Verse 1 stays on I for three bars and reaches IV on "sleigh" (bar 4) in both halves. Verse 2 is
reharmonised: Gbmaj7, Bb7 and the ii-V chain Ebm7-Ab7. Chorus 2 has a falling bass (Db C Bb Ab, Gb Gbm6).

**Layers (candidate A, swing band, 28 frames per beat, eighths swung 18 + 10 frames):**

- **Bass:** in verse 1 it plays in two (half notes, root and fifth). Later it walks in quarters (root, third, fifth,
  sixth, octave) with a chromatic approach to each chord. The notes on beats 1 and 3 start with one frame of noise,
  so the kick lives on the bass voice and follows the metre. A test-bit hard restart keeps every attack clean.
- **Comp:** brushes on two and four. Off-beat stabs are one-frame chords through a resonant high-pass that rises,
  so they bite but leave the low end to the bass. The coda's stabs use a closing low-pass.
- **Tune, always on the right:**
  - verse 1: a narrow pulse that opens on every note (a "wah" of pulse width) after a breath of noise;
  - choruses: a three-step wave sequence on every attack (noise, sawtooth an octave up, then a square that narrows);
  - verse 2: slurred, with glides into the leaps, on a pulse whose breath runs across the notes.
- **Answers, always on the left:**
  - verse 1: a woodblock xylophone (noise click, then a narrowing pulse) in the bars where the tune holds;
  - chorus 1: a slide-trombone counter-melody;
  - verse 2: a descant four levels under the tune, then the trombone imitating the tune a bar later, an octave
    below;
  - chorus 2: a hand-written counter-melody built from the tune's repeated-note motif, with rests, slurs (legato)
    and a glide.
- **Chord glow (left):** a triangle chord at two frames per tone, quiet. In chorus 2 it becomes a one-frame chord.
- **Entries before the chorus:** the sleigh bells and a trombone walk-up arrive in the last two bars of verse 1.

**Candidates.** A, the swing band, is chosen over B, the chip-pop band: 125 BPM, straight eighths, an
octave-bouncing resonant bass, kick and snare on one voice, hi-hats. The brief asks for a gentle swing, and B reads
as generic chip-pop at this tempo. To hear B, set `SIDNOEL_JINGLE=B` or change `JINGLE`.

**Samples.** Real sleigh shakes on the intro's pickup into verse 1 and on the final D-flat, at volume 30.

## Carol of the Bells (Region 5, music/regions/r05_bells.py)

**Form.** 60 bars of 3/4, about 86 s at 125 BPM, then Ding Dong Merrily on High (the 1.0.1 arrangement, kept for
phase 1). The region lasts 289 s and still ends on G7 for Region 6's C minor.

The eight sections last 4, 6, 10, 8, 8, 6, 10 and 8 bars. The 4-bar descending bass loop runs on across the
section edges, so the harmony does not restart with each section. Entries overlap the edges: the upper bell enters
two bars early, and the tom rolls into the climax. The levels rise in one crescendo, dip once in the low verse,
reach their top in the second climax, and fall in the last section.

1. The cell alone on one SID (left); the band-pass opens bar by bar.
2. The descending bass; the cell rung by whole bars, left then right.
3. The cell rung by pairs of bars (two left, one right), so it changes sides against the bass loop. The upper bell
   (right), the tenor (left) and glass arpeggios (right) join.
4. A canon of the cell. The answer comes a beat and a half later, an octave up, on a darker and quieter bell, in a
   hemiola against the bar. The "ding, dong" plays on the left.
5. "Gaily they ring": a wave-sequenced lead (triangle, square and sawtooth in a loop) with a rising counter-line.
   Two arpeggios interlock: a one-frame chord on the left and three frames per tone on the right. A tom plays on
   every downbeat, over an articulate root-octave-fifth bass.
6. The line low and dark on the tenor sawtooth, under the cell an octave up.
7. The line in canon a bar apart (left lead, right brass), reharmonised (Gm Bb/F Cm/Eb D7sus4). The bells fall
   silent for the first time at the cadence (D7sus4 - D7 - Gm).
8. The cell walks around four SIDs note by note, fades and slows into Ding Dong Merrily.

**Sounds.**

- **Bell:** a square through a resonant band-pass that closes slowly after every stroke. The sustain is 6 under a
  long release, so the stroke is followed by a hum rather than a knock. No ring modulation is used.
- **Upper bell:** a triangle struck with its twelfth (+19), not the octave the other carols use.
- **Tenor:** a sawtooth through a resonant band-pass that sweeps up and down in a loop, like a slow vowel.
- **Arpeggios:** a square chord through a fixed resonant band-pass, which sounds glassy.
- **Bass:** a sawtooth through a closing resonant low-pass, with a test-bit hard restart.

**Candidates.** A, the bell tower, is chosen over B, the arpeggio machine: 150 BPM, the cell and its upper third
as one-frame two-tone arpeggios, a hi-hat drive. In revision 1, B measured slightly more effective SIDs. A was
chosen because its ostinato evolves in space and counterpoint while B stays one timbre throughout. B's hi-hat drive
also pulls the carol towards dance music. To hear B, set `SIDNOEL_BELLS=B` or change `BELLS`.

**Samples.** A real bell (`bell_f3` retuned to G3) plays at three exposed places: the last bar of the lone cell
(volume 36), the downbeat of the low verse (34) and the fading walk (30).

## O Holy Night (Region 7, music/regions/r07_holynight.py)

The structure the user liked is unchanged: aria and accompaniment in verse 1, the a cappella choirs of verse 2, the
full sound in refrain 2, and the solo "born" before the top. The keys are C major, A-flat, then D-flat; the region
lasts 304 s.

- **Verse 1:** the harp answers from SID 8 (right) while the aria sings on SID 4 (left). In 1.0.1, 89% of the signal
  was on SID 4; it is now 52%.
- **Refrain 1 and 2 choir:** one SID voice, a one-frame sawtooth chord whose resonant filter swells over each chord
  (SID 7), instead of three held sawtooth voices.
- **Halo:** sixteenths on the left (11 frames per tone, rising and falling) against eighths on the right (22 frames
  per tone, falling). The two speeds are commensurate with the 22-frame eighth, so they do not drift against each
  other.
- **Refrain 2 has six lines** instead of eleven:
  1. the tune, on top;
  2. counter A (right): a brass whose narrow pulse opens on every note and glides into it;
  3. counter B (left, from bar 9): a bowed sawtooth with slurred groups;
  4. the choir chord;
  5. the halo;
  6. the pedal: 16-foot rank on SID 8, 32-foot rank on SID 5.

  The two counter-melodies are hand-written from the tune's own motifs, with rests. Counter A uses the turn of
  "fall on your knees" (G F# G, E D) and the rising fourth. Counter B uses the D-C sigh of "divine", repeated in
  bars 17-18. Timpani mark the cadences. Everything except the halo stays below the tune. The optional SID 10 organ
  mixture stays 6 or more levels under the tune.

## Silent Night (Region 10, music/regions/r10_return.py)

6/8 in D-flat, 40 frames per beat; 155 s. Intro, four verses and a goodnight. The tune is never decorated, and
rubato at phrase ends uses `Block.tempo`.

- **Harp:** every string is plucked. Each eighth is a new gate, and the square's filter closes after each pluck.
  Previously one gate covered a whole chord, so the later notes had no attack.
- **Slurs:** the tune's dotted turns ("Si-i-lent", "ho-o-ly") are sung legato in every verse. The later notes of
  each group are played by a legato twin of the instrument, which holds the gate.
- **Verse 1:** a pulse voice (left) that thins slowly on held notes, over the harp (right) and one inner voice.
- **Verse 2:** the tune on the right, on a pulse through a resonant low-pass. The filter opens over the phrase and
  does not restart with each note. The level is capped at 12. A cello answers in contrary motion. The bass walks
  down under inversions and two secondary dominants.
- **Verse 3:** the tenor tune (left). The harp plays below it (Gb2-Eb3, right) and the bass is also on the right. A
  descant floats above, four or more levels under the tune. The harmony borrows Abm7 - Db7b9 and Gbm6. A one-frame
  chord through a high-pass glows under the last line.
- **Verse 4:** verse 2's cello returns in the second half, and the verse closes on verse 3's Gbm6 over the tonic
  pedal. Then "sleep in heavenly peace" once more, slower.
- **Goodnight:** a music box (a two-octave pulse tine, then a triangle) plays Joy to the World's falling scale. The
  stars end in a closing low-pass.

## Response to the review

Each item from `docs/reviews/reference-1.0.2-review.md`:

**Jingle Bells**

1. Done: `V_PROG1` is now Db:12 Gb:4 in both halves. Verse 2 keeps its Gbmaj7 colour.
2. Done: a quarter-note walk with passing and approach tones, a two-feel in verse 1, and the kick on beats 1 and 3.
3. Done: the canon moved an octave below the tune, on the trombone.
4. Done, and both layers were dropped instead of one. The sixteenth runs sat in the tune's register. The SID 10
   line was `counter_line()` filler, which the review's third principle rules out. Chorus 2 has a hand-written
   counter-melody instead. The swing is now 18 + 10 frames.
5. Done: the samples moved to the intro pickup and the final D-flat, at volume 30.

**Carol of the Bells**

1. Done: sections of 4/6/10/8/8/6/10/8 bars, the bass loop running across the edges, overlapping entries and one
   crescendo.
2. Done: the cell is rung by whole bars, then by pairs of bars. Note-by-note hocket is kept only for the last
   section.
3. Done: the canon answers on the darker bell, an octave up, at level 8.
4. Done: sustain 6, a long release and a slower band-pass closure. The upper bell has a +19 strike.
5. Done: the bell samples moved to three exposed places.

**O Holy Night**

1. Done: refrain 2 has six lines and two hand-written counter-melodies.
2. Done: the soprano counter-line and the obbligato were removed. Everything except the halo is below the tune.
3. Done in both refrains: the choir is one voice, a one-frame arpeggio with a filter swell. Verse 2's three-voice
   centre choir is kept, because that verse is an a cappella choir by design and the review did not cite it.
4. Done: the halos run at 11 and 22 frames per tone, in contrary shapes.
5. Done: the harp moved to SID 8.

**Silent Night**

1. Done: verse 4 brings back the cello and the Gbm6 colour.
2. Done: the brass level is capped at 12. Its filter is not reset on each note, and its slurs are legato.
3. Done: the harp plays below the tenor, and the descant is at level 8 or lower.
4. Done by re-gating every note, as the review suggested, rather than writing a deliberately slow wavetable
   arpeggio.
5. Done: slurs (legato) are used in all four verses.

**Principles**

1. Each carol now has its own palette:
   - Region 1: pulse-width "wah" lead, wave-sequenced bells, woodblock xylophone, slide trombone, high-pass "chick"
     stabs, triangle chord glow.
   - Region 5: humming band-pass bell, twelfth-struck bell, band-pass vowel tenor, looping wave-sequence lead,
     glass arpeggios, sawtooth bass.
   - Region 7: opening-pulse brass with glide, bowed sawtooth, one-frame sawtooth choir.
   - Region 10: plucked harp, thinning voice, non-resetting filter brass, high-pass glitter, pulse-tine music box.

   The octave-strike triangle and the sawtooth filter swell no longer appear in more than one of these carols. The
   octave strike remains only in Deck the Halls, Ding Dong Merrily and the R1 glockenspiel (pulse first frame).
2. SID techniques now in the foreground:
   - one-frame chords: Region 1 stabs and chorus-2 glow, Region 5 climax, Region 7 choir, Region 10 stars;
   - high-pass: Region 1 stabs, Region 10 stars;
   - pulse-width sweeps: Region 1 lead, xylophone, trombone and bells; Region 7 brass; Region 10 voice;
   - legato: Region 1 chorus-2 counter, Region 7 counter B, Region 10 tunes;
   - multi-step wave sequences: Region 1 bells, Region 5 lead;
   - portamento: Region 1 glides, Region 7 brass and aria.
3. Done: the counter-melodies of Region 1 chorus 2 and Region 7 refrain 2 are hand-written. `counter_line()`
   remains for the inner answering lines: Region 1 chorus 1, Region 7 refrain 1 and verse 2, the Region 10 cello.
4. Done: the tune is the top prominent line at the climaxes of all four carols.
5. Done in Region 5 (section lengths, loop across edges) and Region 1 (early entries, samples at exposed moments).
   Regions 7 and 10 keep the hymn's verse and refrain blocks: the forms are the songs' own, and O Holy Night's form
   is fixed by the user.

## Metrics against 1.0.1

Measured with `tools/multisid_report.py` on the rendered REU (30 s excerpts). "Top SID" is the loudest SID's share
of the signal. "Eff" is the effective number of SIDs, 1/sum(share^2). "L-R" is the left/right difference in dB
under the model gains; a positive value means the left side is louder. "Lines" is the median/p90 number of
independent lines over the whole carol.

| Carol | Excerpt | Lines 1.0.1 | Lines 1.0.2 | Top SID 1.0.1 | Top SID 1.0.2 | Eff 1.0.1 | Eff 1.0.2 | L-R 1.0.1 | L-R 1.0.2 |
|---|---|---|---|---|---|---|---|---|---|
| Jingle Bells | chorus 1 | 3.0/5 | 4.0/6 | SID4 61% | SID7 44% | 2.0 | 3.3 | +5.9 | +0.6 |
| Carol of the Bells | upper bell | 3.0/7 | 4.0/8 | SID4 34% | SID7 28% | 4.1 | 5.1 | +2.0 | -2.2 |
| O Holy Night | refrain 2 | 6.0/8 | 6.0/8 | SID4 59% | SID4 31% | 2.6 | 4.6 | +4.8 | -1.6 |
| Silent Night | verse 2 | 4.0/6 | 3.0/5 | SID4 61% | SID6 54% | 2.1 | 2.8 | +6.6 | -1.9 |

Other excerpts (1.0.2):

- **Jingle Bells:** verse 1 has SID 6 (the tune) at 66% and 2.1 effective SIDs, a sparse two-feel by design.
  Verse 2 has 3.0 effective SIDs and chorus 2 has 3.4.
- **Carol of the Bells:** the canon has 5.0 effective SIDs, climax 1 has 4.0 and climax 2 has 3.8. The lead holds
  about 40% in both climaxes.
- **O Holy Night:** verse 1 has 2.4 effective SIDs (SID 4 at 52%, 1.0.1: 89%). Refrain 1 has 3.0.
- **Silent Night:** verse 1 has 2.5 effective SIDs, verse 3 has 2.4 (SID 4, the tenor, at 59%) and verse 4 has 2.9.

The plain-instrument share (notes on instruments with no filter, pulse-width modulation, wavetable or vibrato) is
35% in Jingle Bells, 39% in Carol of the Bells, 11% in O Holy Night and 20% in Silent Night. In 1.0.1 it was 59%,
43%, 7% and 78%. The remaining plain notes are mostly the SID drums, the Deck the Halls and Ding Dong arrangements,
the descant and the cello.

Harmony clashes (minor seconds or ninths of half a beat or more) per region: 28 in Region 1, 23 in Region 5, 12 in
Region 7 and 10 in Region 10. The budget is 32. The Region 1 clashes are mostly the walking bass's chromatic
approach notes against the tune.

## Verification and tool changes

Each region was rendered with `tools/render_stream.mjs` (4-bar windows) and passed: windows verified, 0
discrepancies, 0 routing problems. `tools/check_attacks.py` reported 0 harsh starts and `tools/beating_check.py`
reported the counts in the summary. The music and tool tests pass: lint, plus test_carols, test_score,
test_kit_idioms, test_instrument_builders, test_region_metrics, test_legato_levels, test_tempo_blocks, test_expr,
test_render_fidelity, test_analysis_tools and test_digi. The full `./build.sh ci` hangs in
`tests/test_song_skip.py`, which belongs to another agent's area. `test_seek_table` fails against the stale
`build/cycle.reu` until the next full render.

Tool and test changes in this phase:

- `tools/render_fidelity.py`: pattern lengths written as floats, such as 1/7 beat, are converted exactly with
  `limit_denominator(4096)`. Before this change, a pattern looked slightly short and repeated one extra entry. A
  test covers it.
- `tools/score_checks.check_grid`: notes on whole frames at 28 frames per beat (a 28th of a beat) are accepted,
  which covers written swing. A test checks that 18 + 10 frame eighths pass and that a fifth of a beat still fails.
- `tools/analyze_score`: unpitched drums no longer take part in the harmony-clash check, because their written
  note is only a trigger. A test covers it.
- `music/kit.emit`: instruments are written in region order, so the score does not depend on which module a
  process imported first. `test_cycle_build_is_deterministic` had failed when a test imported Region 10 first.
- `music/kit._map_notes`, `idiom.tag` and `idiom.swing`: slur marks are passed through.
- `idiom.slur`: a new helper that resolves "( ... )" groups into legato twins `<inst>_lg`. `Block.line` drops the
  paren marks, so they must be resolved before the line reaches it. A test covers it.
- `tests/fixtures/carols.json`: the Jingle Bells golden melody reads `r01_embers.CHORUS`, which has the same notes
  as the old golden entry. The verse is a new golden entry.
- `tests/test_kit_idioms.py`: the emit test resets the sampler schedule first.

## Phase 2: the other fourteen carols

Each region was verified with a short render (windows verified, 0 discrepancies, 0 routing problems), 0 harsh
starts, 0 beating episodes (Region 3 only at the intended unison of its stretto), at most 32 harmony clashes, and
the music tests. Nobody has listened to these arrangements yet.

### Deck the Halls (Region 1)

A Renaissance dance band at 125 BPM after Jingle Bells. A shawm (fast PWM, one grace frame from a semitone below,
low-pass) sings the tune; the "fa la la" is answered by a recorder with a wave-table trill a third below. A lute
plucks, a sackbut walks without chromatic approach notes, a pulse drone flips a fifth every frame on SID 8, a tabor
keeps time. A real tambourine opens the 2-bar intro; the last "fa la la" bar slows to Jingle Bells' tempo.

### Good King Wenceslas (Region 2)

A folk band by the fire at 83 BPM. Verse 1 on a fiddle. Verse 2 is the dialogue: the king on a concertina an octave
down on the left, the page on a whistle an octave up on the right, one-frame glint arpeggios on SID 5. Verse 3 is a
19-bar canon, the follower two bars behind on the concertina an octave lower. A real guitar note opens the region.

### O Tannenbaum (Region 2)

An intimate 3/4 waltz at 94 BPM. Verse 1 on a dulcimer with a written tremolo (repeated sixteenths, because a
gate-off wave table is not allowed by the render check). Verse 2 gives the tune to a legato cello in the tenor with
a glide and a hand-written dulcimer counter-line. Verse 3 gives it to a violin over the cello and tremolo chords.
The coda ends on C7 for Region 3's F.

### The First Noel (Region 3)

Canons, stretto and closing swell are kept. Only sound and balance changed: the viols on SIDs 3 and 7 have their
own low-pass with a bow bite, a slow vibrato that only long notes reach, and the sackbut has a short blat. The
1.0.1 opening solo was removed so that Hark! fits within the region's length.

### Hark! the Herald Angels Sing (Region 3)

An uplifting chorale with a gospel lilt at 94 BPM. A singer scoops into long notes; backing singers answer the
lines. A Leslie organ is a one-frame chord with fast vibrato, the bass walks, chords chop on two and four, claps
join from line 4. The amen is plagal and ends on F7 for Region 4's B-flat.

### We Wish You a Merry Christmas (Region 4)

The 5/4 hocket is kept and rebalanced for volume 15: the arpeggios on SIDs 1, 5 and 8 are 2 to 3 levels quieter,
and the right arpeggio has a darker resonant filter of its own.

### Jolly Old Saint Nicholas (Region 4)

Two verses in its own 4/4 at 83 BPM replace the G Dorian interlude and the augmentation. A toy piano with a sharp
hammer frame, the "secret" lines whispered on a breath through a high-pass, a low bassoon with comic glides under a
hand-written toy-piano answer, staccato tiptoe bass, pizzicato chords, tick-tock percussion. A real wood block
opens it.

### Ding Dong Merrily on High (Region 5)

Change ringing frames it: six bells in rounds and Plain Hunt, odd bells left and even bells right, on a combined
triangle-sawtooth clang. A clarion sings the tune with a slurred Gloria; Wood's alto and tenor have their own
timbres; the bass bounces in octaves. A quiet recorder stanza runs its Gloria in canon a bar later a fourth lower;
the last stanza has a three-voice Gloria. A real handbell sounds on the peal's first stroke.

### God Rest Ye Merry, Gentlemen (Region 6)

The very deep plucked bass and the hard-synced reed with its fixed formant are kept. Mystery comes from a
band-pass noise wind that turns slowly in the dark intro and in verse 3 (where the tune moves to the bass), and from
one real chime. Momentum comes from interlocking one-frame off-beat chords (left on 1-and and 3-and, right on 2-and
and 4-and) and a hand-written viol counter-line of falling tetrachords in verses 2 and 4, with the tempo pushed
from 94 to 107 and 125 BPM. The drones are quieter for volume 15. The coda ends on G7 for Region 7's C.

### I Saw Three Ships (Region 6)

A buoyant 6/8 jig played three times: fiddle, bodhran, and a reedy accordion (fast PWM) on the after-beats. From
the second time a tin whistle sings the folk "seconds" a third below; the fiddle's last time has Irish cuts (two
frames from a tone above) on its longer notes. A real tambourine marks the first beat.

### Angels We Have Heard on High (Region 8)

Radiant counterpoint and an instrumental dialogue at 83 BPM. The seraph is a breathing square through an airy
high-pass; a band-pass viola, a narrowing cornett and a sparkling glass pass the Gloria melisma bar by bar
(stanzas 1 and 3) and from stanza 2 run it in canon below the tune: a bar later a fourth lower, and in the last
stanza a second follower two bars later a seventh lower. One-frame halo chords left and right, harps, a walking
pizzicato bass, and timpani that fall a fifth onto each note. Stanza 2 gives the verse to the viola with the
seraph's echoes; stanza 3 is quiet, with the glass; stanza 4 is faster and full. The seraph uses a low-pass
instrument in the intro and coda so that SID 6's filter mode matches what the neighbouring regions expect. Real
crotales sound on the coda's first chord, which turns to Eb7 for Region 9.

### O Come, All Ye Faithful (Region 9)

The majestic climax. The organ ranks and the two choirs are kept; passing tones are now reharmonised (C7/E - Fm -
Eb/G - Ab under "joyful and triumphant"), and the left choir's canon sings only in verse 2. Two trumpets with a rip
up a fourth call fanfares in verses 2 and 3 and hold the refrain's last chord under the choirs. Verse 3 adds a
trompette-en-chamade stop an octave above the tune (its low-pass opens on every note) and timpani falling a fourth;
the last refrain broadens and a real choir "ooh" (with a fade) swells under "Christ the Lord". The clash count fell
from 64 in the first draft to 5.

### Away in a Manger (Region 9)

Tender chamber music at 75 BPM in 3/4: a triangle flute with the tune, a square clarinet with its own hand-written
alto line, a cello bass sung legato in two-bar slurs, a plucked harp. A real harp note opens it. The second half
returns with the voices exchanged (the clarinet has the tune, the flute floats above it four levels quieter) and
ends on Ab7 for Region 10's D-flat.

### Joy to the World (Region 10)

New after Silent Night, which is unchanged: restrained but unmistakable optimism in 2/4 at 83 BPM, D-flat, hymn
harmony and no climax. A real glockenspiel note and a one-frame shining chord through SID 8's low-pass open it.
Verse 1: a reed pipe whose low-pass opens on each note, a plucked bass walking in quarters, guitar after-beats.
Verse 2: a flugelhorn (a sawtooth whose low-pass swells into the note) takes the tune, a glass bell answers the
falling scale a bar later an octave up, the cello imitates "and heaven and nature sing" a beat ahead and a third
below (after Mason), two soft inner horns fill the harmony, and the last line broadens into the music-box
goodnight. The goodnight's falling scale now recalls the carol just heard. Region 10 grew to 209 s.

## Phase-2 notes

- All regions are now arranged for 1.0.2. Their levels were set for the layout in which SIDs 1, 5 and 8 are louder.
- A filter holds its last setting while its owner voice is silent. A region therefore inherits the previous
  region's filter type and cutoff until its own owner plays. A region render's lead-in expects low-pass, so
  Regions 1 and 10 end their high-pass parts with a closing low-pass instrument (`r01_stab_end`, `r10_stars_end`).
- Noise and strike pitches in wavetables must stay at or below Bb7. Relative noise pitches on high notes fail, so
  noise clicks use fixed pitches.
- Swing must be written into the score (`idiom.swing`) and needs 28 or 56 frames per beat. A ritardando inside a
  swung block breaks the frame grid, so the Jingle Bells tag is straight.

## Open questions for a human listener

1. Jingle Bells: does the 18 + 10 frame swing feel gentle? Are the noise kicks on 1 and 3 heard as a kick or
   as a click? Does the high-pass "chick" sound like a comp, or is it too thin?
2. Carol of the Bells: does the humming band-pass square read as a bell now, or still as a wood block? Is the
   pause of the bells at the second cadence effective?
3. O Holy Night: with six lines instead of eleven, does refrain 2 still have the grandeur the user liked? Is the
   aria's 0.9 s of vibrato beating against counter B audible?
4. Silent Night: do the legato turns sound sung or smeared? Is the plucked harp too busy for "intimate"?
5. All: are the sleigh and bell samples at volume 30-36 audible without standing out? Is anything too loud with
   every SID at volume 15?
