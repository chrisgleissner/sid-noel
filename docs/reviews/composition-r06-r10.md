# Composition review: Regions 6-10 (Wassail, Holy Night, Gloria, Faithful, Return)

Reviewer stance: adversarial. The bar is the user's: "a very advanced composition skill and an ease at
instrumentation that is evidence of decades of compositional training and a refined ear ... they must be able to
dream of Christmas and feel like they are riding along with the reindeers in supreme heights", plus "nothing
trite, nothing kitschy", "excel in its contrasts", "a showcase of what the C64 SID can accomplish", and the
per-region characters in `music/ROADMAP.md`.

Material: `music/regions/r06_wassail.py` .. `r10_return.py`, NOTES-r06..r09, `music/kit.py`,
`music/instruments.py`, the host previews `build/region-06.wav` .. `region-09.wav`, and `build/region-10.wav`
(rendered for this review with `cycle.py 10`, `render_stream.mjs` and `preview.py`, as in
`docs/briefs/regions.md`). `build/cycle.wav` did not exist (no `build/logs/preview-cycle.done`), so the seams
between regions are judged from the region previews and the score, not from a continuous render.

Bar numbers are counted from 1 inside each block (`P.block` name). "Beat" positions are block-relative.

## 1. Summary

Regions 6-10 are competent, correct and recognisable, and they are not yet at the user's bar. The carols are
quoted accurately and every one is identifiable within a bar or two. The problem is not identity, it is
**sameness**: of form, of orchestration recipe, of harmonic colour, of dynamic level and of register.

1. **Three regions share one template.** Regions 6, 8 and 9 have the same form (snow-motif intro, carol A,
   carol B, short interlude, carol B reharmonised, carol A reharmonised as the climax, snow-motif outro). Regions
   8 and 9 even share the block lengths (6 / 21 / 17 / 5 or 4 / 17 / 23 or 21 / 6 bars), the instrument relay
   (verse on `lead2`, middle phrase on the flute an octave up, refrain on `lead`/`brass`), the backbeat brushes
   (`"r:1 w:1 r:1 w:1"`), and a character-for-character identical shaker line (`"z:0.5 r:0.5 z:0.5 z:0.5 r:1"`
   in `r08-midnight2` and `r09-manger2`). A listener hears the same five-minute shape three times in fifteen
   minutes.
2. **The level never moves.** Measured median level per carol block (excluding the preview's start transient)
   sits between -38 and -33.5 dB in every region; the 10 s loudness contour of each region spans about 4 dB
   between intro and outro. There is no real pianissimo and no real arrival. This is the single strongest
   "MIDI" symptom left.
3. **Region 7 is not the peak.** "knees" (the designated climax of the cycle) measures -34.1 dB median and
   -32.6 dB in its loudest 10 s window. `r08-angels2` reaches -31.8 dB and `r09-faithful2` -31.3 dB. The
   melody in "knees" is also the *least* audible of any carol block in Regions 6-9 (melody salience 0.26,
   see section 2). The peak of the cycle is currently the Adeste tutti in Region 9.
4. **The characters in ROADMAP.md are not realised.** Region 6 is meant to have "a very deep bass line": its
   bass is in octave 2 (Eb2, 78 Hz) like every other region, and its 30-100 Hz share (9-12 %) is no higher than
   Region 7's or 9's. Region 7 is meant to begin as "a solo recital": its verse opens with nine roles. Region 8
   is meant to be "spherical and sublime": it is the busiest region of the five, with backbeat brushes and
   sixteenth shakers, and has no more high-frequency air than Region 6.
5. **The mix is crowded in one octave.** In every carol block 41-61 % of the energy lies between 300 and
   800 Hz, and less than 6 % lies above 2 kHz. Melody, arpeggios (`Ab3-Eb5`), pads (`Ab3-Ab4`) and the
   counter-lines all live in octave 4. Nothing flies. The "supreme heights" image needs register above C6 and
   space below the melody, and neither exists for more than a few beats.
6. **The SID is under-used.** No ring modulation, no hard sync, no band-pass or high-pass filter, no combined
   waveforms, no resonance above 6, no filter motion on SIDs 2, 4 and 6 (`fcurve` is only ever applied to
   sid1/sid5/sid8, in the same rise-and-fall arch in every block). The roles `atmos`, `spare` and `kick` are
   never written; SIDs 9 and 10 only produce the automatic detuned and echo doublings. The instruments
   `strings`, `ep`, `pluck`, `ebass` and the stock `flute` are defined and never used in these regions. All five
   regions use the same ten timbres. Of the 30 voices, 9 carry no composed notes (section 12), and six voices
   (two arpeggios, three pads, bass) sound 88-100 % of every region, so the bed never stops.
7. **There is almost no real counterpoint.** Secondary lines are parallel doublings or one-note-per-chord
   guide-tone chains. The carols offer fugue and canon subjects (the Adeste head, "God rest ye merry", the
   Angels verse) that are not used (section 12).
8. **Kitsch accumulates through repetition rather than through any single gesture.** The snow motif is heard
   three to four times at every seam (for example: end of Region 5, then twice more in `snow6`), the Jingle
   Bells head is pasted over other carols' cadences, the Gloria melisma is heard eight times in Region 8,
   "O come let us adore him" six times in Region 9, and the R10 music-box outro is followed by the identical
   progression and bell figure in Region 1's intro (16 bars of the same material across the loop seam).

What does work: the Region 7 transcription is careful; the Region 8 interlocking bells (`interlock()`) are a
genuinely idiomatic stereo device; the Barnes alto line on the brass (`r08-angels` bars 9-14) is real
counterpoint; the bare first `r09-manger` is the most convincing calm in these regions (melody salience 0.58);
the Bbm9 -> Gbmaj9/Ab pivot in Region 7's interlude is a good modulation. These need to be the norm, not the
exceptions.

Overall verdict per region (mean of the criteria below): Region 6 **3.9**, Region 7 **4.3**, Region 8 **4.5**,
Region 9 **4.1**, Region 10 **5.6** (approved v4; scored mainly on the seams and on the new kitsch rule).

## 2. Measurements

Method: the region previews (48 kHz stereo, host reSIDfp) analysed with numpy/scipy (scripts in the
reviewer's scratchpad, not committed). Block boundaries come from the `P.block` lengths at 0.8778 s per beat.
The first second of every preview contains a DC power-on step (peak 0.85-0.87, versus a music peak of
0.16-0.22); it inflates the first 10 s window and the intro blocks' levels and is a preview artefact, not a
composition problem. Levels below are relative dBFS of the unnormalised preview.

Melody salience = energy within ±3 % of the first three harmonics of the notated melody notes (roles `lead`,
`lead2`, `brass`, `wind`, `vib`), divided by all energy from 150 Hz to 5 kHz during those notes. It is a
proxy: higher means the tune stands out more. Bare solo passages score 0.55-0.9; values under 0.3 mean the tune
is buried.

| Region | Block | Median dB | p10..p90 | 30-100 Hz | 300-800 Hz | >2 kHz | Onsets/s | Melody salience |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 6 | rest-ye | -35.9 | -38.1..-32.7 | 11.0 % | 54 % | 3.9 % | 2.5 | 0.36 |
| 6 | ships | -35.6 | -40.2..-32.0 | 12.0 % | 58 % | 4.0 % | 2.6 | 0.42 |
| 6 | tidings | -36.4 | -38.7..-33.1 | 22.3 % | 52 % | 1.1 % | 2.2 | 0.57 |
| 6 | rest-ye2 | -35.0 | -38.6..-32.0 | 9.4 % | 57 % | 5.7 % | 2.5 | 0.44 |
| 6 | ships2 | -34.8 | -37.7..-30.9 | 9.5 % | 57 % | 5.9 % | 3.1 | **0.17** |
| 6 | home6 | -39.0 | -43.8..-35.5 | 16.8 % | 40 % | 5.4 % | 1.3 | 0.46 |
| 7 | verse | -36.9 | -39.2..-33.3 | 12.0 % | 54 % | 3.3 % | 2.3 | 0.54 |
| 7 | refrain | -38.0 | -39.2..-33.7 | 15.4 % | 47 % | 2.9 % | 1.7 | 0.30 |
| 7 | interlude | -37.4 | -40.8..-33.6 | 11.7 % | 56 % | 2.0 % | 2.3 | 0.53 |
| 7 | thrill | -34.5 | -37.1..-32.4 | 8.1 % | 61 % | 5.5 % | 3.0 | 0.44 |
| 7 | knees | -34.1 | -36.4..-31.7 | 8.3 % | 53 % | 4.0 % | 2.9 | **0.26** |
| 7 | hn-coda | -41.3 | -44.4..-36.5 | 24.1 % | 43 % | 3.6 % | 0.8 | 0.64 |
| 8 | r08-angels | -35.2 | -39.0..-32.5 | 10.8 % | 49 % | 5.2 % | 2.1 | 0.49 |
| 8 | r08-midnight | -35.1 | -36.5..-31.8 | 15.7 % | 41 % | 1.3 % | 2.6 | 0.48 |
| 8 | r08-interlude | -41.1 | -45.3..-33.7 | 10.1 % | 60 % | 1.6 % | 1.1 | 0.57 |
| 8 | r08-midnight2 | -35.8 | -38.8..-32.9 | 9.7 % | 45 % | 4.8 % | 2.3 | 0.35 |
| 8 | r08-angels2 | -33.9 | -38.9..-30.8 | 7.2 % | 49 % | 4.4 % | 2.8 | 0.35 |
| 9 | r09-faithful | -36.2 | -38.8..-32.9 | 13.9 % | 43 % | 8.2 % | 2.1 | 0.43 |
| 9 | r09-manger | -36.6 | -40.9..-33.2 | 11.1 % | 53 % | 1.1 % | 2.1 | 0.58 |
| 9 | r09-interlude | -40.2 | -41.9..-35.0 | 18.9 % | 26 % | 2.8 % | 0.8 | 0.49 |
| 9 | r09-manger2 | -36.5 | -39.3..-32.6 | 9.9 % | 58 % | 3.9 % | 2.7 | 0.36 |
| 9 | r09-faithful2 | -33.5 | -37.4..-30.7 | 6.9 % | 48 % | 5.3 % | 2.8 | 0.44 |
| 10 | silent-night | -35.7 | -37.9..-33.0 | 18.2 % | 37 % | 4.5 % | 2.9 | 0.39 |
| 10 | jingle2 | -35.0 | -37.9..-31.9 | 16.0 % | 46 % | 3.8 % | 2.2 | 0.30 |
| 10 | joy | -34.5 | -35.5..-32.4 | 12.8 % | 47 % | 6.9 % | 2.4 | 0.58 |

Loudest 10 s window per region: Region 6 -33.0 dB (rest-ye2/ships2), Region 7 -32.6 dB (knees bars 17-24),
Region 8 -31.8 dB (angels2), Region 9 -31.3 dB (faithful2), Region 10 -33.2 dB (jingle2). Quietest carol block: Region 7
refrain, -38.0 dB.

Other findings from the audio:

- **Onset density** is 2.1-3.1 onsets/s in every carol block of every region. Only the intros, interludes and
  outros drop (0.5-1.3/s). Inside the carol blocks the density does not change by more than about 30 %, so
  there is no sense of the music "breathing out" mid-block.
- **Stereo width** (side/mid RMS) is 0.35-0.40 in every carol block. The stereo picture never opens or closes.
- **Chroma self-similarity** (per-beat chroma, diagonals above 0.95 for 12+ beats) found one long literal
  repeat: Region 8, `r08-angels2` bars 11-15 against bars 17-21 (17 beats, lag 24 beats): the two refrains with
  the same melisma, the same interlocking bells and the same vibes sixths. The other repeats are not literal
  enough for chroma to catch, because the reharmonisations change the arpeggio pitch content; but the melody,
  instrument and rhythm repeat (see the kitsch list).
- **Low end:** the "very deep bass" Region 6 carries 9-12 % of its energy at 30-100 Hz in its carol blocks.
  Regions 7 (8-15 %) and 9 (7-14 %) carry as much. Region 6 has no bass character of its own.
- **Air:** above 2 kHz the regions carry 1-8 %. The "sublime" Region 8 (4-5 % in its carol blocks) has no
  more air than Region 6.

## 3. Score-level findings that apply to all five regions

- **Harmony is a single colour.** Across Regions 6-9 the chord vocabulary is maj9, m9, 6/9, maj7#11 and
  13sus4/9sus4, with almost no secondary dominants (exceptions: Bb13 in `ships`, A9 in `r08-midnight`), no
  diminished or half-diminished chords, no chromatic bass motion, no modal mixture other than the bVI pivots at
  the region ends. Every dominant is a sus4 chord, so there is no leading-tone pull anywhere and every cadence
  is a soft sus4 -> 6/9 landing. Over 45 minutes this becomes "smooth-jazz Christmas", which is the generic
  sound the user rejected.
- **Harmonic rhythm is metronomic.** 4/4 blocks change chord almost always every 2 beats (`GRY_PROG_A/B`,
  `ANG_PROG`, `ADESTE_PROG`); 3/4 blocks change every 3 beats (`VERSE_PROG`, `REFRAIN_PROG`, `MANGER_PROG`
  use nothing else). Combined with `arp_keys` restarting the arpeggio on every chord, the accompaniment pulses in a fixed
  grid.
- **Counter-lines are chord-tone chains, not melodies.** `guide_line()` and the local `guide()` variants pick
  one note per chord. The results are half-note chains in 4/4 and dotted-half chains in 3/4
  (`rest-ye` wind bars 9-20, `refrain` lead2, `r08-midnight` lead2, `r09-faithful` vib, `r09-manger2` vib).
  They have no rhythmic profile, no motivic link to the carol, and no direction.
- **The dynamic arches are all the same shape.** Every block's `dyn` and `fcurve` rise to a peak at 60-75 % of
  the block and fall at the end. A region is therefore a chain of five or six identical hairpins, not a
  directed five-minute form.
- **Every seam uses the same transition.** `arp_keys(..., speeds=(3, 4))`, filters closed to -200..-300,
  pads at 2-6, the snow motif on `bellL`/`bellR`, a pedal or two-note bass. Region 8 and Region 9 intros are
  the same code transposed (`r:1 SNOW r:4 SNOW r:11` on bellL, JB head on vib at beat 12).
- **Melody relays fragment the line.** `rest-ye2` (brass -> vib -> lead -> lead+lead2), `r08-midnight2`
  (lead2 -> vib -> brass -> lead) and `r09-faithful`/`faithful2` pass the tune to a new instrument every 12-16
  beats. Done once it is orchestration; done in every second statement of every region it is a formula, and it
  prevents any single voice from shaping a long phrase.
- **Register crowding.** `arp_keys` default `lo="Ab3", hi="Eb5"`, `pads` `F3-F4`/`Ab3-Ab4`, `guide_line`
  `Db4-Bb4`, and most melodies in octave 4 (Region 6 rest-ye 63 of 67 notes in octave 4, Region 7 verse 42 of
  45, Region 8 angels lead 41 of 49). The only voices above C6 are short bell figures.
- **SIDs 9 and 10 do nothing composed.** `padR1-3` (SID 9) is an automatic detuned unison of the pads, `echo`
  (SID 10) an automatic echo of `lead2`. `atmos` and `spare` are never written. The brief allows SIDs 9/10 to
  decorate; they could carry the "sublime" layer (high, wide, slow) without breaking the 8-SID rule.

## 4. Region 6, "Wassail" (God Rest Ye Merry, Gentlemen; I Saw Three Ships), E-flat

Assigned character: comforting, very deep bass line.

| Criterion | Score |
| --- | --- |
| Christmas identity and recognisability | 7 |
| Melodic shaping and phrasing | 3 |
| Harmony and voice leading | 4 |
| Counterpoint | 4 |
| Orchestration and SID instrumentation | 5 |
| Texture and pacing | 4 |
| Transitions (in from R5, out to R7) | 5 |
| Free of MIDI symptoms | 3 |
| Flight and wonder | 3 |
| Assigned character (comforting, very deep bass) | 2 |
| Contrast (within the region and against R5/R7) | 4 |
| SID showcase | 3 |
| Free of kitsch | 4 |
| All ten SIDs meaningful; real counterpoint | 3 |

Problems:

1. **God Rest Ye is a quarter-note march** (`rest-ye` bars 1-20, `GRY_LO` on lead2: 58 of 67 notes are exactly
   one beat). The NOTES admit it. At 68 BPM with an arpeggio grid underneath, this is exactly the "MIDI song"
   the user rejected. No agogic shaping, no held notes except the written G5:3 phrase ends.
2. **The major-mode reharmonisation removes the carol's character.** The tune is aeolian; harmonising every
   phrase in Eb major (Abmaj9, Fm9, Bb13sus4, Ebmaj9) makes "God Rest Ye" sound like any other tune in this
   cycle. The point of the carol is the minor verse that opens into "comfort and joy". Keeping that contrast is
   also the obvious way to make the region "comforting": darkness resolved, not avoided.
3. **I Saw Three Ships is stated six times in the same rhythm** (`ships` bars 2-17: vib, lead+lead2, brass,
   bells+wind; `ships2` bars 1-8: lead+lead2, bells). It is a 16-beat tune; six statements in two minutes,
   four of them back-to-back, with TS_PROG_A under three of them. `ships` bars 6-9 and `ships2` bars 1-4 are
   the same melody in the same parallel thirds on the same instruments (lead + lead2).
4. **The dotted 0.75 + 0.25 rhythm turns a 6/8 lilt into a dotted march.** `TS` replaces the 2:1 compound
   "quarter + eighth" by 3:1, and the shaker in `ships` (`"z:0.75 z:0.25 r:1"` x16, bars 6-13) duplicates
   the melody rhythm. The result is sing-song. The 2:1 ratio is available without triplets (see fix 3).
5. **The deep bass does not exist.** `two_feel()` keeps every root in G1..F#2, so the tonic is Eb2 (78 Hz),
   played by `upright` (ADSR 1/9/6/3: decays to sustain level 6 and releases quickly). In `ships` the bass is
   the busiest in the five regions (mean note 1.05 beats, `_ts_bass` root-fifth on every chord). Nothing in
   the region sits at 30-50 Hz for more than the 16-beat `snow6` pedal.
6. **`ships2` buries the tune** (melody salience 0.17, the lowest measured): lead and lead2 in thirds in octave
   5, bells, clarinet counter-line, ostinato and arpeggios all in 300-800 Hz.
7. **Kitsch seams.** Region 5 ends with the snow motif in Eb on bellR (`b-outro`, beat 14); `snow6` restates
   it on bellL (beat 2) and bellR (beat 10). `home6` ends with SNOW_C (C6 G5 A5); Region 7's `hn-intro` restates
   it on bellL (beat 1) and bellR (beat 13). The same three-note figure four times in 30 s at each seam.
8. **The Jingle Bells head (G5 G5 G5) on vib at `rest-ye` bar 20** lands on top of God Rest Ye's final Eb6/9:
   a greeting-card tag.

Fixes, ranked by impact on the listener:

1. **Make the deep bass the region's identity.** Add `INSTRUMENTS["r06_deepbass"]` = triangle, ADSR
   `[6, 0, 15, 10]` (slow swell, full sustain, long release), `legato: True`, `hard_restart: {"frames": 2,
   "test": True}`, optional pulse-width 0.5 pulse `wavetable` on the first frame for definition. Write the bass
   by hand in octave 1 instead of `two_feel()`: pedal Eb1 (39 Hz) under the whole first God Rest Ye phrase
   (`rest-ye` bars 1-5), then a slow stepwise descent `Eb1:8 D1:8 C1:8 Bb0:4 Ab0:4` under phrases 2-3, one
   note per 4-8 beats, landing on Bb0/Eb1 at cadences. Remove `two_feel` and `_ts_bass` from `ships`; use
   dotted-half sustained roots in octave 1 there too. Leave the octave-2 range to the guitars. This alone
   gives the region the "very deep bass" character and a different sound from Regions 5 and 7.
2. **Reharmonise God Rest Ye in C minor for the verse and open into E-flat major only at "O tidings of comfort
   and joy".** `GRY_PROG_A` bars 2-13: `Cm9`, `Abmaj7#11/C`, `Fm9/C`, `Gm7`, `Abmaj9`, `Bb13sus4`, `Cm9`
   (the C pedal in octave 1 supports this). From bar 14 ("comfort and joy", `Ab5 F5 G5 Ab5 Bb5 C6`) switch to
   `Abmaj9 -> Bb13 -> Ebmaj9 -> Ebmaj9/G`. In `rest-ye2`, do the reverse colour: a major-mode verse
   (current GRY_PROG_B) and a deceptive `Bb13 -> Cm9 -> Abmaj9 -> Eb69` at the last cadence.
3. **Rewrite Three Ships in 6/8 proportions.** In 3/4 blocks (meter "3/4"), one 6/8 bar = 3 beats, quarter =
   1, eighth = 0.5: `Eb5:1 Eb5:0.5 F5:1 G5:0.5 | Bb5:1 G5:0.5 F5:1 Ab5:0.5 | ...`. Verse = 24 beats, a
   barcarolle at 45 dotted-quarters per minute, which suits "comforting". State it **three** times, not six:
   (a) `vib` alone over nylon `arp_pair` and the deep bass, (b) `wind` (reed) with the God Rest Ye chorus line
   on `brass` against it (the current `ships2` combination, which is the best idea in the region), (c) a last
   verse fragmented into the bells. Delete `third_below()` and the lead+lead2 thirds.
4. **Shape God Rest Ye rhythmically.** Lengthen phrase-initial and phrase-final notes and compress the
   passing ones, e.g. phrase 1 `C5:1.5 G5:0.5 G5:1 F5:1 Eb5:1.5 D5:0.5 C5:1 Bb4:1 | C5:1 D5:0.5 Eb5:0.5 F5:1
   G5:4`. Put the melody on `brass` (flugelhorn) in octave 4 the first time, with no arpeggios for the first
   phrase (pads and deep bass only), and add `arp_keys` only from phrase 2.
5. **Clear the octave under the melody.** In `rest-ye`, `ships2` and `rest-ye2`, move `arp_keys` up
   (`lo="Eb5", hi="Bb6"`, `octave=1`) when the melody is in octave 4, or move the melody to octave 5 when the
   arpeggios stay low. Never both in octave 4.
6. **Seams.** Drop `bellL`/`bellR` SNOW in `snow6` (Region 5 has just played it); open instead with the deep
   Eb1 pedal alone for two bars and a high `sparkle` entering in bar 3. In `home6`, drop SNOW_C (Region 7
   opens with it).
7. **Remove the vib JINGLE tag** at `rest-ye` bar 20.

## 5. Region 7, "Holy Night" (O Holy Night), C to D-flat

Assigned character: a private audience in a concert hall; a solo recital (one lead and one accompanying
instrument) growing to an orchestral climax. Required role: the emotional peak of the cycle.

| Criterion | Score |
| --- | --- |
| Christmas identity and recognisability | 8 |
| Melodic shaping and phrasing | 5 |
| Harmony and voice leading | 5 |
| Counterpoint | 3 |
| Orchestration and SID instrumentation | 4 |
| Texture and pacing | 5 |
| Transitions (in from R6, out to R8) | 6 |
| Free of MIDI symptoms | 5 |
| Flight and wonder | 4 |
| Assigned character (recital growing to orchestra) | 2 |
| Contrast | 4 |
| SID showcase | 3 |
| Free of kitsch | 5 |
| Works as the emotional peak of the cycle | **2** |
| All ten SIDs meaningful; real counterpoint | 3 |

Does Region 7 work as the emotional peak? **No.** Evidence:

- Level: "knees" median -34.1 dB, loudest window -32.6 dB, quieter than the climaxes of Region 8 (-31.8 dB)
  and Region 9 (-31.3 dB). The NOTES chose "density and register, not volume", but the measured density
  (2.9 onsets/s) equals Region 8's and Region 9's climaxes (2.8), and the register is not higher (next
  point).
- Register: the "knees" melody (brass) peaks at F5; Region 6 bells already reach G6, Region 8's interlocking
  bells sit in octave 6, Region 9's flute and bells go to octave 6. The emotional peak is lower than its
  neighbours.
- Audibility: melody salience in "knees" is 0.26, the lowest of all carol blocks in Regions 6-9. Brass in
  octave 4-5, lead2 an octave below (octave 3-4), the clarinet counter-line in octave 4, three-voice
  arpeggios `F4-Eb5`, `arp_pair` `Db3-Ab4`, pads `Ab3-Ab4`: the tune is inside its own accompaniment.
- Timbre: "Fall on your knees" is on `brass` both times (`refrain` and `knees`). The climax brings no new
  colour; it repeats the first refrain's instrument a semitone higher with more layers.
- Harmony: the region deliberately removes dominants from the refrain ("warmth over grandeur"; IV instead of
  vi, Am9/Fmaj9 under "O night divine"). Without dominant tension there is no arrival. The last cadence of
  "knees" is `C69/G -> G9 -> C69` transposed, the same soft landing as every other refrain in the cycle.
- The key change is a semitone lift (C -> Db) that restates material already heard ("thrill" = verse bars
  20-28, "knees" = the whole refrain). Prepared through Bbm9, yes, but it is still the classic truck-driver
  lift, and it is the only structural event of the region.

Other problems:

1. **The 12/8 to 3/4 conversion distorts the tune.** `_pos34()` places the four 12/8 pulses at 2 + 1 + 2 + 1
   beats. "O ho-ly night" becomes lopsided (the NOTES call it "slightly uneven"). The fix is exact and costs
   nothing (fix 2).
2. **There is no recital.** `verse` bar 1 already has `arp_keys` (2 voices), `pads` (3 voices), `bass`,
   `lead2`; the arpeggios and pads run continuously through all 28 bars. The required "one lead and one
   accompanying instrument" never happens.
3. **The `refrain` counter-line (lead2, `guide()`) is one note per bar**, a dotted-half chain in octave 4
   under the brass: no counterpoint, just a held inner voice that thickens the octave where the tune is.
4. **The `refrain` is the quietest block of the region (-38.0 dB) and has the lowest onset density (1.7/s)**,
   right after a verse at -36.9 dB. "Inward" is a valid choice, but combined with point 2 it means the region
   has nowhere to grow from: verse and refrain are equally full, only quieter or louder by 1-2 dB.
5. **`knees` bars 17-24: `lead` doubles `brass` at the unison** (both octave 5), and `keysL2`/`keysR2` echo
   the lead 22 and 44 frames later. A unison pulse+sawtooth double with two echoes smears the most important
   melodic moment of the cycle.
6. **The counter-melody on `wind` in `knees`** (`guide(K_PROG, "F4", "Db5")`) is again a guide-tone chain,
   in the same octave as the brass melody.

Fixes, ranked by impact:

1. **Build the region as a recital that becomes an orchestra.**
   - `verse` bars 1-11: `lead2` (vox) and **one** accompanist only: `keysL1`/`keysR1` with `inst="ep"` (the
     electric-piano instrument already in `instruments.py`) playing a hand-written 3/4 accompaniment in the
     12/8 pulse (bass note on the pulse, two-note chord on the following eighths), `lo="C3"`, `hi="E4"`. Rest
     `PADS`, `KEYS[2:]`, `bass`, `pluck*`. Filter on sid1 static and dark.
   - bars 12-19 ("Long lay the world"): the clarinet takes the tune, the piano continues, the `bass` enters
     with sustained roots in octave 2.
   - bars 20-28 ("A thrill of hope"): pads enter (`pwmpad`, `lo="G3"`) and nylon `arp_pair`; still no
     arpeggio shimmer.
   - `refrain`: first refrain on `lead2` (the same voice as the verse, so the singer continues), with the
     piano and pads, ostinato from bar 13.
   - `knees`: the orchestra. Change the pads to `inst="strings"` (sawtooth, defined and unused) in `Ab3-Ab5`,
     put the melody on `lead` (chiplead) in **octave 5**, give the `brass` a real counter-melody in octave 4
     (written: the descending line `F4 Eb4 Db4 C4 Bb3 Ab3` under "fall on your knees", a rising line
     `Ab3 Bb3 C4 Db4 Eb4 F4` under "O hear the angel voices"), and the `wind` the alto line of a hymnal
     harmonisation. Remove `lead2` octave-below doubling. This gives a timbre change (vox -> lead), a register
     lift (octave 4 -> 5), and real parts instead of doublings.
2. **Fix the rhythm: map each 12/8 pulse to 1.5 beats.** In `_pos34()`, set `OFF = (0, 1.5, 3, 4.5)`,
   every pulse length to 1.5, and the short part `s` to 0.5 for every pulse. The source's approximate "q e"
   (0.75 + 0.25 pulse) then becomes 1 + 0.5 beats, the exact 2:1 of 12/8, and a 1.75 + 0.25 figure becomes
   2.5 + 0.5. All durations stay multiples of 1/4 beat. The verse stays 84 beats and the refrain 72 (4 pulses =
   6 beats either way), so block lengths do not change. Use `meter="12/8"` (6 beats per bar) or keep two 3/4
   bars per 12/8 bar. The pulses become even, which restores Adam's rocking 12/8.
3. **Give the climax a dominant and a top note.** In `K_PROG`, replace the last four chords of the refrain with
   `Gbmaj9 -> Db/Ab (cadential six-four) -> Ab13 (with the A-natural b9 as a passing tone on brass) -> Bbm9`
   (deceptive), then repeat "O night divine" over `Gbmaj7#11 -> Ab13sus4 -> Ab13 -> Dbmaj9`. On the final
   "O night", let the `lead` take the hymnal's optional upper note (Ab5 in D-flat) and hold it for 4.5 beats
   with the filter on sid1/sid5 opening to its widest (+350) and resonance raised. That note should be the
   highest melody note of the cycle.
4. **Make the peak louder than every other region.** `knees` bars 17-24: `lead` dyn 13-14, brass 12, strings
   10-11. Lower Region 8 `angels2` and Region 9 `faithful2` lead dyn from 13 to 11, and reduce their layering
   (see their fixes), so that Region 7 bars 17-24 is the loudest 30 s of the cycle by at least 2 dB.
5. **Clear the register under the climax melody.** In `knees`, `arp_keys(lo="Ab5", hi="Eb6", n=3)` as a high
   halo (speeds (1, 1)), `arp_pair` stays at `Db3-Ab4` but `dyn` 5-6, pads below the melody (`Ab2-Ab4`). The
   melody then owns octave 5.
6. **Do not let the climax be a semitone lift alone.** Either (a) stay in C and modulate only at "O night
   divine" through `Bbm9 -> Eb13sus4 -> Ab` (a real third-relation, not a semitone), or (b) keep Db, but
   remove "thrill" (27 beats of restated verse) and spend the beats on a slow, sparse `hn-intro` that makes the
   recital's entry feel like the lights going down.
7. **`hn-coda`**: keep it, but end on a long Db pedal in octave 1 with the vibes alone, and remove the SNOW in
   F at beat 24 (Region 8 starts with it).

## 6. Region 8, "Gloria" (Angels We Have Heard on High; It Came Upon the Midnight Clear), F

Assigned character: spherical and sublime.

| Criterion | Score |
| --- | --- |
| Christmas identity and recognisability | 8 |
| Melodic shaping and phrasing | 5 |
| Harmony and voice leading | 5 |
| Counterpoint | 5 |
| Orchestration and SID instrumentation | 5 |
| Texture and pacing | 4 |
| Transitions (in from R7, out to R9) | 5 |
| Free of MIDI symptoms | 4 |
| Flight and wonder | 5 |
| Assigned character (spherical and sublime) | 2 |
| Contrast | 3 |
| SID showcase | 5 |
| Free of kitsch | 3 |
| All ten SIDs meaningful; real counterpoint | 4 |

Problems:

1. **"Sublime" is contradicted by the rhythm section.** `r08-angels` bars 15-21 and `r08-angels2` bars 9-23
   have backbeat brushes (`"r:1 w:1 r:1 w:1"`), `r08-angels2` bars 15-21 a sixteenth shaker
   (`"z:0.5 z:0.5 r:0.5 z:0.5"`), `r08-midnight2` a shaker throughout, `r08-interlude` an eighth shaker. A
   sublime region needs pulse to disappear.
2. **The Gloria melisma is heard eight times**: `r08-intro` vib (bars 4-6), `r08-angels` refrains 1 and 2
   (lead), the interlocking bells and vibes sixths in refrain 2, `r08-interlude` bells, `r08-angels2` refrains
   1 and 2 (lead + bells + vibes + flute), `r08-outro` vib fragment. The measured literal repeat
   (`r08-angels2` bars 11-15 = bars 17-21) is the worst instance.
3. **The two Angels statements wear the same dress.** `lead` plays `"r:32 " + ANG_REF1 + " " + ANG_REF2` in
   both `r08-angels` and `r08-angels2`, in the same octave (4), with `ANG_PROG2` identical to `ANG_PROG` in
   the refrain except one chord. Interlocking bells and vibes sixths appear in both.
4. **The verse is quarter notes** (`ANG_VERSE`, lead2 8 of 14 notes one beat) on the voice in octave 4, again
   inside the arpeggio register.
5. **`r08-midnight` crowds 100-300 Hz** (22 % of the energy at 100-250 Hz, the highest of any block): `lead2`
   guide line in octave 3 (F3-D4) on the pulse `vox`, `arp_pair` from Db3, bass in octave 1-2. A muddy
   low-mid in the region that should float.
6. **Jingle Bells head pasted over other tunes.** `r08-angels` vib beat 12 (`A5 A5 A5:2`) lands over the end of
   the first verse phrase; `r08-midnight` vib bar 9 (`A5 A5 A5`). These are not dialogue, they are stickers.
7. **Vibes in parallel sixths below the melisma** in every statement (`sixth_below()`): historically correct,
   but used three times it becomes the sugary "thirds and sixths" sound.
8. **Same form and recipe as Regions 6 and 9** (see section 1), so the region does not register as a
   different place.

Fixes, ranked by impact:

1. **Rebuild the region around space, height and echo.**
   - Remove all `percL`/`percR` lines in Region 8.
   - Melody register: Angels refrains on `lead` in octave 5 (`octave(ANG_REF1, 1)`), Midnight Clear on the
     flute (`r08_flute`) in octave 5-6. Below them only pads and a very slow bass.
   - Accompaniment: replace `arp_keys` speeds (2, 3) by slow (4, 6) high arpeggios (`lo="F5", hi="C7"`,
     `octave=1`) on keysL3/keysR3 (SID 1 left, SID 5 right) at dyn 4-6, with `fcurve` swells on sid1 and sid5
     in **opposite phase** (sid1 opening while sid5 closes, period 4 bars) so the shimmer rotates between the
     speakers.
   - Use SID 10 for the sphere: write `atmos` (pwmpad, octave 5-6, very slow attack) as a sustained high
     halo, and give the `echo` voice a longer delay (66-88 frames, volume 0.35) in this region only, via
     `S.voice_opts` re-set from the module before the blocks. Everything stays complete on SIDs 1-8.
   - Bass: one note per 4-8 beats, octave 1-2, `approach=0`.
2. **State the Gloria refrain three times, not eight, each in a different dress**: (a) first refrain on
   `lead` octave 5 with the Barnes alto on brass (keep), (b) the second refrain only as the interlocking bells
   in octave 6, with no lead, (c) the climax refrain as a two-voice canon at one bar's distance
   (`canon(line, 4)`, which is already in the module) between `lead` and the flute, with the pads alone
   underneath. Delete the `r08-intro` vib melisma and the `r08-outro` vib fragment; use the interlude for
   Midnight Clear material instead.
3. **Differentiate the two Angels statements harmonically.** In `ANG_PROG2` refrain, use a descending
   chromatic bass under the melisma (`F -> E -> Eb -> D -> Db -> C`: `Fmaj9`, `C/E`, `F7/Eb`
   (`Ebmaj7#11` colour), `Bbmaj7/D`, `Dbmaj7#11`, `C13sus4`). This is the most famous harmonic device for this
   tune and makes the second statement a real development.
4. **Give the Midnight Clear counter-line a melody.** Replace `guide(MID_PROG, "F3", "D4")` on lead2 by a
   written line in octave 5 above the clarinet (a descant moving in half notes and dotted quarters,
   contrary to the tune), and drop lead2 from octave 3.
5. **Remove the two Jingle Bells heads** (`r08-angels` vib beat 12, `r08-midnight` vib bar 9).
6. **Replace the vib `sixth_below` in at least two of the three statements** by a free counter-melody or by
   nothing (space is the point of this region).

## 7. Region 9, "Faithful" (O Come, All Ye Faithful; Away in a Manger), A-flat

Assigned character: orchestral (Adeste), then a chamber-recital Away in a Manger.

| Criterion | Score |
| --- | --- |
| Christmas identity and recognisability | 9 |
| Melodic shaping and phrasing | 4 |
| Harmony and voice leading | 4 |
| Counterpoint | 3 |
| Orchestration and SID instrumentation | 4 |
| Texture and pacing | 4 |
| Transitions (in from R8, out to R10) | 6 |
| Free of MIDI symptoms | 4 |
| Flight and wonder | 4 |
| Assigned character (orchestral, then chamber) | 3 |
| Contrast | 3 |
| SID showcase | 3 |
| Free of kitsch | 3 |
| All ten SIDs meaningful; real counterpoint | 3 |

Problems:

1. **The Adeste is a hymn played by a single melody voice over arpeggios.** `r09-faithful`: verse on lead2,
   "come and behold him" on the flute, refrain on brass, lead an octave above for the last line. The Adeste's
   identity is the four-part hymn harmony and its "O come let us adore him" build-up; neither is present. The
   melody is 62-72 % quarter notes (lead2, brass).
2. **"Orchestral" means octave doubling here.** `r09-faithful2` last refrain: `lead` (octave 4-5),
   `lead2` an octave below, the flute an octave above, `brass` an octave below on "adore him", interlocking
   bells an octave above. Five instruments on one line in octaves, plus brushes and shaker. This is the loudest
   moment of Regions 6-9 (-31.3 dB) and the textbook "fanfare tutti".
3. **"O come let us adore him" is heard six times** (three times per statement, as the tune has it) and the
   second statement's verse is the first statement's verse moved from `lead2` to `lead` in the same octave.
   The NOTES admit the reharmonisation "is mostly a change of chord colour".
4. **The chamber Away in a Manger is not chamber music.** `r09-manger` has nine roles (vib melody, nylon
   `arp_pair`, three-voice `arp_keys`, three pads, bass, two bells). It is the calmest block (good) but it is
   not two or three players.
5. **The `r09-interlude` quodlibet distorts Away in a Manger.** `manger_44` rewrites the 3/4 tune into 4/4
   with 1.5-beat notes; recognisability drops, and the two-carols-at-once trick lasts 16 beats.
6. **Form and recipe identical to Region 8** (block lengths, relay, percussion strings). After Region 8, the
   listener knows exactly what will happen next.
7. **Jingle Bells head** on vib in `r09-intro` (beat 12) and twice in `r09-faithful2` (beats 20 and 52), the
   second one over the brass "come and behold him".

Fixes, ranked by impact:

1. **Write the Adeste refrain as a real four-part chorale on four melodic SIDs**: soprano `lead` (octave 5),
   alto `wind` (reed, octave 4), tenor `brass` (octave 3-4), bass `bass` (octave 1-2, sustained, `r06`-style
   deep instrument). Write the inner parts by hand in the hymnal manner (stepwise, contrary motion against the
   bass, suspensions at "Christ the Lord": a 4-3 over `Eb13sus4 -> Eb13` that actually resolves). Pads in
   `inst="strings"` underneath. Use this chorale for the **final** refrain only, and remove the octave-doubled
   flute/lead2/bells from it. That is orchestral writing rather than octave stacking.
2. **Build "O come let us adore him" as a terrace, not a repeat**: first time `wind` alone with pads, second
   time `wind` + `brass` in two parts, third time the four-part chorale with the `lead` entering on the top
   line. Dynamics 8 -> 10 -> 12 (not 13; Region 7 must stay the peak).
3. **Make `r09-manger` a true duo**: `vib` melody and **one** nylon guitar (`pluckL2` only, hand-written
   3/4 pattern: bass note on 1, chord tones on 2 and 3), plus a bass note on each downbeat at dyn 6. Rest
   `arp_keys`, `PADS` and both bells except the phrase-end answers. Then `r09-manger2` can add the pads and
   the flute as the second verse, which gives the region an internal crescendo.
4. **Replace the interlude quodlibet** by a short Away in a Manger fragment on the music box in its own 3/4
   meter over a held `Dbmaj9/Ab`, or cut the interlude and let `r09-manger` lead straight into `r09-manger2`.
5. **Change the second Adeste verse** (`r09-faithful2` bars 1-9): put it on the flute in octave 5 with the
   `brass` playing a written countermelody in octave 4, harmonised with real secondary dominants
   (`Bbm9 -> C7(b9)/E -> Fm9 -> Bb13 -> Eb13`), so that it is a different arrangement and not a colour
   change.
6. **Remove all three Jingle Bells heads** from this region.

## 8. Region 10, "Return" (Silent Night; Jingle Bells; Joy to the World), D-flat

Assigned character: approved v4, keep. Scored mainly on the seams and on the new "nothing kitschy" rule; the
inner material is not reopened.

| Criterion | Score |
| --- | --- |
| Christmas identity and recognisability | 9 |
| Melodic shaping and phrasing | 6 |
| Harmony and voice leading | 6 |
| Counterpoint | 4 |
| Orchestration and SID instrumentation | 6 |
| Texture and pacing | 6 |
| Transitions (in from R9, loop into R1) | 4 |
| Free of MIDI symptoms | 5 |
| Flight and wonder | 6 |
| Assigned character (v4) | 9 |
| Contrast | 6 |
| SID showcase | 4 |
| Free of kitsch | 4 |
| All ten SIDs meaningful; real counterpoint | 4 |

Audio: `build/region-10.wav` measures like the other regions (carol blocks -35.7 to -34.5 dB, 2.2-2.9
onsets/s, melody salience 0.30-0.58, width 0.35-0.40). This matters for calibration: the approved v4 material
is not measurably different from Regions 6-9 on level, density or balance. The user's v4 approval was relative
to v1-v3; the newer requirements (contrast, showcase, nothing kitschy, ten meaningful SIDs) go beyond v4, and
Regions 6-9 cannot reach them by matching v4.

Problems:

1. **The loop seam repeats 16 bars of material.** `outro` uses `OUTRO_PROG = INTRO_PROG` and plays the
   music-box Jingle Bells figure (`F6 F6 F6:2 ... F6 Ab6 Db6 Eb6 F6:4`) on `bellL`. Region 1's `intro` then
   plays the same 8-bar `INTRO_PROG` with the same figure (`INTRO_BELLS_L`). Every loop therefore contains
   about 56 s of one progression and one bell phrase twice in a row. On the six-cycle video this is the most
   audible repeat in the whole work.
2. **Jingle Bells is overused by the time `jingle2` arrives.** The head motif has been pasted into Regions 6,
   8 and 9 (six times) on top of the R1 statements; `jingle2` then states the whole chorus with a sixteenth
   shaker on every beat for 16 bars (`"z:0.5 z:0.5 r:0.5 z:0.5" * 32`) and backbeat brushes. This is the
   "sleigh bells on every beat" cliché. It is approved v4, so the fix is to remove the Jingle Bells heads from
   Regions 6-9, not to rewrite `jingle2`.
3. **`joy`: lead and lead2 in octaves** over the descending scale on bellL (beat 24, `Db6 C6 Bb5 ... Db5`):
   the scale in eighths is the Joy to the World cliché in its plainest form.
4. **The entry from Region 9** is the third music-box ending in a row (R9 outro bellL "asleep on the hay",
   R10 Silent Night opens with the snow motif on bellL at beat 9).

Fixes, ranked by impact:

1. **Break the loop repeat.** Either give Region 10's `outro` a different progression (for example
   `Gbmaj9 -> Fm9 -> Ebm9 -> Gbmaj9/Ab`, 4 bars, then the held `Gbmaj9/Ab`) and no bell melody, only a high
   sustained `bellR` C6 and the deep Db1 pedal, so that Region 1's music box is the first statement; or cut
   Region 1's intro bells for the first 8 beats after the seam. The simplest: replace the `outro` `bellL`
   line by `"r:4 Ab6:4 Gb6:4 F6:8 r:12"` (a falling Silent Night echo) and keep R1 unchanged.
2. **Remove the R9 outro music box** or the R10 opening snow motif (not both, but one).
3. If any change to v4 is allowed: halve the `jingle2` shaker (`"z:0.5 r:0.5 r:0.5 z:0.5"`, dyn 2-3) and
   drop the brushes for bars 1-8.

## 9. Kitsch and cliché list (every instance found, with an alternative)

| # | Where | What | Tasteful alternative |
| --- | --- | --- | --- |
| K1 | R10 `jingle2` bars 1-16; R8 `angels2` bars 15-21; R9 `faithful2` bars 14-21; R8 `midnight2`, R9 `manger2` throughout | Sixteenth/eighth shaker on every beat (sleigh-bell effect), plus backbeat brushes | Percussion only where a section needs lift, at most 4 bars, `z` on beat 1 and the "and" of 2 only; in R8 none at all. A single noise-wave "breath" swell (noise through a slow band-pass sweep) at a phrase end instead of a groove. |
| K2 | R6 `ships` bars 6-9 and `ships2` bars 1-4 (`third_below`); R8 vib `sixth_below` in every Gloria refrain (3x) | Sugary parallel thirds/sixths on the melody | One statement with a free counter-line in contrary motion (written, not generated); the others unaccompanied by a second voice. |
| K3 | R7 `interlude` -> `thrill`/`knees` (C -> Db) | Predictable semitone lift restating verse and refrain | Remove `thrill`; modulate by a third (C -> Ab via Fm9/Bbm9) or stay in C and spend the effort on the dominant and the top note (R7 fix 3). |
| K4 | R9 `outro` bellL, R10 `outro` bellL, R1 `intro` bellL (consecutive); snow motif at every seam, 3-4 times per seam | Music-box overuse; the same three-note motif four times in 30 s | One music-box moment per region at most. The snow motif once per seam, on one side only, and varied (inverted, augmented, or as a single bell note). |
| K5 | R6 Three Ships (`ships` 4 verses, `ships2` 2 verses); R8 Angels refrain (lead identical in `angels`/`angels2`); R9 Adeste verse (lead2 -> lead, same octave); R7 refrain on brass twice | A carol stated plainly twice in the same dress | Each restatement must change at least two of: instrument, register, harmony, rhythm/meter, texture. Concrete fixes in sections 4-7. |
| K6 | R9 `faithful2` bars 18-21 (five instruments in octaves + bells + brushes + shaker); R7 `knees` bars 17-24 (lead + brass unison + lead2 octave below) | Obvious fanfare tutti | Four real parts (R9 fix 1) and a single soloist over strings at the R7 climax (R7 fix 1). |
| K7 | Every carol cadence: `Bb13sus4 -> Eb69`, `C13sus4 -> F69`, `Eb13sus4 -> Ab69`, with a vib or bell tag | Greeting-card cadence (sus4 dominant -> 6/9 with a bell sparkle) | Vary cadence types: deceptive (V -> vi or bVI), plagal with a minor iv (`Abm6 -> Eb`), a real 4-3 suspension that resolves to a major third, a cadence that stops on the dominant and lets the next section answer. No tag on the final chord. |
| K8 | R6 `rest-ye` bar 20, R8 `angels` beat 12 and `midnight` bar 9, R9 `intro` beat 12 and `faithful2` beats 20 and 52 | Jingle Bells head pasted over another carol | Delete. The long-range Jingle Bells relation belongs to R1 and R10. If a link is wanted, use one rhythmic fragment (three repeated notes) inside an accompaniment figure, not on a solo instrument. |
| K9 | R6, R7, R8, R9 harmony | "Everything is maj9": minor carols turned major, no tension | Keep God Rest Ye in minor until the refrain; allow one dominant with a b9 per region; use modal mixture (bVII, iv) as colour. |
| K10 | R10 `joy` bar 7 bellL descending scale | The Joy to the World scale in its plainest form | Keep (v4) but play it on `bellR` in octave 5 at dyn 6, so it is a reflection, not a jingle. |

## 10. Contrast

- **Between neighbouring regions.** Measured median levels of the carol blocks: R6 -35.0..-35.9, R7
  -34.1..-38.0, R8 -33.9..-35.8, R9 -33.5..-36.6. Onsets 2.1-3.1/s throughout. Width 0.35-0.40. Spectral
  share at 300-800 Hz 41-61 %. By every measurable dimension, the five regions are the same piece. The
  ROADMAP character table is the right tool to fix this; implemented as written it gives a sequence of
  deep-and-dark (R6), solo-to-orchestra (R7), high-and-spacious (R8), chorale-then-duo (R9), v4 (R10).
- **Within regions.** Each region has a thin intro and outro and full middle blocks of nearly equal weight.
  The strongest internal contrasts are R8 `r08-interlude` (-41.1 dB, 1.1 onsets/s) and R9 `r09-interlude`;
  both last under 20 s. None of the regions has a full minute of genuinely sparse music.
- **Required contrasts per region**, as targets for the revision: in R6 the bass at 30-60 Hz carries at
  least 20 % of the energy in the carol blocks; in R7 the verse has two voices for at least 11 bars and the
  climax is the loudest moment of the cycle; in R8 there is no percussion and at least 10 % of the energy is
  above 2 kHz; in R9 `r09-manger` has at most four sounding roles.

## 11. SID showcase: what is missing and where it fits

Currently used: pulse with PWM (`shimmer`, `pwmpad`, `chiplead`, `vox`), static low-pass filters, delayed
vibrato, portamento on the leads, chord arpeggios, one-frame wavetable attacks (`bell`, `nylon`), extra-voice
echoes. Not used: ring modulation, hard sync, band-pass/high-pass filters, combined waveforms
(`saw+pulse`, `tri+pulse`), high resonance, filter motion on the melody SIDs, noise as texture, wavetable
leads, moving stereo. SIDWave supports all of these (`ring`/`sync` booleans and `lowpass`/`bandpass`/`highpass`
filter types are validated in `../sidwave/sidwave/src/sidwave.ts`).

Showcase moments that fit the Christmas mood (each a concrete addition):

1. **Ring-modulated church bells (R7 `hn-intro`, R9 `r09-intro`).** Ring modulation takes the modulator from
   the previous voice on the same chip: `bellL` (voice 5) is modulated by `pluckL1` (voice 4), `bellR`
   (voice 17) by `pluckR1` (voice 16). Define `INSTRUMENTS["rNN_ringbell"]` = triangle, `"ring": true`, ADSR
   `[0, 11, 0, 11]`, and write a silent-gate carrier note on the pluck voice a minor tenth or a ratio of about
   2.7 above the bell note (the pluck voice must sound or at least run its oscillator during the bell; give it
   an instrument with sustain 0 and release 0 if it must stay inaudible). Result: inharmonic tolling bells for
   "Christ is born" or the midnight hour, a sound no other region has.
2. **Hard-sync lead for the R7 climax top note.** `INSTRUMENTS["r07_synclead"]`: sawtooth, `"sync": true`,
   synced to voice 11 (the unused `kick` role on SID 4, the voice before `lead`), and sweep the `kick` voice's
   pitch slowly upward during the held Ab5. The lead's timbre then brightens and "sings" without changing pitch:
   the C64's signature expressive device, used once, at the peak.
3. **Resonant band-pass sweep on the strings (R8 `r08-midnight2`, R7 `knees`).** SID 8 filter owner `padL1`:
   in the module, set a per-region filtertable with `"type": "bandpass"`, resonance 10-12 and a slow
   `fcurve("sid8", ...)` over 8 bars. A vocal "aah" choir colour for "the angels sing".
4. **High-pass "frost" shimmer (R8).** keysL3/keysR3 on SIDs 1 and 5 through a high-pass at ~2 kHz for the
   high arpeggio layer, so it becomes air above everything rather than a second accompaniment.
5. **Combined waveform reed (R6 Three Ships).** `wavetable: [{"wave": "saw+pulse"}]` on the `wind` voice
   gives a nasal shawm/crumhorn colour, a "waits" (old English carol band) sound for I Saw Three Ships.
6. **Noise wind and snow (R6 `snow6`, R8 interlude).** A noise voice through the SID 2 low-pass with
   resonance 12 and a slow filter sweep, at dyn 3-4, as winter wind outside; the C64 classic. Use `atmos`
   (SID 10) so it remains optional.
7. **Wavetable arpeggio lead (R9 Away in a Manger second verse).** A music-box lead with a wavetable that
   alternates note offsets `+0`/`+12` every frame for the first 3 frames (a glassy attack) then triangle:
   a celesta that is clearly different from the existing `bell`.
8. **Moving stereo.** Alternate a line between SID 1 (left) and SID 5 (right) every bar with opposite-phase
   filter curves (R8 fix 1); the interlocking bells already prove the effect.
9. **Hard-restart pizzicato bass (R9 `r09-manger` duo).** `upright` with `hard_restart` 2 frames and ADSR
   `[0, 6, 0, 4]`: a plucked bass note on each downbeat, the chamber sound.

## 12. What each SID does, and whether the counterpoint is real

Method: every region module was built and each role's written sounding time counted as a share of the region
(rests excluded). Voices that are produced automatically by `kit.py` (`keysL2`/`keysR2` = echoes of `lead`,
`padR1-3` = detuned unison of `padL1-3`, `echo` = echo of `lead2`) have no written notes.

| SID (pan) | Voices | R6 | R7 | R8 | R9 | R10 | Function |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 (L) | keysL1 / keysL2 / keysL3 | 100 / echo / 28 % | 100 / echo / 29 % | 94 / echo / 38 % | 95 / echo / 34 % | 100 / echo / 48 % | arpeggio (never rests), automatic lead echo, sparkle |
| 2 (L) | pluckL1 / bellL / wind | 27 / 14 / 42 % | 15 / 4 / 40 % | 13 / 20 / 46 % | 15 / 16 / 22 % | 17 / 11 / 0 % | ostinato, bells, clarinet/flute |
| 3 (L) | pluckL2 / percL / lead2 | 9 / perc / 44 % | 24 / perc / 63 % | 25 / perc / 30 % | 25 / perc / 22 % | 18 / perc / 84 % | guitar, brushes, voice |
| 4 (C) | bass / kick / lead | 98 / 0 / 22 % | 100 / 0 / 14 % | 98 / 0 / 33 % | 100 / 0 / 24 % | 88 / 0 / 32 % | bass (never rests), **idle**, lead |
| 5 (R) | keysR1 / keysR2 / keysR3 | mirror of SID 1 | | | | | |
| 6 (R) | pluckR1 / bellR / brass | 9 / 5 / 10 % | 24 / 5 / 42 % | 25 / 19 / 15 % | 25 / 13 / 24 % | 18 / 5 / 16 % | guitar, bells, flugelhorn |
| 7 (R) | pluckR2 / percR / vib | 26 / perc / 16 % | 15 / perc / 9 % | 12 / perc / 32 % | 15 / perc / 50 % | 15 / perc / 6 % | ostinato, shaker, vibes |
| 8 (C) | padL1-3 | 99 % | 100 % | 99 % | 100 % | 100 % | pads (never rest) |
| 9 (C) | padR1-3 | doubling | doubling | doubling | doubling | doubling | **doubling only** |
| 10 (C) | echo / atmos / spare | echo / 0 / 0 % | echo / 0 / 0 % | echo / 0 / 0 % | echo / 0 / 0 % | echo / 0 / 0 % | **echo only, two voices idle** |

Findings:

- Of 30 voices, 9 carry no composed notes in any of Regions 6-10: `kick`, `atmos`, `spare` (idle) and
  `keysL2`, `keysR2`, `padR1-3`, `echo` (automatic copies). SIDs 9 and 10 have no composed purpose at all.
- Six voices form a bed that never stops: `keysL1`, `keysR1` (94-100 %), `padL1-3` (99-100 %) and `bass`
  (88-100 %). Every region therefore has the same harmonic carpet from first to last bar. No passage is ever
  carried by the melodic voices alone; this is a large part of why the level and density never change.
- The melodic voices (SIDs 2, 3, 6, 7 voice 3, and `lead`) are active 10-60 % of the time and mostly take
  turns (the relay). Two genuinely independent melodic lines sound together only in a few places:
  `r08-angels` bars 9-14 (lead + Barnes alto on brass), `ships2` bars 5-8 (bells Three Ships + clarinet God
  Rest Ye line), the R7 `interlude` fragments (vib, clarinet, voice in alternation, not together), and
  `r09-interlude` (Adeste head + Away in a Manger, but with the 3/4 tune bent into 4/4).
- **Real counterpoint is almost absent.** The secondary lines are either (a) parallel doublings (thirds in R6,
  sixths in R8, octaves in R7/R9/R10), or (b) one-note-per-chord guide-tone chains from `guide_line()`/
  `guide()`, which are not singable lines: no rhythmic independence, no motivic content, leaps chosen by
  nearest pitch rather than by line. Voice leading in the accompaniment is handled by `voice_progression`
  (good: minimal motion), but that makes the arpeggios and pads move in the same block rhythm as the chords,
  so the inner voices are never independent of the harmony either.
- Judged against the user's reference to Bach, Beethoven and Mendelssohn: at present the regions show
  arranging (assigning a tune to instruments over chords), not contrapuntal composition.

How to give all ten SIDs a purpose, without breaking the 8-UltiSID rule:

- **Let the bed rest.** In each region, write at least two passages of 8+ bars where `keysL1/R1` and the pads
  rest and the texture is carried by two to four melodic lines (fugato, canon, duo). The pads return as an
  event.
- **Use SID 4 voice 2 (`kick`) as a second bass or a sync modulator** (R7 fix in section 11), not as idle.
- **Turn SID 9 into a written low string section in R7 and R9.** Re-set `S.voice_opts("padR1", unison=None)`
  (and padR2/R3) from the module for these regions and write the cello/viola lines there, doubling only what
  the 8-SID version already has in another voice, so the essentials stay on SIDs 1-8 but the stereo orchestra
  gains real divisi when SID 9 exists.
- **Turn SID 10 into a written descant/halo in R8** (`atmos`, octave 6, slow attack), and keep `echo`.
- **Antiphonal orchestra for the R7 climax:** `keysL1-3` (SID 1, left) and `keysR1-3` (SID 5, right) with
  `inst="strings"` as two string choirs answering each other phrase by phrase, `padL1-3` (SID 8, centre) as
  sustained winds, `brass` and `wind` as soloists. That is a "huge stereo orchestra" with the existing roles.

Fugato, canon and cantus-firmus passages that would astonish (each checked for metrical fit; harmony to be
verified with `tools/analyze_score.py` after writing):

1. **R9 fugato on the Adeste head** (replace `r09-interlude`, 8 bars 4/4). Subject = the first two bars
   (`Ab4:2 Eb4:1 Ab4:1 Bb4:2 Eb4:2`, a 1-5-1-2-5 arpeggiated head that composers have long used fugally).
   Entries every two bars: bass (`r06`-style deep instrument, Ab1, subject in the tonic), `brass` (tenor,
   answer on Eb3, tonal answer: the opening Ab-Eb becomes Eb-Ab), `wind` (alto, subject on Ab4), `lead`
   (soprano, answer on Eb5). Each voice continues with a free counter-subject in eighths derived from "joyful
   and triumphant" (`G4 Ab4 Bb4 C5`). Pads and arpeggios rest. The last entry runs straight into the
   four-part chorale refrain (R9 fix 1). This is the single most "Bach" moment the material offers.
2. **R6 cantus firmus in the deep bass.** Under the second Three Ships statement, the bass plays the God Rest
   Ye chorus ("O tidings of comfort and joy") in fourfold augmentation in octave 1 (`G1:8 Ab1:4 G1:4 ... C1:16`)
   on the sustained `r06_deepbass` instrument, while Three Ships (in 6/8 proportions) and a free reed
   counter-line move above. It realises the region's deep-bass character and combines the two carols
   contrapuntally rather than by alternation.
3. **R6 fugato on "God rest ye merry, gentlemen"** at the opening of `rest-ye2`: subject `C5 G5 G5 F5 Eb5 D5
   C5 Bb4` in C minor, answer at the fifth (`G4 D5 D5 C5 Bb4 A4 G4 F4`, with A-natural for G minor), entries
   in deep bass, brass, reed and lead two bars apart, then the full tune on the lead over the last entry's
   continuation, opening into E-flat major at "comfort and joy".
4. **R8 canon on "Angels we have heard on high"** (verse, not melisma): the verse head `A4 A4 A4 C5 C5. Bb4
   A4` in canon at one bar's distance at the octave between `lead` (octave 5) and flute (octave 4), over a
   tonic-dominant pedal (`Fmaj9` / `C13sus4/F`), with the bells answering in a third voice at two bars.
   Repeated-note heads make canons audible; the harmony is static enough for a 3-voice stretto.
5. **R8 two carols as cantus firmus and descant:** It Came Upon the Midnight Clear in long notes (each 6/8 bar
   as one 3/4 bar, already the case) on `inst="strings"` pads, with the Gloria melisma in octave 6 on the
   interlocking bells as a florid descant above it in the second Midnight statement. Check every downbeat for
   seconds; adjust the melisma's pitch level per bar if needed.
6. **R7 two-part invention as the recital accompaniment.** In the verse bars 1-11, write the `ep` piano part
   as two independent hands that imitate the "O holy night" head (`E4 E4 G4`) in the left hand one bar after
   the voice, instead of block chords. Small, but it is what distinguishes a composer's accompaniment from a
   pattern.
7. **R7 coda canon:** "O night divine" (`F5 Eb5 Db5`) as a three-voice canon at two beats (vib octave 5,
   lead2 octave 4, brass octave 3) over a Db1 pedal, fading. It is short and the descending stepwise line makes
   a natural cascade.
8. **R9 Away in a Manger canon** (manger2, 3/4): melody in `lead2`, the same melody one bar later in the flute an
   octave higher for bars 1-4 only (the first phrase is built on I and IV and tolerates the overlap; check bars
   3-4, `Eb5 Eb5 F5` against `Ab4 C5 Db5`).

## 13. Top fixes across Regions 6-10, ranked by impact on the listener

1. **R7 as the peak:** recital texture in the verse (lead2 + `ep` only, bars 1-11), climax melody on `lead` in
   octave 5 over `strings`, a real dominant and the Ab5 top note, `knees` bars 17-24 the loudest 30 s of the
   cycle (lead dyn 13-14; lower R8/R9 climaxes to 11).
2. **R7 rhythm:** replace `to34()` by a pulse = 1.5 beats mapping (even 12/8, same block lengths).
3. **R6 deep bass:** hand-written octave-1 sustained bass (`r06_deepbass`, triangle, ADSR 6/0/15/10), Eb1
   pedal and slow stepwise descent; remove `two_feel`/`_ts_bass`.
4. **R8 sublime:** remove all percussion; melodies in octave 5-6; slow high arpeggios with opposite-phase
   sid1/sid5 filter swells; `atmos` halo and a longer echo on SID 10.
5. **Break the R6/R8/R9 template with real counterpoint:** an Adeste fugato in R9 (four entries, bed silent),
   a God Rest Ye cantus firmus in the R6 deep bass, an Angels verse canon in R8; different forms and block
   lengths, at most one melody relay per region, no identical percussion strings.
6. **R9 orchestral chorale:** final "adore him" as four written parts (lead/wind/brass/deep bass) over
   strings, built as a terrace; remove the five-octave doubling.
7. **One statement per dress:** R6 Three Ships three times in 6/8 proportions (3/4, eighth = 0.5), R8 Gloria
   refrain three times (lead, bells alone, canon), R9 second Adeste verse on flute with a written brass
   countermelody.
8. **Clear octave 4:** move arpeggios above the melody (`lo="Eb5"`, `octave=1`) or the melody above the
   arpeggios in every carol block; target melody salience above 0.4 everywhere (now 0.17-0.36 in five blocks).
9. **Seams:** snow motif once per seam, remove the three back-to-back music boxes, and rewrite the R10 `outro`
   bell line so the loop does not repeat 16 bars of Region 1's intro.
10. **Harmony and cadences:** keep God Rest Ye minor until "comfort and joy", one real dominant (with b9) per
    region, a descending chromatic bass under the second Gloria refrain, deceptive and plagal-minor cadences
    instead of sus4 -> 6/9 every time; delete all Jingle Bells heads in Regions 6-9.
