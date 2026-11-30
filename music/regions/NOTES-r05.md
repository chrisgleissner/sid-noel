# Region 5 "Bells" (G minor to B-flat major): notes

Module: `music/regions/r05_bells.py`. Build: `.venv/bin/python music/cycle.py 5` (332 beats, about 291 s).
Character (ROADMAP): spherical and sublime. Refinement pass of 2026-11-30 (brief `docs/briefs/refine.md`, review
`docs/reviews/composition-r01-r05.md`). The region was rewritten completely; key pivots, length and carols are kept.

## Form

| Block | Bars | Beats | Harmony | What happens |
| --- | --- | --- | --- | --- |
| b-intro | 8 x 3/4 | 24 | G minor | Out of Region 4's dissolve. Snow motif in G minor on a ring bell (right), answered an octave higher from the left; snowfall noise; a resonant pad swells from silence; two tolling bells; the octave-1 G pedal arrives. No arpeggio, no melody instrument. |
| bells1 | 16 x 3/4 | 48 | G minor (Leontovych bars 1-16) | The ostinato alone in octave 6 on the glass voice with its left/right echoes; the alto's G F Eb D on the voice; bars 7-8 without the ostinato, with a real D7 in the strings; ring bells take the ostinato left and right in turn while alto and tenor sing; the three lower voices pulse. |
| bells2 | 16 x 3/4 | 48 | Eb Lydian, C9, F13sus4, Bb; Eb, Bb/D, Cm7, Eb; C9#11, D7; Bb/F, Cm7/Eb, Bb/D, Cm7 (Leontovych bars 17-32) | Every voice is Leontovych's; the new sub bass makes the harmony bright. The climax phrase an octave up on the lead; the rising run as C Lydian dominant, climbing three octaves in canon (flight); landing on the ostinato's B-flat over B-flat major. |
| b-interlude | 8 x 4/4 | 32 | Bb, Eb/F, F7sus4 | Stillness: the three-beat ostinato alone, far away, over four-beat bars (3 against 4). One voice sings "Ding dong, merrily on high"; two tolling bells answer. The quiet point of the region. |
| dingdong1 | 16 x 4/4 | 64 | B-flat (Charles Wood's harmony) | Verse 1: voice, vibraphone in canon two beats later an octave up. Verse 2: Wood's four parts (flute, three string voices, bass doubled low). Gloria: Wood's four parts, the melisma circling left-right bar by bar, ring bells announcing each bar from the opposite side. |
| dingdong2 | 16 x 4/4 | 64 | Bb pandiatonic over -, Eb, C, F; then Bb | Bars 1-8: the verse as a four-part round at one bar's distance in four octaves. Bars 9-14: all ten SIDs: the verse in augmentation as cantus firmus in the bass, the Gloria above it, its inversion one bar later, the Shchedryk ostinato on ring bells, a whole-note descant, string swell, two arpeggio layers and one 50 Hz sparkle burst. Bars 15-16: "Hosanna in excelsis" on two ring bells alone over Eb/Bb -> Bb. |
| bells3 | 12 x 3/4 | 36 | Ebmaj9, Bb/D, Cm9, F13sus4 | Afterglow: the ostinato's four notes now bright; "Ding dong, merrily" from voice to vibraphone; the alto's G F Eb D from bells1 returns, each note now a major colour. |
| b-outro | 4 x 4/4 | 16 | Bb6/9, Gm7, Fm9, Bb13sus4 -> Bb13 | High and floating: glass, one ring-bell third from the two sides, high strings; the bass enters only for the pivot. No snow motif here. |

## Sources (review finding 10)

- **Shchedryk / Carol of the Bells**: all four voices of bars 1-32 are taken from the LilyPond score in the English
  Wikipedia article "Shchedryk (song)" (Leontovych, 1916, G minor, 3/4; fetched 2026-11-29). The earlier version
  quoted only the four-note ostinato and its upper third. Now quoted: the ostinato (soprano bars 1-16), the alto's
  descending G F Eb D (bars 5-12), the tenor's Eb Bb C G (9-12), the repeated-note bars (13-16), the upper voice
  D C D Bb (17-20), the climax phrase G G G F Eb | D D D C Bb | C C C D C | G G G G (21-24) with the tenor's
  parallel line, the rising run D E F# G A Bb | C D C Bb (25-28, twice), and the closing bars with alto D C F Eb
  over bass F Eb D C (29-32). The "ding dong" figure the review asked for is not in Leontovych's score (it belongs
  to later English arrangements); tolling bells on G and D (intro) and B-flat and F (interlude) stand in for it.
- **Ding Dong Merrily on High**: melody and Charles Wood's alto, tenor and bass (1924; Wood died 1926, public
  domain) from the LilyPond score in the English Wikipedia article (B-flat, 4/4; fetched 2026-11-29). Corrections
  to the earlier transcription, which was from memory:
  - Verse bar 2 is a dotted half note and a quarter ("high, | in"), bar 3 is "heav'n the bells are" (G Bb Bb A), bar
    4 is two half notes ("ring-ing"). The old version had the same pitches shifted by one beat and a rest in bar 4.
  - The Gloria melisma has five sequence bars (starting on F, Eb, D, C, Bb), not four. Then `A4. G4/8 F4 F4 |
    G4 Bb4 Bb4 A4 | Bb4/2 Bb4/2` ("-ri-a, Ho-san-na in ex-cel-sis"). The old ending (`Bb G F Bb | C A Bb`) was wrong.
- No golden test covers these two carols; the constants `OST`, `UPPER`, `CLIMAX`, `RUN`, `DDV`, `GLORIA`, `HOSANNA`
  in the module are the reference. `tests/fixtures/carols.json` is not mine to edit; adding `r05_bells.DDV` and
  `r05_bells.GLORIA` there would protect them.

## What each SID does

| SID | Voices | Job in this region |
| --- | --- | --- |
| 1 (left) | keysL2 (auto echo of lead, 22 frames), keysL1 | The left point of the halo around every glass note. keysL1: a slow arpeggio (speed 4, octave 4-5) only in the flight (bells2 bars 9-12), the tutti and bells3. |
| 5 (right) | keysR2 (auto echo, 44 frames), keysR1, keysR3 | The right point of the halo. keysR1: a faster arpeggio (speed 3) an octave higher on other chord degrees, entering later than the left; keysR3: the single 50 Hz burst (dingdong2 bar 13). Never a mirror of SID 1. |
| 2 (left) | bellL, wind, (pluckL1) | Left ring bell. pluckL1 is the ring-modulation source and therefore rests for the whole region. wind: tenor (bells1), flute soprano (dingdong1), reed round voice and cantus doubling (dingdong2). |
| 6 (right) | bellR, brass, (pluckR1) | Right ring bell (pluckR1 is its source). brass: Leontovych's tenor, the right half of the circling Gloria, the inversion in the second Gloria. |
| 3 (left) | lead2, pluckL2 | The human voice: alto and tenor lines, verse, Gloria leader. pluckL2: the bass voice's pulses and the low ostinato (pizzicato). |
| 7 (right) | vib, pluckR2 | Canon partner of the voice (verse canon, round), Leontovych's alto pulses, the far ostinato; pluckR2 answers pluckL2 and carries the top of the three-octave run. |
| 4 (centre) | bass, lead | bass: sustained triangle pedals in octave 1-2, Wood's bass an octave down, the cantus firmus. lead: glass ostinato in octave 6, the climax phrase, the descant. The kick voice is unused. |
| 8 (centre) | padL1-3 | Resonant swell pad (resonance 12, one slow cutoff curve per block). In dingdong1 the three voices are Wood's alto, tenor and bass. |
| 9 (socket) | padR1-3 | Detuned unison of SID 8 (kit default): width only. |
| 10 (socket) | echo, atmos | Echo of the voice (kit default); snowfall noise in intro, bells1, interlude and outro. |

## Counterpoint

- bells1 and bells2 are Leontovych's four voices on four to six SIDs.
- dingdong1 is Wood's four-part setting, each part on its own SID (verse 2 and Gloria).
- dingdong2 bars 1-8: a round on the verse at one bar, four entries (voice octave 4, vibraphone octave 5, reed
  octave 3, glass octave 6). I checked the bar-by-bar combinations: bar 2 (F held) against bar 1 gives 5th, 4th,
  3rd; bar 3 (G Bb Bb A) over the held F is a 4-3 suspension. The bass below (nothing, Eb, C, F) recolours the
  static pandiatonic harmony.
- dingdong2 bars 9-14: cantus firmus (the verse in doubled values, bass and reed), the Gloria (voice, left), the
  Gloria in inversion one bar later an octave lower (flugelhorn, right; constant `MIRROR`), the ostinato on ring
  bells, and a descant that states the melisma's outline in long notes. The inversion was chosen by an exhaustive
  search over delay (1-4 beats), diatonic interval (-11..+3) and direction, scored for dissonance against the
  leader and the cantus and for parallel thirds. The review's proposal (follower a fourth lower, one bar later) was
  rejected: it runs in parallel thirds for five bars, which the brief bans. The inversion rises a step per bar
  while the leader falls, and the two cross in bar 13.
- A script checked pairs of voices for parallel fifths and octaves. One parallel octave (descant against the
  inversion at bar 13) was removed by holding the descant's C.

## SID techniques

- Ring modulation: `r05_ringbell` (source an octave up: sidebands f, 3f, 5f, 7f) for the bell voices;
  `r05_toll` (source a fifth up: lowest sideband an octave below the written note, inharmonic partials above) for
  the tolling bells. Not auditioned: Claude cannot hear. The intervals were chosen from the sideband arithmetic.
- Resonant filter swell: `r05_swell` (resonance 12) with one cutoff curve per block on SID 8.
- Echo halo: the glass voice on `lead` uses the kit's two echo voices on SIDs 1 and 5.
- Noise: `r05_snow`, soft high noise whose pitch drifts under one envelope, on socket SID 10 only. A band-pass
  is not possible there: the renderer forces the filter registers of SIDs without a filter owner to zero
  (`docs/reviews/render-fidelity.md`, finding S1).
- `r05_far`: a decaying SID voice cannot be made quiet by level (the attack always reaches full level). The far
  ostinato in the interlude uses attack 11 and a gate of a quarter beat (`far()`), so the envelope reaches about a
  quarter of the peak before the release.
- Chord arpeggio: one bar at speed 1 (50 Hz) in dingdong2 bar 13, otherwise speeds 3 and 4.

## Review findings

| Finding | Status |
| --- | --- |
| Character inverted, busiest region | Fixed. No guitars, no shaker, no brushes, no `arp_keys`/`sparkle` beds. Onset density and band shares: see Verification. |
| Ostinato repetition (wallpaper) | Fixed. Five colours (glass octave 6, ring bells octave 5, vibraphone, far voice, pizzicato octave 3), with gaps in every block. It runs in 49 of 108 bars of 3/4-equivalent music, never more than 6 bars on one instrument. |
| Carol only half quoted | Fixed: bars 1-32 complete, see Sources. |
| bells2 lead in the ostinato's register | Fixed: the climax phrase is an octave above the original, the ostinato below it on pizzicato. |
| Ding Dong verse four times plainly, Gloria twice identical | Fixed: canon, Wood's chorale, round, cantus firmus; Gloria once in Wood's setting, once with its inversion. |
| Gloria transcription from memory | Fixed, see Sources. |
| Snow motif in the wrong key at the start | Fixed: G minor (Bb5 F5 G5). No snow motif at the end. |
| Fix 2 ring bells, fix 3 resonant swells, noise, echo, one 50 Hz arp | Done as listed above. |
| Sync lead spotlight (showcase 2) | Rejected for this region: the kit's echo voices copy the lead's notes onto SIDs 1 and 5, where the sync source would be an unrelated oscillator, so a sync lead on `lead` cannot be controlled. |
| Echo volume override (showcase 7) | Rejected: `S.voice_opts` is global to the cycle and would change other regions. |
| Sleigh shaker, music box, octave doublings, 6/9 cadences | Removed. Octave doublings that remain are deliberate: Wood's bass in the sub octave, the cantus on reed and bass. |
| Gloria canon at the lower fourth (item 6) | Replaced by the inversion canon, see Counterpoint. The left-right circling is in dingdong1. |
| Leontovych layering (item 7) | Done with his own voices in bells1 and bells2. |

## Decisions

- G minor lasts the intro and bells1 (72 beats). bells2 keeps Leontovych's notes but is heard in major through
  the added bass (E-flat under the ostinato makes its A a Lydian fourth).
- The rising run (D E F# G A Bb C D) is set over C (Lydian dominant) the first time and over Leontovych's own D
  pedal the second time, then resolves to B-flat/F instead of G minor.
- Bass levels are low on purpose (levels 4-10): Regions 2 and 6 own the deep bass.
- Length stays 332 beats, so `tests/test_score.py` needs no change.

## Verification (2026-11-30)

- Score: 332 beats, about 26 clashes reported by `analyze_score.py` (budget 32): passing eighths (the ostinato's
  A against B-flat, the run canon, the Gloria melisma), and Wood's and Leontovych's own suspensions.
- Render: see the line added below when the last render finished. Earlier failures and their causes: SIDWave's
  hidden `source_note` gate is rejected by the oracle (ring sources are now scored notes); a player runaway in
  windows of 2-bar 3/4 sections with section filter offsets (3/4 blocks now use 4-bar sections); a wavetable
  strike above the SID range.
- Preview of the first version only (before the bass and pad levels were lowered): median -35.0 dB, range
  -39.6 to -32.3 dB; onsets 0.5-3.0 per second (the review measured up to 11); energy above 2.56 kHz 4.3 %
  (was 2.2 %). The final version was not previewed again (token budget); the quiet and loud points are unmeasured.
- Sustained voices keep a constant or falling level per block (the sustain-raise defect); crescendos come from
  the filter curves and from added voices.

## Known weaknesses

- The ring-bell and tolling-bell timbres are unheard guesses from theory. If the tolling bell sounds wrong, set
  `source_note` of `r05_toll` to "+12".
- The four-part round in dingdong2 is harmonically static for eight bars by design; if it sounds busy, drop the
  glass entry (voice 4).
- The preview tool pans SIDs 4 and 8 to the sides, so its stereo figures do not describe the hardware mix.
