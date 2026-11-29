# Region 5 "Bells" (G minor to B-flat major): notes

Module: `music/regions/r05_bells.py`. Build: `.venv/bin/python music/cycle.py 5` (332 beats, about 291 s).

## Form

| Block | Bars | Beats | Key / harmony | What happens |
| --- | --- | --- | --- | --- |
| b-intro | 8 x 3/4 | 24 | Gm7, Gm7/F, Ebmaj9, Gm7/D | Follows Region 4's D7sus4. Snow motif, then the Shchedryk ostinato alone on the bells; strings, arpeggio and the descending bass enter. |
| bells1 | 16 x 3/4 | 48 | G minor, bass G F Eb D | Carol of the Bells: ostinato on the nylon guitar, bells echo it an octave up, upper voice "D C D Bb" on the vib from bar 9, voice line. |
| bells2 | 16 x 3/4 | 48 | Ebmaj9, Bb69/D, Cm9, F13sus4 | The opening into major: the same four notes heard as Lydian/6-9/Dorian colours. Fast two-speed arpeggios, sparkle, bells doubling, upper voice on the vib, then the lead sings it augmented and rising; voice counter-melody; shaker. |
| b-interlude | 8 x 4/4 | 32 | Bb69, Gm7, Ebmaj9, F13sus4 | The 3-beat ostinato keeps running over 4/4 bars (3 against 4) on the vib; guitars; "Ding dong, merrily" announced on the bells. |
| dingdong1 | 16 x 4/4 | 64 | Bb69, Ebmaj9, F13sus4, Dm7 | Ding Dong Merrily on High: verse on the voice, its repeat on the vib, the Gloria melisma on the lead (with its ping-pong echoes), cross-rhythm guitars, brushes. |
| dingdong2 | 16 x 4/4 | 64 | Gm7, Cm7, Bb69/F, Ebmaj9/F | Reharmonised, combined with the Carol of the Bells ostinato on the bells (3 against 4) during the verses; verse on brass then reed; Gloria on lead + voice in octaves; brushes and shaker. |
| bells3 | 12 x 3/4 | 36 | Bb69, Ebmaj9, Cm9, F13sus4 | The ostinato in B-flat major as a music box, "Ding dong, merrily" answering on the vib and the voice; thins to the bells. |
| b-outro | 4 x 4/4 | 16 | Fm9 -> Bb13sus4 -> Bb13 | Last ostinato statements, snow motif in E-flat (F6 C6 D6); dominant of E-flat for Region 6. |

## Transcriptions (quarter = 1 beat)

- Shchedryk / Carol of the Bells ostinato (G minor, 3/4): `Bb4 A4/8 Bb4/8 G4`, upper voice `D5 C5/8 D5/8 Bb4`,
  bass descending `G F Eb D` over four statements.
- Ding Dong Merrily on High (B-flat, 4/4), verse line (sung twice):
  `Bb4 Bb4 C5/8 Bb4/8 A4/8 G4/8 | F4/2 F4 G4 | Bb4 Bb4 A4 Bb4 | Bb4/2 r/2`
- Gloria refrain: `F5. Eb5/8 D5/8 Eb5/8 F5/8 D5/8 | Eb5. D5/8 C5/8 D5/8 Eb5/8 C5/8 | D5. C5/8 Bb4/8 C5/8 D5/8 Bb4/8 |
  C5. Bb4/8 A4/8 Bb4/8 C5/8 A4/8 | Bb4 G4 F4 Bb4 | C5 A4 Bb4/2`

## Decisions

- Only the ostinato, its upper voice and the descending bass of Shchedryk are quoted. These are the recognisable
  layers. I was not certain of the later "merry Christmas" descending lines note by note, so they are left out.
- The minor colour lasts the intro and bells1 (about 72 beats). bells2 onwards is B-flat major.
- No chord holds an A while the ostinato plays (A against its B-flat would be a sustained minor second). So the
  ostinato sections use Gm7 (not Gm9), Ebmaj9 (not maj7#11, the A comes from the ostinato itself), Bb69 (not
  Bbmaj9), and the bass plays chord roots only (`roots()`), because the fifth of Bb69/D is A.
- The D bar of the original harmony is set as Gm7/D (bass D), because a D major chord puts F# against the
  ostinato's G.

## Verification

- Clashes (analyze_score): 30, almost all the ostinato's passing A (eighth note) or a melody's passing A against the
  ostinato's B-flat, plus passing eighths in the Gloria melisma. None are sustained chord-against-chord clashes.
- Render: exit 0 (`build/region-05.reu`). Preview: 291.5 s, peak 0.89, RMS per 8 s window -33 to -40 dB (v4: -33 to -46), no silent stretch.

## Known weaknesses

- The Gloria melisma is written from memory as a descending sequence that starts on the fifth (F5 in B-flat). The
  last two bars ("Hosanna in excelsis") are my closest recollection, not a checked transcription.
- The verse's fourth bar is set as a half note and a half rest; some editions repeat the B-flat.
- Ding Dong is usually brisk; at the fixed 68 BPM it sounds stately.
