# Region 8 "Gloria" (F major): spherical and sublime

Module: `music/regions/r08_gloria.py`. Build: `.venv/bin/python music/cycle.py 8`. 330 beats (about 290 s).
Rewritten for the refinement pass (`docs/briefs/refine.md`) from the review `docs/reviews/composition-r06-r10.md`.
Render and measurements: see "Render and measurements" at the end.

## Form

| Block | Bars | Beats | What happens |
| --- | --- | --- | --- |
| r08-sphere | 8 | 32 | No bed. High-passed "frost" figures on SID 1 (left, dotted eighths, 4-note cycle) and SID 5 (right, eighths, 5-note cycle) drift against each other. A deep F1 enters in bar 3. The snow motif sounds once, on a ring-modulated glass bell. The flute calls the Midnight Clear pickup (C5-A5) from far away, and SID 10 echoes it. |
| r08-canon | 8 | 32 | Angels We Have Heard on High, both verses, as a canon at the octave: the voice alone (bar 1), the flute an octave higher one bar later, star bells two octaves higher two bars later (handed left/right note by note). In the second verse the horn plays the verse head in twofold augmentation. Deep F pedal. No pads, no arpeggios. |
| r08-gloria | 13 | 52 | Gloria refrain, first time: lead in octave 5-6, the Barnes alto on the horn, pads, slow arpeggios in octave 5-7 whose filters open on one side while they close on the other. The flute's last canon bar overlaps the entry. Second time (bar 7): the refrain on glass bells alone, no lead, over a bass that falls F E Eb D Db C, ending deceptively on Dbmaj7. SID 10 holds A6 above the falling bass. |
| r08-midnight | 17 (3/4) | 51 | It Came Upon the Midnight Clear on the flute with a written counter-melody on the voice (tenor register) and the deep bass: three players in phrase 1. Pads enter in phrase 2, the frost figures in phrase 3 (the D-minor phrase), a halo on SID 10 in phrase 4. Phrase 2 ends deceptively on Dm9, which leads into the A9 of phrase 3. |
| r08-interlude | 8 (3/4) | 24 | The bed rests again: frost, deep bass, the pickup call on the voice with its echo on SID 10, and the Gloria cascade in its 3/4 form on star bells, one step lower each time (A, G, F). |
| r08-midnight2 | 17 (3/4) | 51 | Midnight Clear as a cantus firmus on band-passed sawtooth strings (SID 8, widened by the detuned SID 9), two choir voices under it, organ points in the bass (F in phrase 1, C in phrase 4). The Gloria cascade is the descant in octave 6-7 on star bells. Phrase 3 has no descant. |
| r08-excelsis | 14 | 56 | Second Angels statement. Verse on the horn with a flute descant that climbs to F6. Then the refrain as a canon: lead, and the flute a diatonic fifth lower two beats later, with all ten SIDs (see "SID plan"). "In excelsis Deo" ends on Db69 - Eb(add9), answered by glass bells, and the tag is the flute alone over F - Dm7 - Bb69 - F/C - Bbm6 - F. |
| r08-outro | 8 | 32 | Low-passed shimmer returns. The voice says the verse head once more in augmentation. D-flat major (bVI of F, IV of A-flat) with the snow motif in A-flat, augmented, once; Eb13sus4 - Eb13 into Region 9. |

Differences from Regions 6 and 9 in form: no "carol A, carol B, interlude, B, A" template; the block lengths are
8 / 8 / 13 / 17 / 8 / 17 / 14 / 8 bars; there is no percussion; three passages have no harmonic bed at all
(sphere, canon, interlude: 88 beats, about 77 s).

## Carol transcriptions (as used, in F; quarter = 1 beat)

Unchanged from the first version. Angels We Have Heard on High ("Gloria", arr. E. S. Barnes), melody and alto
checked against the LilyPond score in the English Wikipedia article:

- Verse: `A4 A4 A4 C5 | C5. Bb4 A4(2) | A4 G4 A4 C5 | A4. G4 F4(2)`.
- Refrain: `C5(2) D5 C5 Bb4 A4 | Bb4(2) C5 Bb4 A4 G4 | A4(2) Bb4 A4 G4 F4 | G4. C4 C4(2) | F4 G4 A4 Bb4 |
  A4(2) G4(2)`; the second ending adds `F4(4)`.

It Came Upon the Midnight Clear (R. S. Willis, "Carol"), from the Wikipedia LilyPond score in B-flat 6/8,
transposed to F; one 6/8 bar is one 3/4 bar.

Derived material (not carol text, and written as such):

- `ANG_AUG`: the verse head at half speed (`A:2 A:2 A:2 C:2 C:3 Bb:1 A:4`).
- `ANG_ANSWER`: the melisma a diatonic fifth lower (the follower of the refrain canon).
- `CELL`: the Gloria cascade in 3/4. The melisma cell is "half note, four descending eighths"; here the half
  note is a quarter (`C:1 D:.5 C:.5 Bb:.5 A:.5`), so one cell fills one 3/4 bar.
- `MID_COUNTER`: the tenor counter-melody to Midnight Clear.

## Counterpoint (where the lines are real)

Each passage was checked with a small interval checker (vertical seconds, sevenths and tritones by beat, and
parallel fifths and octaves) and then with `tools/analyze_score.py`.

1. **Verse canon, four to five lines** (`r08-canon`): voice (leader), flute (+1 bar, +1 octave), star bells
   (+2 bars, +2 octaves), horn (augmentation, second verse), bass pedal. The follower is above the leader, so
   the one unavoidable second (the passing B-flat against the held A) is a major seventh, not a minor ninth.
   The last bar of the flute's canon overlaps the first bar of the refrain.
2. **Gloria with the Barnes alto** (`r08-gloria`, first refrain): lead, horn (alto), bass. The bass was
   rewritten after the check: `D C A G` under "in excelsis" (contrary to the tune) instead of `D G A Bb`, which
   made parallel octaves with the tune.
3. **Midnight Clear duet** (`r08-midnight`): flute and voice, 0 findings in the checker. The counter-melody
   moves when the tune holds (bars 4, 8, 12, 16) and falls when the tune rises (bars 3, 6).
4. **Two carols at once** (`r08-midnight2`): Midnight Clear as the cantus, the Gloria cascade above it. The
   start note of each cell was chosen by a search over all start notes against the tune and the chord of that
   bar (cells start on C, A, G; the search rejected the plain sequence C-Bb-A-G in bar 2, where B-flat rubs
   against the tune's C). 0 findings in the checker; the analyser reports the upper neighbour B-flat of the A
   cell against a held A in the choir (half a beat each).
5. **Refrain canon** (`r08-excelsis`): lead and flute, a fifth apart, two beats apart. The two parts are
   complementary: when one holds its long note, the other runs. A search over delays of 1 to 6 beats and all
   diatonic intervals found this pair (and the fourth above) free of strong-beat seconds. The canon at the
   octave at two beats, tried in the first version, fails on A against B-flat. The horn tenor and the bass were
   rewritten after the check (no parallel octaves with either canon voice).

## Harmony

- Real dominants: C9 and C13 at the refrain cadences, A9 - Dm9 - G9 - C13 in Midnight Clear's third phrase.
- Chromatic bass under the second Gloria refrain (review fix 3): `Fmaj9 - C9/E - Ebmaj9 - Bb69/D - Dbmaj7#5 -
  C13sus4 - C13`. The melody's held A is the augmented fifth of Dbmaj7#5 (F/Db). `Ebmaj9` replaces the review's
  `F7/Eb`, and `Bb69/D` replaces `Bbmaj7/D`, because the major sevenths rubbed against bell notes that still ring.
- Cadences: deceptive (refrain 2 ends on Dbmaj7; Midnight phrase 2 ends on Dm9), bVI - bVII - I
  (Db69 - Eb - F at the end of the canon), plagal with a minor subdominant (F/C - Bbm6 - F in the tag). No
  cadence has a bell tag on the final chord.
- Organ points in the second Midnight Clear: F under phrase 1, C under phrase 4.

## SID plan

| SID | Sphere, canon, interlude | Gloria and Midnight Clear | Refrain canon (all ten SIDs) |
| --- | --- | --- | --- |
| 1 (L) | frost figures (high-pass), 3/4-beat notes | slow high arpeggios, filter opposite to SID 5 | arpeggios; echoes of the lead |
| 2 (L) | glass or star bell (left half of the line), flute | flute (tune or descant), bells | flute = canon follower; glass bell |
| 3 (L) | voice (canon leader, calls) | voice (counter-melody) | harp figure, left |
| 4 (C) | deep bass | deep bass; lead (refrain) | lead = canon leader; bass |
| 5 (R) | frost figures, 1/2-beat notes | slow high arpeggios | arpeggios; echoes of the lead |
| 6 (R) | glass or star bell (right half), horn (augmentation) | horn (Barnes alto) | horn tenor; glass bell |
| 7 (R) | - | - | harp figure, right |
| 8 (C) | - | pads; in Midnight 2 the cantus and the choir (band-pass) | pads |
| 9 (C) | - | detuned double of SID 8: chorus on the cantus firmus | detuned double of the pads |
| 10 (C) | echo of the call (`spare`), halo (`atmos`), echo of the voice | halo: a held tone above the falling bass | halo line |

SIDs 9 and 10 are optional layers. Without them the cantus has no chorus, and the halo and the long echoes are
missing; every tune, bass and counter-line is on SIDs 1-8. SID 9's three voices are defined in `kit.py` as
followers of the SID 8 pads and cannot carry their own notes without a `kit.py` change, so the region puts
the material that gains most from a detuned double (the cantus firmus) on SID 8.

SID techniques used here and nowhere else in Regions 8-10:

- **Ring modulation** (`r08_glass`, `ring()`): the bell voice is ring-modulated by its neighbour voice an
  octave higher. The neighbour plays the same rhythm on `r08_mute` (attack 0, decay 0, sustain 0: an 8 ms
  blip, then silence, while its oscillator keeps the pitch). SIDWave's `source_note` would do this with hidden
  notes, but the render oracle (`tools/render_fidelity.py`) reports hidden notes as extra gates, so the source
  notes are scored.
- **High-pass filter** (`r08_frost`): SIDs 1 and 5 switch to a 2.5 kHz high-pass while the frost figures play,
  so only the air of the notes is left. The first figure note of the region starts on beat 3: a figure note on
  frame 0 directly after the previous section's arpeggio lost its onset in the render.
- **Band-pass filter** (`r08_choir`): SID 8 becomes a resonant band-pass (1.2 kHz, resonance 10) for the
  cantus firmus, with a slow cutoff curve.
- **Moving stereo**: `interlock()` hands a line between SID 2 and SID 6 note by note; the arpeggio filters of
  SID 1 and SID 5 move in opposite phase; the frost figures have different note lengths and cycle lengths.
- **Hand-written echo** on SID 10 (`echo_of()`, 1.5 beats = 66 frames) for the calls, which are leaps. It is
  not used on stepwise lines, where a long echo makes seconds.

## Review findings

| Finding (review section 6) | Result |
| --- | --- |
| 1. Rhythm section contradicts "sublime" | Fixed. No `percL`/`percR` line in the region. |
| 2. Gloria melisma eight times | Fixed. Three statements: lead with alto, glass bells alone, canon. The intro and outro quotes are gone. The 3/4 cascade is a derived motif, used as a descant. |
| 3. Two Angels statements in the same dress | Fixed. Verse: canon without bed, then horn with flute descant. Refrain: three dresses, three harmonisations. |
| 4. Verse in quarter notes inside the arpeggio register | Partly rejected. The verse rhythm is the carol's and is kept; the canon and the augmentation give it rhythmic life. No arpeggio shares its register (there are none in the canon). |
| 5. Midnight Clear crowds 100-300 Hz | Fixed. No octave-3 guide line, no guitars; the bass is one sustained note per bar or longer. |
| 6. Jingle Bells heads | Fixed. Removed. |
| 7. Vibes in parallel sixths | Fixed. `sixth_below()` and the vibraphone are gone from the region. |
| 8. Same form as Regions 6 and 9 | Fixed. See "Form". |
| Fix 1: `echo` delay per region | Rejected as written: voice options are global in `kit.py`. A hand-written echo on `spare` replaces it. |
| Fix 4: descant above the clarinet in octave 5 | Changed. The tune is on the flute in octave 5, so the counter-melody is below it, in octave 4. |
| Section 11, items 3, 4, 8 (band-pass strings, high-pass frost, moving stereo) | Done. |
| Section 12, canon 4 (verse canon) and 5 (two carols as cantus and descant) | Done; the cantus is at normal speed, not in long notes, so that the tune stays recognisable. |

## Helpers that Region 9 imports

`interlock`, `later`, `pslice`, `fresh`, `pads_i`, `ring`, `_Capture`, and the instrument `r08_flute`.
`fresh()` forgets the voicing state of the previous region, so the region is the same alone and in the cycle.

## Known weaknesses

- The verse canon's third voice is two octaves above the leader and ends each bar on the same pitch class as
  the leader two bars earlier, so a few octaves between voice and bells are parallel.
- The glass bell's sustain is low but not zero: a bell note rings until its side's next note. `interlock(...,
  ring=1)` limits this to one beat where a ringing note would rub against the next chord.
- SIDs 3 and 7 are silent for long stretches. This is intended (space), but they have no part in the sphere
  passages.
- Claude cannot hear. The balance between the band-passed cantus and the star-bell descant, and the level of
  the frost figures, are set from measurements, not by ear.
