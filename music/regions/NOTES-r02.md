# Region 2 "Hearth" (A-flat major)

Module: `music/regions/r02_hearth.py`. Build: `.venv/bin/python music/cycle.py 2`.
Length: 342 beats (about 300 s). Clashes reported by `tools/analyze_score.py`: 0.

## Form

| Block | Bars | Beats | Key / harmony | What happens |
| --- | --- | --- | --- | --- |
| r02-intro | 4 (4/4) | 16 | Dbmaj7#11 -> Eb13sus4 | Entry from Region 1's D-flat (IV of A-flat). Snow motif in A-flat (Bb5 F5 G5) on bells, arpeggios, bass walking Db-Bb-F-Eb. |
| wenceslas | 18 (4/4) | 72 | Ab, diatonic jazz voicings (Ab6/9, Fm9, Eb13sus4, Db6/9) | Good King Wenceslas on the clarinet (wind). Interlocking guitars (arp_pair), arpeggios, pads, guide-tone counter-melody on vibraphone in the second half, Jingle Bells head answer on bells in the last two bars. |
| tannenbaum | 17 (3/4) | 51 | Ab | O Tannenbaum (A A B A) on the voice (lead2), lead-in bar with pickup. Slow 3-voice arpeggio, high sparkle, vibraphone echoes at phrase ends, soft shaker. |
| hearth-interlude | 8 (4/4) | 32 | Db Lydian colour -> Eb13sus4 | Thin texture: Wenceslas fragments (vibraphone) in dialogue with Tannenbaum fragments (clarinet), bass on long notes, pads only from bar 5. |
| wenceslas2 | 18 (4/4) | 72 | Ab, reharmonised (Gbmaj9, Ab13 -> Db, Bbm7) | Melody passed lead -> brass -> bells+vibraphone (music box, line 3) -> lead. Guide-tone counter-melody on the voice, 3-against-4 guitar ostinato, sparkle, soft brushes. |
| tannenbaum2 | 17 (3/4) | 51 | Ab, reharmonised | A on bells (an octave up, thin), A on clarinet, B on the voice with a sustained vibraphone line below, last A on the lead with full texture. |
| hearth-coda | 12 (4/4) | 48 | Ab -> Dbmaj7#11 -> C9 | Last Wenceslas line on the voice, "wie treu sind deine Blaetter" on vibraphone then clarinet, snow motif in A-flat then in F. Last two bars Dbmaj7#11 -> C9 = pivot to F (Db = IV of Ab / bVI of F, C9 = V of F). |

## Transcriptions (A-flat, quarter = 1 beat)

Good King Wenceslas (Piae Cantiones, standard hymn version, checked against the Wikipedia description of the
17-bar form with "fu-" on two halves and "-el" on a whole note):

    L1/L2: Ab Ab Ab Bb | Ab Ab Eb(2) | F Eb F G | Ab(2) Ab(2)
    L3:    Eb5 Db5 C5 Bb | C5 Bb Ab(2) | F Eb F G | Ab(2) Ab(2)
    L4:    Eb Eb F G | Ab Ab Bb(2) | Eb5 Db5 C5 Bb | Ab(2) Db5(2) | Ab(4)

O Tannenbaum (checked against the LilyPond score on the English Wikipedia page, transposed G -> Ab):

    pickup Eb4(1/2) | Ab(3/4) Ab(1/4) Ab Bb | C5(3/4) C5(1/4) C5(3/2) C5(1/2) | Bb(1/2) C5(1/2) Db5 G | Bb Ab (r 1/2)
    B: pickup Eb5(1/2) | Eb5(1/2) C5(1/2) F5(3/2) Eb5(1/2) | Eb5 Db5 Db5(3/2) Db5(1/2) | Db5 Bb Eb5(3/2) Db5(1/2) | Db5 C5 C5(1)
    Form A A B A.

## Decisions

- Ab6/9 and Db6/9 instead of maj9 wherever the melody sits on the root: the guitars (arp_pair) and ostinato
  have no `against=` and otherwise played the major seventh a minor ninth under the melody.
- Bbm7 instead of Bbm9 in the second Wenceslas: the 9th (C) against the 3rd (Db) in the ostinato register clashed
  with the counter-melody.
- Local helper `arp_pair_at` adds rests around `arp_pair` (kit's arp_pair cannot voice rests). A kit change that
  lets arp_pair skip "r" chords would remove the helper.

## Known weaknesses

- Render: exit 0 (one window needed the renderer's automatic player-fault avoidance). Preview: 300 s, peak 0.87
  after the preview's normalisation, -34 dB overall (v4 reference -35 dB), 8 s windows between -33 and -39 dB.
- Wenceslas is in plain quarter notes at 68 BPM and can feel stately; the clarinet statement relies on the
  accompaniment for motion.
- Not heard by a human yet: the balance of the bells against the lead in wenceslas2 and tannenbaum2 is a guess.
