# Region 7 "Holy Night" (C, then D-flat)

Module: `music/regions/r07_holynight.py`. Build: `.venv/bin/python music/cycle.py 7`.
Length: 336 beats (about 295 s), all 3/4. Render: exit 0. Preview (8 s windows, normalised): median RMS 0.016, verse 0.013-0.018, climax 0.020-0.023, coda 0.010, peak 0.865. Clashes reported by `tools/analyze_score.py`: 12 pairs,
passing notes and the semitone that is part of 13sus4 / m9 chord colours (as in r01).

## Form

| Block | Bars | Beats | Key / harmony | What happens |
| --- | --- | --- | --- | --- |
| hn-intro | 6 | 18 | Cmaj9, Fmaj7#11/C, Am9, Dm9 | Entry from Region 6's G13sus4. Snow motif in C (C6 G5 A5) on both bells, a hint of "O ho-ly night" on vib. |
| verse | 28 | 84 | C; Cmaj9, Fmaj9, Em7, Dm9, G13sus4 | Verse: voice (lead2) "O holy night ... birth", vib answer in the gap, clarinet "Long lay the world ... worth", voice "A thrill of hope ... morn". Guitars from the second phrase. Thin. |
| refrain | 24 | 72 | C; starts on Fmaj9 (IV) instead of Am | First "Fall on your knees", inward: flugelhorn melody, voice guide-tone counter-melody below, dotted-eighth ostinato (4 against 3). |
| interlude | 12 | 36 | C -> Bbm9 (pivot) -> Gbmaj9 -> Gbmaj9/Ab | Refrain fragments: vib, then clarinet, then the voice already in D-flat. Snow motif in D-flat (Db6 Ab5 Bb5). |
| thrill | 9 | 27 | Db | "A thrill of hope" on the lead; clarinet guide tones, ostinato, sparkle; crescendo. |
| knees | 24 | 72 | Db (refrain progression up a semitone) | The climax of the cycle: flugelhorn melody with the voice an octave below, lead joins for "O night divine", clarinet counter-melody, guitars, sparkle, pads at their highest, soft brushes. Levels peak at 12 (v4 ceiling); the peak comes from density and register. |
| hn-coda | 9 | 27 | Db -> Dbmaj7#11 -> C13sus4 | "O night divine" on vib, echoed low by the voice; snow motif in F (F6 C6 D6) over C13sus4. Last two bars Dbmaj7#11 -> C13sus4 = pivot to F (bVI -> V of F). |

## Transcription

Source: the melody MIDI from flutetunes.com (E-flat, 12/8 notated as 4/4 with one dotted-quarter pulse per beat,
"q e" as 0.75 + 0.25), parsed note by note, checked against hymnary.org's incipit `33355 66461 55321`; the
third note ("O ho-LY") follows the hymnal (degree 3) rather than the MIDI's 6. Transposed to C, in pulses:

    Verse:   r(1.75) E/4 | E(1.75) E/4 G(1.75) G/4 | A(3/4) A/4 F(3/4) A/4 C5(2) | G(3/4) G/4 E(3/4) D/4 C(3/4) C/4 E(3/4) F/4 |
             G(1) F(3/4) D/4 C(2) | rest | E(1) E(3/4) E/4 G(1.75) G/4 | A A F A C5(2) | G G F# E B(1) G A/4 |
             B(1) C5(3/4) B/4 E(2) r G/4 | G A D G G | A G C5 E A G G | G A D G G | A G C5 E G(2)
    Refrain: C5(3) B A/4 | B(3.75) B/4 | D5(2.75) A/4 A A | C5(2) C5(1) r C5/4 | E5(2) D5(1.75) G/4 | C5(3) B A/4 |
             G(3) A G/4 | G(3.75) C5/4 | D5(3.75) G/4 | E5(3) D5 D5/4 | C5(2) B B C5 D5/4 | C5(4)

3/4 conversion (function `to34`): each 12/8 bar becomes two 3/4 bars; the four pulses fall on beats 1 and 3 of
each bar (2 + 1 beats), so the strong pulses land on downbeats. Inside a pulse "q e" becomes a dotted figure
(1.5 + 0.5 in a two-beat pulse, 0.75 + 0.25 in a one-beat pulse). No triplets; every duration is a multiple of
1/4 beat.

## Decisions

- Warmth over grandeur: the refrain starts on Fmaj9 (IV) instead of A minor, "O night divine" sits on Am9/Fmaj9
  instead of dominant pushes, and the climax in D-flat adds density (guitars, sparkle, counter-melody, octave
  doubling) rather than volume.
- Key change C -> D-flat prepared in the interlude through Bbm9 (vi of D-flat) and Gbmaj9/Ab.
- The verse is sung once (in C); in D-flat only "A thrill of hope" and the refrain return, which keeps the region
  at 336 beats and makes the refrain the destination.
- `guide()` wraps `guide_line` and replaces major sevenths by the nearest ninth/sixth (they rubbed against the
  root in the arpeggios and ostinato).

## Known weaknesses

- The 2 + 1 placement of the pulses gives a lilting, slightly uneven waltz; long held notes ("night", "knees")
  are 2.75-5.75 beats, which is right for the carol but makes the voice/brass lines slow.
- Only one carol in this region (as assigned); the Jingle Bells motif is not quoted here.
- Not heard (Claude cannot hear); the balance of brass + voice an octave below at the climax is a guess.
