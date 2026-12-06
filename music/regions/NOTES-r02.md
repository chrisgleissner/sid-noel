# Region 2 "Hearth" (A-flat major)

Module: `music/regions/r02_hearth.py`. Build: `.venv/bin/python music/cycle.py 2`. 399 beats, 284.5 s (4:44).
Recomposed in revision 5 (brief `docs/briefs/recompose-traditional.md`).

## Material

- Good King Wenceslas (Piae Cantiones 1582), 17 bars, 4/4.
- O Tannenbaum (German traditional), 3/4: a lead-in bar, then A A B A, 17 bars.

## Form

| Block | Bars | Tempo | What happens |
| --- | --- | --- | --- |
| h-intro | 2 (4/4) | 75 BPM (40 frames per beat) | Organ chord and pedal. |
| h-gkw1 | 17 | 75 BPM, ritardando in the last bar | Verse 1: the chorale alone. Four-part harmony on a reed organ over a pedal bass. |
| h-gkw2 | 17 | 75 BPM | Verse 2: a clarinet sings the tune, a flute plays a slow descant, the bass walks (pizzicato roots and fifths), the organ is softer. |
| h-gkw3 | 17 | 75 BPM, slows at the end | Verse 3: the full chorale again with the flute descant and the pedal. |
| h-link | 4 | 75 BPM, slows | The organ alone, moving to E-flat 7. |
| h-tb1 | 17 (3/4) | 107 BPM (28 frames per beat) | O Tannenbaum as a Ländler. The tune on an accordion-like reed, a deep bass on the downbeat, soft strummed chords on beats 2 and 3 (left and right SIDs, different speeds). |
| h-tb2 | 17 (3/4) | 107 BPM | The horn has the tune. The flute plays a descant in long notes. The organ returns. |
| h-tb3 | 17 (3/4) | 107 BPM, slows at the end | The accordion again with the horn a third below in the long notes, the flute descant and the organ. |
| h-coda | 6 (3/4) | slows from 28 to 40 frames per beat | The horn plays the last phrase. D-flat, then C7, the dominant of Region 3's F. |

## Instruments and SID techniques

- Reed organ: pulse wave whose width breathes (0.34 to 0.48) through the SID 8 low-pass, no vibrato; SID 9 doubles
  it, detuned by 3 cents. The top voice sits on the centre lead SID with the same pulse, never narrower than a third.
- Pedal: square through a low, slightly resonant low-pass (260 Hz), A-flat 1 upwards.
- Clarinet: hollow square with a small late vibrato. Flute: triangle with a late vibrato.
- Accordion: pulse whose width alternates quickly (reedy chorus) with a small vibrato on held notes.
- Horn: sawtooth whose filter opens on each note (SID 2, voice 3 owns the filter).
- Strums: short soft squares on the quiet SIDs 1 and 5.
- The wind and flute descants are written against the tune and the organ by `counter_line` (music/trad.py), so
  they do not double the tune at the unison.

## Transition

Enters on A-flat from Region 1's E-flat sus4. Leaves on C7 (dominant of F) for Region 3.
