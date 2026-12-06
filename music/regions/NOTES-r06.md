# Region 6 "Wassail" (C minor / E-flat major)

Module: `music/regions/r06_wassail.py`. Build: `.venv/bin/python music/cycle.py 6`.
Rewritten in the refinement pass (brief `docs/briefs/refine.md`, review `docs/reviews/composition-r06-r10.md`).
Character: comforting, with a very deep bass line. The comfort is darkness resolved: God Rest Ye stays in C
minor until "O tidings of comfort and joy", and the bass (octave 1, sustained triangle) is a melody of its own.

Length: 340 beats (about 298 s). Render and loudness: see "Results".

## Form

| Block | Bars | Beats | Harmony | What happens |
| --- | --- | --- | --- | --- |
| deep6 | 6 x 4/4 | 24 | Eb pedal | Entry from Region 5's Bb13: Eb1 (39 Hz) alone for two bars, wind noise on SID 10, a high shimmer from bar 3, strings from bar 5. No snow motif. |
| rest-ye | 20 x 4/4 | 80 | Cm9, Cm9/Bb, Abmaj9, Gm7; G7b9 -> Abmaj9; Ebmaj9 at the chorus; ends on Abmaj9 | God Rest Ye on the flugelhorn in octave 4. Phrase 1: strings and bass only (lament bass C Bb Ab G). Phrase 2: bass on C1, high shimmer, vibraphone answer. Phrase 3: clarinet descant. Chorus: E-flat major over Eb1, the voice takes the tune, the horn a rising tenor line. |
| ships | 12 x 6/8 | 36 | Eb, plain, with Bb9 | Three Ships, first statement: vibraphone alone over two nylon guitars and the deep bass. No strings, no arpeggios. |
| tidings | 7 x 4/4 | 28 | Eb69 -> Bb/D -> Cm9 -> Abmaj7#11 -> Fm9 -> G7sus4 | The chorus phrase once on the vibraphone while the bass walks Eb1 D1 C1; the clarinet echoes "comfort and joy" twice and stops on the dominant. |
| rest-ye2 | 22 x 4/4 | 88 | C minor / G minor fugato, then E-flat; Bb9 -> Cm9 (deceptive); Abmaj9 -> Abm6 -> Eb69 | Four-voice fugato on the opening line, bed silent: deep bass alone (subject), horn (answer in G minor), clarinet (subject), lead (answer, up to D6). Then "In Bethlehem" and the chorus on the lead over the whole orchestra. |
| ships2 | 10 x 6/8 | 30 | first inversions over the cantus firmus, ends on Cm9 | Three Ships, second statement, on the shawm in 6/8; the flugelhorn plays the God Rest Ye chorus in quarter notes against it; the deep bass holds the same chorus notes as a cantus firmus. |
| home6 | 18 x 6/8 | 54 | Eb69, Abmaj9/Eb, ..., Bb9 -> Abmaj9 -> Abm6 -> Eb69, Abmaj9 -> G13sus4 | Three Ships a third time, as fragments between the two bells. The voice sings the last chorus line slowly; its final C sinks to C-flat and B-flat (minor plagal cadence). Last two bars: the pivot into Region 7. |

## Transcriptions

God Rest Ye Merry, Gentlemen, checked against the LilyPond score on the English Wikipedia page (E minor:
`e | e b b a | g fis e d | e fis g a | b2. | b | c a b c | d e b a | g e fis g a2 | g(a) | b2 c b | b(a) g fis |
e2 g8 fis e4 | a2 g(a) | b(c) d e | b(a) g fis | e2.`), transposed so E minor becomes C aeolian. `GRY` is the
plain tune. `GRY_SHAPED` (first statement, verse phrases only) lengthens the first note of the first two bars
of each phrase (1.5 + 0.5 instead of 1 + 1); pitches and phrase lengths are unchanged.

I Saw Three Ships, checked against the LilyPond score on the English Wikipedia page (6/8 in A-flat:
`es8 | as4 as8 bes4 c8 | es4 c8 bes4 des8 | c4 as8 [as4 c8 | bes4 g8 es4] [as8 bes c | bes4. as4]`), in E-flat.
One 6/8 bar is three beats, quarter = 1, eighth = 0.5 (the previous version used 0.75 + 0.25, a dotted
march). One verse is 8 bars, 24 beats.

## What each SID does

| SID | deep6 / rest-ye | ships / tidings | rest-ye2 | ships2 / home6 |
| --- | --- | --- | --- | --- |
| 1 (L) | high shimmer (`keysL3` in deep6, `keysL1` from phrase 2) | silent | fugato: silent; chorus: halo above the lead, echo of the lead | silent |
| 2 (L) | clarinet descant (phrase 3) | clarinet echo in tidings | clarinet: subject 3, countersubject, then the left inner part | shawm (combined waveform) with Three Ships; left bell |
| 3 (L) | the voice at the chorus | left guitar | silent | left guitar; the voice's last line |
| 4 (C) | deep bass (`r06_deepbass`) | deep bass | bass: subject 1 alone (`r06_bassmel`), countersubject, then octave-1 roots; lead: answer 4 and the tune | cantus firmus in the bass |
| 5 (R) | high shimmer | silent | halo, second echo of the lead | silent |
| 6 (R) | flugelhorn: the tune, then the tenor line | right guitar | horn: answer 2, countersubject, then the right inner part | flugelhorn with the God Rest Ye chorus; right guitar; right bell |
| 7 (R) | vibraphone answer (phrase 2) | vibraphone: Three Ships alone; the chorus phrase | vibraphone echo after the cadence | silent |
| 8 (C) | strings (`pwmpad`) | tidings only | fugato: silent; then sawtooth strings | soft strings |
| 9 (socket) | detuned doubling of SID 8 | same | same | same |
| 10 (socket) | wind noise (`atmos`); echo of the voice | silent | silent | echo of the voice |

Everything essential is on SIDs 1-8.

## Review findings

Region 6 section of the review:

- Problem 1 (quarter-note march): the first statement is shaped (`GRY_SHAPED`) and has no arpeggio grid in
  phrase 1; in the second statement the opening line is a fugue subject, where even quarters are the point.
- Problem 2 (major reharmonisation removes the character): fixed. C minor until "comfort and joy".
- Problems 3 and 4 (Three Ships six times, dotted rhythm): fixed. Three statements in 6/8 proportions, each in
  a different dress (vibraphone solo; shawm against the God Rest Ye chorus and cantus firmus; bell fragments).
  `third_below()` and the shaker are deleted.
- Problem 5 (no deep bass): fixed. `two_feel` and `_ts_bass` are removed; the bass is hand-written between C1
  and C2 on `r06_deepbass`. The guitars play the bass line an octave higher so the line is audible on small
  speakers. Lowest note C1 (33 Hz); the review's Bb0/Ab0 are not used (below 30 Hz).
- Problem 6 (`ships2` buries the tune): fixed. Three lines and two guitars, no arpeggios.
- Problems 7 and 8 (kitsch seams, Jingle Bells tag): no snow motif at either end, no Jingle Bells head.

Top fixes: 3 (deep bass) done. 5: cantus firmus in the bass (`ships2`) and a four-voice fugato (`rest-ye2`);
the form is no longer the A-B-interlude-B-A template. 7: Three Ships three times in 6/8. 8: melody in octave
4 with strings below and shimmer in octaves 5-6, or lead in octave 5 with the halo in octave 6. 9: seams as
above. 10: minor verse, G7b9, a 4-3 suspension over Bb, deceptive and minor plagal cadences.

Section 11: combined-waveform shawm (`r06_shawm`), noise wind (`r06_wind`). Section 12: the bed rests in
`ships` (36 beats) and in the fugato (32 beats).

Rejected or changed:

- Strict fourfold augmentation of the cantus firmus does not fit the Three Ships harmony (D against the final
  E-flat). The cantus keeps the pitch order G Ab G G F Eb D C with durations fitted to the tune.
- The review's fugato answer "with A-natural" is used as written (real answer in G minor).
- The interlude canon was not written; `tidings` is a short two-voice dialogue over the walking bass.

## Local toolkit

- `rolling()`: 6/8 broken chords for two guitars with the bass note on the pulse.
- `inst_line()` and `reinst()`: instrument changes inside a line and on generated pad lines.
- Instruments: `r06_deepbass`, `r06_bassmel`, `r06_shawm`, `r06_wind`.

## Known weaknesses

- Not heard (Claude cannot hear). The fugato was checked interval by interval on paper and with
  `tools/analyze_score.py`, not by ear.
- The region is more minor than before; the major passages are the chorus (twice), `ships` and `home6`.
- Fundamentals at 33-60 Hz are inaudible on small speakers; there the bass is carried by the guitars' octave
  and the triangle's third harmonic.
