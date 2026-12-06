# Region 3 "Noel" (F major)

> Status 2026-12-06: this file describes an earlier orchestral version of the region. The current region (the
> Renaissance canon consort, unchanged by revision 5) is described by the docstring of `r03_noel.py`. Current form:
> 390 beats, 311.2 s (5:11), 75 BPM (40 frames per beat), blocks `n-solo` (9 bars of 3/4), `n-canon1` (27),
> `n-canon2` (29), `n-dorian` (29), `n-stretto` (24 bars) and `n-hark` (9 bars of 4/4). The rest of this file is
> not current.

Module: `music/regions/r03_noel.py`. Build: `.venv/bin/python music/cycle.py 3`.
Character (ROADMAP): orchestral, with string, brass and woodwind choirs, antiphonal left and right. Rewritten for
the refinement pass (docs/briefs/refine.md). Length: 334 beats (293 s). Render and measurements: see "Result".

## Idea

Region 2 lives at the bottom of the range; Region 3 opens at the top. The orchestra is laid out across the SIDs
like a stage: woodwinds on the left, brass on the right, strings, contrabass and solo violin in the centre, a
harp on each side. There is no keyboard arpeggio bed, no guitar and no percussion.

"Hark! the herald angels sing" is first heard as a fugue subject (Mendelssohn wrote the tune). The opening eight
bars are heard as a plain hymn only near the end, quietly, passed from the left choir to the right. The First
Noel's refrain is a canon with itself at the octave, two bars apart; that canon over a bass descending an octave
by step is the climax of the region.

## Form

| Block | Bars | Beats | What happens |
| --- | --- | --- | --- |
| r03-dawn | 8 (3/4) | 24 | High divisi strings (A4 to G6) and the right harp alone for two bars; bass and left harp from bar 3. A solo violin plays the Noel incipit A G F in long notes. |
| noel | 25 (3/4) | 75 | Verse phrase 1: solo flute over quiet strings (bass from bar 5). Phrase 2: flugelhorn (right) with a written clarinet counter-line (left) that starts above the tune and crosses it. Refrain: solo violin (centre, echoes on SIDs 1 and 5), clarinet inner line, strings, both harps. |
| hark | 20 (4/4) | 80 | Bars 1-8: four-part fugal exposition on bars 1-2 of the tune: subject in the string basses, answer on the clarinet, subject on the flugelhorn, answer on the voice; countersubject in eighths. Bars 9-12 and 13-16: woodwind choir (left) answered by brass choir (right), three real parts each. Bars 17-20: tutti (see below). |
| noel2 | 21 (3/4) | 63 | Verse in D-flat major (a major third down; F is the common tone): flute high over divisi strings, nothing else until the harps enter very softly in the last bar. The last F is held while the harmony turns to C9sus4. Refrain: canon at the octave two bars apart (solo violin above; flugelhorn and cello below) over a bass descending F E D D B-flat A G; the harps grow, full strings and a pedal C on SID 10 join. The violin adds four free notes over the follower's last phrase. Two-bar plagal close, the incipit on flute then vibraphone. |
| hark2 | 12 (4/4) | 48 | Bars 1-4 of Hark from the woodwind choir, bars 5-8 from the brass choir, quiet, over a contrabass. Bars 9-12 ("Hark! the herald angels sing, glory to the new-born King"): the tune in the strings, with E-flat maj7 under "sing"; a two-note sigh from the clarinet and from the horn. |
| noel-coda | 11 (4/4) | 44 | Two ring-modulated bells toll F (left) and C (right). Noel incipit on flute, then vibraphone; Hark's rising fourth on the horn; "the King of Israel" on the clarinet. Strings alone on E-flat maj9/F, F13sus4, F13; a solo flute plays the snow motif in B-flat. |

## What each SID does

| SID | Voices | Job |
| --- | --- | --- |
| 1 (left) | keysL1, keysL3 (keysL2: kit echo of the lead) | Left harp: slow arpeggio, octaves 4-6. Carries the left echo of the solo violin. |
| 5 (right) | keysR1, keysR3 (keysR2: echo) | Right harp: faster arpeggio an octave higher (never the left harp's voicing). Right echo of the violin. |
| 2 (left) | wind, bellL, pluckL1 (silent ring source of the bell) | Leader of the woodwind choir: flute (`r03_flute`) or clarinet. Ring-modulated bell in the coda. |
| 3 (left) | lead2, pluckL2 | Second and third woodwind parts (`r03_wood`); fourth fugue voice; cello doubling the canon follower. |
| 6 (right) | brass, bellR, pluckR1 (silent ring source) | Leader of the brass choir: flugelhorn. Second bell in the coda. |
| 7 (right) | vib, pluckR2 | Second and third horn parts (`r03_horn`); vibraphone only for the two incipit echoes. |
| 4 (centre) | bass, lead | Contrabass (`r03_bass`, octave 2). Solo violin (`r03_violin`). |
| 8 (centre) | padL1-3 | Strings (`r03_strings`): high divisi, sustained beds; string basses with the fugue subject and the hymn tune (`r03_section`). |
| 9 (socket) | padR1-3 | Detuned second desk (kit unison). Optional. |
| 10 (socket) | echo, atmos | Echo of the voice (kit); dominant pedal C5 in the canon. Optional. |

Tutti passages on all ten SIDs: hark bars 17-20 (tune on the violin an octave up and in the woodwind choir, a
rising counter-melody harmonised in the brass choir, strings, two harps, bass) and the second half of the canon in
noel2.

Counterpoint with four independent lines: the fugato (hark bars 5-8). The canon is two real parts plus bass.

## Transcriptions (F, quarter = 1 beat)

The First Noel (`NOEL`, unchanged, protected by the golden test in `tests/test_carols.py`):

    pickup A G | F(1.5) G(.5) A(.5) Bb(.5) | C5(2) D5(.5) E5(.5) | F5 E5 D5 | C5(2) D5(.5) E5(.5) | F5 E5 D5 | C5 D5 E5 | F5 C5 Bb | A(2)
    refrain bar 2-3: C5(2) F5(.5) E5(.5) | D5(2) D5(1)

Hark! The Herald Angels Sing (`HARK_1` to `HARK_5`, unchanged from the first version, 20 bars of 4/4).

## Review findings (docs/reviews/composition-r01-r05.md)

| Finding | Status |
| --- | --- |
| Character missing: lounge arpeggio texture, `pwmpad`, no choirs | Fixed. `arp_pair`, `ostinato`, mirrored `arp_keys` and `two_feel` are gone. Strings are sawtooth (`r03_strings`); the choirs are three real parts each. |
| Verse phrase stated plainly four times, refrain twice, same octave and rhythm | Fixed. Five statements, five settings: flute solo; horn with counter-line; violin refrain; flute in D-flat an octave higher; canon. |
| noel2 music box | Fixed (fix 5): solo flute over divisi strings. No bells or vibraphone carry a tune anywhere in the region. |
| hark bars 1-8, solo flugelhorn fanfare | Fixed with the coordinator's fugato. |
| hark2 bars 5-12, lead and brass in octaves with brushes | Fixed. hark2 is now the quiet hymn; the tutti (hark bars 17-20) rises by register and by opening the string and harp filters, with a counter-melody in the brass. The violin and the woodwinds do play the tune in octaves there; that doubling is the orchestral weight of the passage. |
| Hark in square quarters, `guide_line` counter-lines | Partly fixed. No `guide_line`. The tune's rhythm is unchanged; it is now set as a fugue subject, in antiphony and as a string hymn. |
| Fix 1: hand-written string inner voice in the refrain | Done as a clarinet line (C5 F4 B-flat 4 A4, then rising against the falling tune). The string bed itself is still voiced by the kit. |
| Fix 2: antiphonal choirs in three-part harmony | Done (`choir()` derives the two lower parts from the chord under each melody note). |
| Fix 4: descending chromatic bass with B-flat minor 6 | Changed. The canon fixes the harmony of each bar (leader's bar k against follower's bar k-2), and B-flat minor does not fit bar 6. The bass descends diatonically F E D D B-flat A G instead. |
| Coordinator item 8: cantus firmus refrain with flute and vibraphone imitation | Replaced by the canon; the flute and vibraphone imitation on the incipit closes noel2 and opens the coda. |
| Ring-modulated bells in the coda (SID showcase) | Done: `r03_bell` on both sides. |
| Hard-sync lead spotlight (SID showcase) | Rejected after a render. The hidden `source_note` on the kick voice and the kit's two echo voices of the lead (which cannot follow a sync instrument) fail the renderer's score check (`stuck-on` on voice 11, dropouts on voice 2). The four notes stay on the violin. |
| Transition out: vary the mechanism | Done. No bells on the snow motif: the strings thin out and a solo flute plays it over F13. |

## Decisions

- Written lines were checked with a script for parallel fifths and octaves and minor seconds between written
  voices. Fixes from it: several chords under the Noel verse (C/E for A minor 7, F/C for A minor 7, B-flat maj7
  for D minor 7) where the bass ran in fifths or octaves with the tune; three notes of the fugato's free parts;
  the end of the brass counter-melody; "G minor, D minor, G minor" under "Bethlehem".
- `choir()` writes close-position block harmony. The lower parts often double the contrabass at the octave and a
  few parallel fifths between the top and third part remain (hark2 bars 3 and 4). I accepted this for the
  hymn-style passages; the fugato and the canon are written by hand.
- The fugue answer is real (G C C B C E E D). The cadence note of the first countersubject is B-flat, which turns
  the harmony back to F for the third entry.
- Verse 2 of noel2 is in D-flat: the previous block ends on F, which becomes the third of D-flat; the last note
  of the transposed tune is F again and is held over C9sus4 as its fourth. No "lift": the key goes down and back.
- `r03_bell` is ring-modulated by the preceding voice of its SID. pluckL1 and pluckR1 play that source as
  ordinary notes a major tenth above the bell (A5 for the F4 bell, E6 for the C5 bell) with `r03_mute`, an
  instrument whose envelope is all zero: the oscillator runs, nothing sounds. `tools/analyze_score.py` counts
  these silent notes like any other, so one of the reported clashes (pluckL1 A5 against the flute's B-flat 5) is
  not audible. A hidden `source_note` would have failed the renderer's score check.
- Regions 2 and 3 share `place`, `strings` and `harp` from `r02_hearth.py`.
- Strings are not legato (a legato voice goes silent when its level rises while the gate is held).
- Renderer constraints (see NOTES-r02.md): the filter-owner voice of a SID sounds wherever that SID sounds. So
  both harps start with the canon, the right harp starts one bar before the violin in the first refrain, and
  padL1 carries the lowest string part in the tutti after its fugue subject. `atmos` uses `r03_air` (no filter
  table). The last flute and string notes end a quarter beat before the region's end.

## Known weaknesses

- I cannot hear. The timbres of the unfiltered choir voices (`r03_wood`, `r03_horn`), the ring bell's interval
  were chosen from the instrument definitions and need a listening check.
- Hark keeps its plain rhythm in every setting.
- The string beds are block chords from the kit's voicing search.
