# Region 2 "Hearth" (A-flat major)

Module: `music/regions/r02_hearth.py`. Build: `.venv/bin/python music/cycle.py 2`.
Character (ROADMAP): comforting, very deep bass line. Rewritten for the refinement pass (docs/briefs/refine.md).
Length: 334 beats (293 s). Render and measurements: see "Result" at the end.

## Idea

Good King Wenceslas and O Tannenbaum begin with the same four notes: the tonic three times, then a step up
(A-flat A-flat A-flat B-flat). Wenceslas then falls to E-flat, Tannenbaum rises to C. The region is built on that
shared head. The ground block states the head once with each continuation, the fugato treats it as a subject, and
the quodlibet starts both carols in octaves and lets them part in contrary motion.

The floor of the region is a sustained sub bass in octave 1 (D-flat 1 to C2, 35-65 Hz) on SID 4. The middle
register is kept free of arpeggios and guitars, so the written lines can be heard.

## Form

| Block | Bars | Beats | What happens |
| --- | --- | --- | --- |
| r02-ground | 4 (4/4) | 16 | Sub bass alone on D-flat 1 (Region 1's last bass note), then low strings. The voice plays the shared head and rises to C (Tannenbaum); a low cello answers with the head and falls to E-flat (Wenceslas). No arpeggio. |
| wenceslas | 17 (4/4) | 68 | Line 1: clarinet alone over sub bass and low strings. Line 2: canon at the octave one bar apart (clarinet left, vibraphone right). Lines 3-4: flugelhorn takes the tune (right), clarinet plays a written counter-line (eighths where the tune holds), one slow harp on the left. Cadence: B-flat minor 7, D-flat minor 6, A-flat (plagal, minor subdominant; the clarinet's F-flat falls to E-flat). |
| tannenbaum | 17 (3/4) | 51 | A1: voice and sub bass only, two parts (the intimate moment; the bass is silent under the pickup). A2: cello counter-line and one harp voice. B: low strings and a slow flugelhorn tenor enter, G-flat 6/9 under "wie treu". A3: reharmonised over a descending bass F, E-flat, D-flat. |
| hearth-fugato | 16 (4/4) | 64 | Fugato on Wenceslas line 1. Bars 1-4 subject on a solo cello, unaccompanied. Bars 5-8 real answer in E-flat on the clarinet, countersubject in eighths on the cello. Bars 9-12 subject on the flugelhorn over a tonic pedal, countersubject on the clarinet, free cello bass. Bars 13-16 the sub bass plays the head in augmentation (half notes) under a stretto: voice (octave 5), clarinet (tonal answer two beats later), flugelhorn (bar 15). The bass filter opens. Ends on E-flat 7. |
| hearth-prelude | 10 (3/4) | 30 | Chorale prelude. One bar of sub bass alone. Then Tannenbaum's A phrase in augmentation as cantus firmus on the strings; two obbligato lines in eighths from the pickup figure (rising fourth, repeated note, step), vibraphone above (right) and voice below (left), in imitation. |
| quodlibet | 17 (3/4) | 51 | Both carols at once. a: Tannenbaum on the flute (octave 5), Wenceslas line 1 as a waltz on the flugelhorn an octave below: they start in octaves and part. a': inverted (Wenceslas above on the flute, Tannenbaum below on the voice) with a cello in eighths and low strings. B: the sub bass sings Tannenbaum's B phrase in octave 2 and Wenceslas line 3 fits above it on the flugelhorn. a'': tutti on all ten SIDs (see below). |
| hearth-coda | 18 (3/4) | 54 | Wenceslas lines 3 and 4 as a waltz, reharmonised: line 3 clarinet, line 4 voice (G-flat maj9 under the long B-flat, D-flat minor 6 under "fu-"). Pivot: F minor 9, D-flat maj7#11, C9sus4, C9. The vibraphone plays Jingle Bells' head (three Cs) on each chord: C is the common tone. The sub bass sinks F1, D-flat 1, C1. |

## What each SID does

| SID | Voices | Job |
| --- | --- | --- |
| 1 (left) | keysL1, keysL3 (keysL2 is the kit's echo of the lead) | Left harp: slow chord arpeggio, octaves 4-6 (wenceslas lines 3-4 on both voices; quodlibet a' to a'' on keysL3 with a soft inner pedal A-flat 4 / B-flat 4 on keysL1). Silent in ground, fugato, prelude, coda. |
| 5 (right) | keysR1, keysR3 (keysR2 echo) | Right harp, a different voicing, register and speed from SID 1: one voice in tannenbaum A2-B, fast high arpeggio in the tutti only. |
| 2 (left) | wind | Clarinet: Wenceslas tune, canon leader, counter-lines, fugue answer and countersubject, stretto entry; flute (`r02_flute`) in the quodlibet (Tannenbaum, Wenceslas inverted, descant). |
| 6 (right) | brass | Flugelhorn: Wenceslas lines 3-4, tenor line in Tannenbaum B, third fugue entry, Wenceslas waltz in the quodlibet. |
| 3 (left) | lead2, pluckL2 | Voice: the question in the ground, Tannenbaum, stretto head, lower obbligato of the prelude, Tannenbaum inverted, coda. Cello (`r02_cello`): counter-line in tannenbaum. |
| 7 (right) | vib, pluckR2 | Vibraphone: canon follower, upper obbligato of the prelude, Jingle Bells head in the pivot. Cello: answer in the ground, fugue subject, countersubject and free bass, figuration in the quodlibet. |
| 4 (centre) | bass, lead | Sub bass (`r02_sub`, filtered square). Lead: Tannenbaum in the tutti only, so its entry (with the echoes on SIDs 1 and 5) is an event. |
| 8 (centre) | padL1-3 | Low strings (`r02_warm`), A-flat 2 to C4; the cantus firmus of the prelude (`r02_viola`). |
| 9 (socket) | padR1-3 | Detuned second desk of SID 8 (kit unison). Optional. |
| 10 (socket) | echo, atmos | Echo of the voice (kit); a high drone (A-flat 5, B-flat 5) in the tutti. Optional. |

Tutti (quodlibet bars 14-17): Tannenbaum on the lead in octave 5 (echoes on SIDs 1 and 5), Wenceslas on
flugelhorn (right) and voice (left) in octaves, a flute descant up to A-flat 6, cello figuration, strings with the
second desk, two different harps, the drone, the sub bass with its filter open. Harmony: D-flat maj7, A-flat/C,
G-flat 6/9, E-flat 9, A-flat.

Counterpoint passages with four or more independent lines: fugato bars 9-16 (four, then five parts), prelude
(cantus firmus, two obbligati, bass), quodlibet a' and a''.

## Transcriptions (A-flat, quarter = 1 beat)

Good King Wenceslas (Piae Cantiones 1582, standard hymn version, 17 bars; "fu-" two halves, "-el" a whole note):

    L1/L2: Ab Ab Ab Bb | Ab Ab Eb(2) | F Eb F G | Ab(2) Ab(2)
    L3:    Eb5 Db5 C5 Bb | C5 Bb Ab(2) | F Eb F G | Ab(2) Ab(2)
    L4:    Eb Eb F G | Ab Ab Bb(2) | Eb5 Db5 C5 Bb | Ab(2) Db5(2) | Ab(4)

`GKW_W1`, `GKW_W3`, `GKW_W4` are the same pitches as a 3/4 lilt, four bars per line (the second dress).

O Tannenbaum (German folk tune), form A A B A:

    pickup Eb(1/2) | Ab(3/4) Ab(1/4) Ab(3/2) Bb(1/2) | C5(3/4) C5(1/4) C5(3/2) C5(1/2) | Bb(1/2) C5(1/2) Db5 G | Bb Ab
    B: pickup Eb5(1/2) | Eb5(1/2) C5(1/2) F5(3/2) Eb5(1/2) | Eb5 Db5 Db5(3/2) Db5(1/2) | Db5 Bb Eb5(3/2) Db5(1/2) | Db5 C5 C5

Correction in this pass: bar 1 was "Ab(3/4) Ab(1/4) Ab(1) Bb(1)". The second "O" is a pickup eighth, as in bar 2
("wie"), so the bar is now dotted eighth, sixteenth, dotted quarter, eighth. There is no golden test for this tune.

## Review findings (docs/reviews/composition-r01-r05.md)

| Finding | Status |
| --- | --- |
| Character missing: no deep bass, pads in the middle | Fixed. `r02_sub` in octave 1 with hand-written whole and half notes; strings A-flat 2 to C4 (`r02_warm`, 900 Hz). `two_feel` is not used anywhere. |
| wenceslas: square clarinet for 17 bars, crowded 160-640 Hz | Fixed. `arp_pair` and the mirrored `arp_keys` are gone; the tune changes hands at line 3, and lines 2-4 have written counterpoint. |
| wenceslas2: same tune, key, octave and rhythm; same cadence harmony | Fixed. The second dress is the 3/4 lilt (quodlibet, coda) with a different cadence (G-flat maj9, D-flat minor 6); the block wenceslas2 no longer exists. |
| Tannenbaum A five times, two acoustically identical | Partly fixed. A is heard as: voice and bass alone, with cello, reharmonised (first statement); augmented cantus firmus; quodlibet in three dresses. Seven appearances, no two in the same setting. I kept the full A A B A once because it is the tune's form. |
| Counterpoint: `guide_line` only; carols alternate, never combine | Fixed. No `guide_line`. Canon, fugato with augmentation and stretto, chorale prelude, quodlibet. |
| Narrow dynamics, no quiet section | Fixed in the score: unaccompanied cello (fugato bars 1-4), voice and bass alone (tannenbaum A1), sub bass alone (prelude bar 1). See measurements. |
| Transition out is the formula (snow motif, two-bar pivot) | Fixed. Eight-bar pivot on the common tone C, no snow motif. |
| Fix 3: Wenceslas waltz on the voice with portamento | Done (coda line 4, quodlibet). Line 3 goes to the clarinet instead, so the two lines answer each other. |
| Fix 6: no bells doubling | Done. There are no bells in the region. |
| Coordinator's addition: canon at the octave, one bar | Done in wenceslas line 2. The leader's last A-flat is shortened by a beat so the follower's leading tone G does not sound against it. |
| Coordinator's addition: chorale prelude on Tannenbaum | Done (hearth-prelude). The lower obbligato is the voice and the upper the vibraphone, as proposed. |
| SID showcase items for Region 2 (wavetable articulation on the voice) | Rejected. The voice keeps the kit instrument; the region's SID showcase is the filtered sub bass whose filter opens under the augmentation and in the tutti. |
| Use the kick voice as a sub pedal under a walking bass | Rejected. The kick voice is a `role: drums` voice in the kit and the bass here is itself the sustained line. |

## Decisions

- Voice leading of the written lines was checked with a script that prints the vertical intervals per half
  beat and flags parallel fifths and octaves and minor seconds between written voices. Fixes made from it: bass
  under the canon's last bar (C1 instead of F1), bass under line 3 (F1 and C2 instead of C1 and F1), several
  cello notes in the fugato, the descant in the tutti (A-flat 6 instead of a parallel step), `GKW_W3` bar 1
  (dotted so it does not run in fifths with the bass tune). The string pads are still voiced by the kit's
  nearest-voicing search and are not checked for parallels.
- Parallel octaves that remain are intended: the two carols start in octaves in the quodlibet, and Wenceslas is
  doubled at the octave (flugelhorn right, voice left) in the tutti.
- Local helpers: `strings()` (kit `pads` with an instrument, a range and a role list) and `harp()` (kit
  `arp_keys` on one side only, so SIDs 1 and 5 never mirror). Region 3 imports `place`, `strings` and `harp`.
- `r02_flute`: kit's `flute` has a noise chiff two octaves above the note, which leaves the SID frequency range
  above B5 and makes the SIDWave compiler fail. The local flute uses a fixed chiff pitch.
- Bass level: the first render had 61 % of its energy below 80 Hz and the preview normalised everything else
  down. The bass levels were reduced by a third (dyn 7-10).
- Strings are not legato. A legato voice whose level rises while its gate is held goes silent (coordinator's
  finding; the first renders had the strings dead for more than half of their notes). `r02_warm` now re-attacks
  on every chord with its slow attack.
- Renderer constraints found in this pass:
  - A SID's filter-owner voice (keysL1, keysR1, padL1) has to sound in every render window in which other voices
    of that SID sound; otherwise the player never routes them through the filter and the fidelity gate counts
    routing errors. In the quodlibet keysL1 therefore holds a soft pedal.
  - The left harp on keysL1 came out with wrong pitches in the tutti's window in every context the renderer
    tried (three variants tested in isolation: two voices, one voice, unmerged chords). On keysL3 it verifies.
    I did not find the cause in the player.
  - Socket SID 10 has no filter owner, so `atmos` uses `r02_air` (kit's `pwmpad` without its filter table).
  - Notes held to the last frame of the region wrap into frame 0 of a standalone render and fail the gate, so
    the last bass, string and vibraphone notes end a quarter beat early.

## Known weaknesses

- I cannot hear. The balance between the sub bass and the rest, and the tone of `r02_cello` (a triangle) against
  the clarinet in the fugato, need a listening check.
- The fugato is short of a real development: exposition, pedal entry and stretto, no episode.
- In the quodlibet's B phrase the bass tune is in octave 2, above the region's usual floor, and there is no
  sub-octave under it.
