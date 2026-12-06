# Region 4 "Window" (B-flat major): notes

> Status 2026-12-06: this file describes an earlier piano-trio version of the region. The current region (the 5/4
> hocket of We Wish You a Merry Christmas, unchanged by revision 5) is described by the docstring of `r04_window.py`.
> Current form: 460 beats, 293.7 s (4:54), 94 BPM (32 frames per beat), blocks `w-clock` (10 bars of 5/4),
> `w-hocket1` (20), `w-jolly` (12), `w-augment` (15), `w-ladder` (18) and `w-outro` (17 bars). The rest of this file
> is not current.

Module: `music/regions/r04_window.py`. Build: `.venv/bin/python music/cycle.py 4` (332 beats, about 291 s).
Character (ROADMAP): quiet piano bar (electric piano, brushes, walking upright bass, jazz voicings). Refinement pass
of 2026-11-30 (brief `docs/briefs/refine.md`, review `docs/reviews/composition-r01-r05.md`). The region was rewritten
completely; the entry and exit keys, the length and the carols are kept.

Idea: a piano trio plays inside. Halfway through, carol singers pass outside the window and the band stops to
listen. The pianist answers alone with a fugato, the band swings again, and for the last verse the singers and the
band join.

## Form

| Block | Bars | Beats | Harmony | What happens |
| --- | --- | --- | --- | --- |
| w-intro | 6 x 4/4 | 24 | F13sus4, F7b9, Bbmaj9, Gm9, Cm9, F13 | The pianist alone, dry: no bass, brushes, pad or bells. The right hand muses on "We wish you a merry" off the beat and ends on the carol's pickup note. |
| wish1 | 12 x 3/4 | 36 | Bb6/9, G7/B, Cm9, F13, Bb9/D, Ebmaj9, Cm7 F7b9, Bb6/9; tag Gm9, Ebmaj9, Cm9, F13sus4 | We Wish as a jazz waltz: tune on the piano over a chromatic bass (Bb - B - C). Upright (two-feel) and brushes enter in bar 5. The vibraphone answers "and a happy new year" in the tag. |
| jolly1 | 16 x 4/4 | 64 | Bbmaj9, F9sus4, Gm9, Dm7, Ebmaj9, Bb/D, Cm9, F13sus4; descending bass Bb A G F, Edim7, G7b9; Ebm6 -> Bb | Jolly as a ballad. Lines 1-2 piano (phrased behind and ahead of the beat), bass from two-feel to walking; line 3 vibraphone an octave up; line 4 piano with the vibraphone in contrary motion; minor plagal close. |
| wish2 | 12 x 3/4 | 36 | Bb, F, Dm, Gm7, Ebmaj7, Fsus4-F, Bb, Ebmaj9 -> Ebm6, Cm7 F7, Bb | The band stops. Wind noise at the window. "Good tidings we bring" by four unaccompanied voices: soprano (left, echo), alto (right), tenor (left), bass (centre strings). The pianist answers alone. The quiet point of the region. |
| w-fugato | 10 x 4/4 | 40 | Bb, F, Bb; Bb/D, Dm7, Cm9, Eb/Bb, Bb/D, Dm7 | Four-voice fugato on Jolly line 1 in eighths; the upright enters with the subject in quarter notes. No comping. |
| jolly2 | 16 x 4/4 | 64 | as jolly1 lines 1-2, then Bb, Dm7/A, Gm9, Gm7/F, Ebmaj9 -> Ebm6, Bb/D, G7b9, Em7b5, Ebmaj9, Dm7, Gm7, Cm9, F13sus4, Bb6/9 | The band swings. Lines 1-2: Jolly on the piano against the Jingle Bells chorus on the vibraphone an octave above (quodlibet), walking bass. Line 3: piano solo paraphrase in octaves across the stereo field. Line 4: vibraphone asks, piano answers. |
| wish3 | 12 x 3/4 | 36 | Gm9, C9, F9sus4, D7b9, Gm7, Ebmaj9 -> Ebm6, Cm7 F7b9, Gbmaj7#11, Ebm9, Bb6/9 | All ten SIDs. The verse passes from the left choir to the right, then both with a descant that climbs an octave. Under the held last note the harmony opens (bVI maj7, iv minor 9, I). |
| w-outro | 8 x 4/4 | 32 | Bbmaj9, Gm9, Ebmaj9, Bb/D, Cm9, Am7b5, D7b9 | The room empties: piano recalls Jolly, bass slows, brushes stop, the wind returns. A far ring bell strikes the dominant in the last two bars. |

## Sources (review finding 10)

- **Jolly Old Saint Nicholas**: checked against the lead sheet published by singing-bell.com (F major, 2/4; PDF
  fetched 2026-11-29; no score on Wikipedia or CPDL was reachable). The old transcription was wrong, as the review
  suspected. Lines 2 and 4 are not a transposed copy of line 1. Correct, in B-flat:
  - line 1 `D5 D5 D5 D5 | C5 C5 C5 | Bb4 Bb4 Bb4 Bb4 | D5`;
  - line 2 `G4 G4 G4 G4 | F4 F4 Bb4 | F4 Bb4 C5 D5 | C5` ("Don't you tell a single soul, what I'm going to say");
  - line 3 as line 1;
  - line 4 `G4 G4 G4 G4 | F4 F4 Bb4 | C5 Bb4 C5 D5 Bb4 | Bb4`.
  The printed rhythm has anticipations at the phrase ends ("-las", "way", "say"); the constants keep them.
- **We Wish You a Merry Christmas**: checked against the singing-bell.com lead sheet (G major, 3/4). "Christmas,
  we" is three equal notes in bars 2 and 4 (the old version had `A4 F4 F4` in bar 4; now `A4 A4 A4`). The
  "Good tidings" refrain, which the old notes left out for uncertainty, is now quoted (`TIDINGS`).
- **Jingle Bells** chorus: the same transcription as Region 1, transposed to B-flat.
- No golden test covers these carols. `tests/fixtures/carols.json` is not mine to edit; `r04_window.JOLLY` and
  `r04_window.WISH` are candidates.

## What each SID does

| SID | Voices | Job in this region |
| --- | --- | --- |
| 1 (left) | keysL1, keysL3 | The pianist's left hand: third and seventh (or sixth) of each chord, held, voice-led by step (`ep`, through the SID's low-pass). keysL2 echoes the descant in wish3 only. |
| 5 (right) | keysR1, keysR3 | The pianist's right-hand comping: two colour tones (9, 13, 5, #11) on off-beat and anticipated rhythms that change per chord. Different notes and rhythm from SID 1. |
| 2 (left) | pluckL1, wind | pluckL1: the piano's singing right hand (`r04_tine`), alto of the fugato. wind: the singers' tenor (wish2), the reed of the left choir (wish3). |
| 6 (right) | pluckR1, brass, bellR | pluckR1: soprano of the fugato, the upper octave of the solo chorus. brass: the singers' alto (wish2), right choir and tenor counter-line (wish3). bellR: the far ring bell in the last two bars. |
| 3 (left) | lead2, percL, pluckL2 | lead2: the singers' soprano. percL: brushes. pluckL2: tenor of the fugato. |
| 7 (right) | vib, percR | The vibraphone guest: answers, the Jingle Bells counter-melody, line 3 and half of line 4. percR: rim clicks on the last beat of every second bar. |
| 4 (centre) | bass, lead | Upright: two-feel, walking, the augmented fugato subject. lead: the descant of wish3 only. |
| 8 (centre) | padL1-3 | Silent for most of the region (a trio has no strings). The singers' bass (wish2), three string voices (wish3), a dark D7b9 (last two bars). |
| 9 (socket) | padR1-3 | Detuned unison of SID 8 (kit default). |
| 10 (socket) | echo, atmos | Echo of the singers' soprano; wind noise at the window (wish2, outro). |

The trio sections use five SIDs on purpose: the region is the cycle's thin, dry texture between the orchestra of
Region 3 and the bells of Region 5. All ten play in wish3.

## Counterpoint

- **wish2**: my four-part setting of the refrain (`TID_A`, `TID_T`, `TID_B`). Checked by script for parallel fifths
  and octaves between all pairs: none. Bar 6 is the turn: under the repeated F the tenor moves G - G-flat - G
  (E-flat major to E-flat minor and back to C minor 7).
- **w-fugato**: subject = Jolly line 1 in eighths (`SUBJ`); real answer at the fifth (`ANSW`); countersubject
  (`CS_F`, `CS_BB`); third entry in the tenor against the countersubject and a syncopated free soprano; then the
  subject in quarter notes in the bass (the tune's original values) while the soprano restates the subject and
  the alto slips in the opening of line 2 (G G G G F F Bb) in diminution. Checked by script: no parallel fifths
  or octaves. Remaining strong-beat dissonances are chord sevenths over the bass entry (C over D = Dm7,
  B-flat over C = Cm7).
- **jolly2 lines 1-2**: quodlibet of Jolly (piano) and the Jingle Bells chorus (vibraphone, octave above), the
  review's item 5. The harmony was adjusted where the two tunes need it (bar 2 F13sus4 for C against D, bar 6 F9
  then B-flat/D, bar 7 Gm7 then F13sus4).
- **wish3**: melody, descant, tenor counter-line (flugelhorn), reed inner voice and bass. Two parallel fifths
  found by the script (descant against melody, descant against reed) were rewritten; the descant now falls a
  semitone (Eb - D) while the reed rises a semitone (Gb - G) into the final chord.

## Local helpers (toolkit features implemented in the module)

- `comp()`: two-handed rootless comping, see its docstring. Replaces `arp_keys`/`rolled_keys` for this region.
- `walk()`: deterministic walking bass (no use of the shared random generator, so other regions cannot change
  it): chord tone on 1, chord tones inside, an approach note chosen against the chord and the melody.
- `brushes()`: brush swishes on the back beats, optional rim click.
- `place()`: phrases at beat positions.

## Review findings

| Finding | Status |
| --- | --- |
| Character missing: no EP, no walking bass, arps, guitars, bells, music box | Fixed. No `arp_keys`, `arp_pair`, `ostinato`, `sparkle`, no bells or music box anywhere in the region (one far ring bell in the last two bars belongs to Region 5). EP comping, tine melody, walking upright, brushes and rim. |
| Jolly: squarest melody, line 1 heard five times, line 2 doubtful | Fixed. Transcription corrected (see Sources). Statements: phrased ballad (jolly1), fugato subject in diminution and augmentation, quodlibet (jolly2 lines 1-2), solo paraphrase (line 3), traded phrases (line 4), a recollection in the outro. |
| jolly2 tune inside the pads | Fixed: there are no pads under Jolly. |
| wish3 the third plain statement in wish1's harmony | Fixed: new harmony in each of the three statements; wish2 is the refrain, not the verse. |
| Onset peaks of 9-10 per second | See Verification. |
| Jazz voicings drowned by arpeggios | Fixed: the voicings are the only harmonic layer. |
| Weak pivot D9sus4 -> D7sus4 | Fixed: Am7b5 -> D7b9 with F-sharp in the piano and the strings. |
| Fix 5 (solo EP chorus with stride left hand on Bb6 Bdim7 ...) | Partly rejected: Bdim7 under the melody's G and Ebm6 under its A are semitone clashes with the tune. wish1 uses G7/B and F13 instead; the solo chorus is jolly2 line 3. |
| Item 4 (two-part invention, bass and brushes tacet) | Done as a four-voice fugato, because the brief asks for four independent lines in each region; bass and brushes are tacet for the first six bars. |
| Item 5 (quodlibet Jolly / Jingle Bells) | Done, with the instruments swapped (Jolly on the piano, Jingle Bells on the vibraphone): the cycle's leitmotif is a vibraphone answer elsewhere. |
| Kitsch list: shaker carpets, music box, octave doubling of the tune, 6/9 cadence formula | Shaker removed entirely. No music box. One deliberate octave doubling (solo chorus, left and right). Cadences: Ebm6 -> Bb (jolly1), Bb6/9 after F7b9 (wish1), Gbmaj7#11 - Ebm9 - Bb (wish3), plain F -> Bb for the singers. |
| Snow motif at every join | Removed from both ends of this region. Region 5 opens with it. |
| 50 Hz arp burst on R4's last chord (showcase 8) | Rejected here: an arpeggio would break the trio character. It is in Region 5. |

## Decisions

- Up on the Housetop is still not used; Jolly carries the 4/4 half of the region.
- The pickup of We Wish is placed in the last beat of the preceding block each time, so the carol always begins
  on a bar line of its own block.
- The EP melody is on SID 2 (full volume, unfiltered triangle with a pulse tine), the comping on SIDs 1 and 5
  (chip volume 5, low-pass): the kit's levels make the comping sit behind the tune.
- wish3's harmonic opening is not a key change: the melody note stays, only the chords under it change.
- Length stays 332 beats, so `tests/test_score.py` needs no change.

## Verification (2026-11-30)

- Score: 332 beats, 26 clashes reported by `analyze_score.py` (budget 32): walking-bass approach notes, passing
  eighths of the tunes, and the b9 of the two D7b9 chords against the bass.
- Render: all 19 windows traced and verified against the score oracle; 0 note discrepancies; 0 sustain raises.
  The final gate of `render_stream.mjs` still exits 1 with "routing problems" on a region rendered alone: the
  stream starts cold, so the filter routing and volume registers of the filter-owner SIDs differ from the
  configured values until each owner voice has played (first frame 00:00.00). This needs the tool owner's
  decision; the same check on the full cycle starts from the previous region's state.
- Preview (render before the last dynamics change, DC removed): 291.5 s; 8 s RMS -40.4 to -31.8 dB, median -37.2;
  onsets 1.5-2.0 per second in the trio blocks (the review measured 9-10); energy below 80 Hz 10 %, 160-640 Hz
  53 %. After that preview the singers in wish2 were lowered by about 3 levels and the tutti raised; not re-measured.

## Known weaknesses

- Nothing was auditioned: Claude cannot hear. The balance between the tine melody and the comping, and the level
  of the unaccompanied singers, are set from measurements only.
- `walk()` produces correct but plain lines, with some octave leaps where the next root lies far away.
- The fugato subject is a repeated-note subject; its interest depends on the countersubject, and at 68 BPM the
  eighths are moderate, not brisk.
- The preview tool pans SIDs 4 and 8 to the sides, so its stereo figures do not describe the hardware mix.
