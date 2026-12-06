# Region 9 "Faithful" (A-flat major)

Module: `music/regions/r09_faithful.py`. Build: `.venv/bin/python music/cycle.py 9`. 344 beats, 293.7 s (4:54).
The form is the one of the earlier version (organ hymn, then an organ trio). Revision 5 changed the harmony to plain
hymnal harmony and kept the instruments (`docs/briefs/recompose-traditional.md`).

## Material

- O Come, All Ye Faithful (Adeste Fideles, J. F. Wade), A-flat, 4/4.
- Away in a Manger (W. J. Kirkpatrick, "Cradle Song", 1895), A-flat, 3/4.

## Form

75 BPM (40 frames per beat) in 4/4. The organ trio is 3/4 at 62.5 BPM (48 frames per beat).

| Block | Bars | What happens |
| --- | --- | --- |
| f-prelude | 8 | The 32-foot pedal enters alone (A-flat 0, about 26 Hz), then the 16-foot rank. The manual and the mixture build the chord. |
| f-verse1 | 13 | The organ gives out line 1. The left choir sings line 2. The right choir sings line 3 and the left choir follows it two beats later an octave lower (a canon). |
| f-adore1 | 8 | "O come, let us adore Him" three times, each by harmony. First on the tonic (left choir), second on F minor (right choir), third falls onto F-flat major and climbs through G-flat to A-flat (both choirs, sopranos and altos crossing). "Christ the Lord" with everyone. |
| f-verse2 | 13 | As verse 1, plus a reed descant (SID 6). |
| f-adore2 | 8 | The refrain again. |
| f-interlude | 6 | The organ alone; the F-flat chord once more; the stops close one by one. |
| f-cradle1 | 19 (3/4) | Away in a Manger as a quiet organ trio: an 8-foot flute has the tune, a 4-foot flute line moves against it, the 16-foot pedal walks (two notes to the bar). The 32-foot rank doubles the walk an octave lower. |
| f-cradle2 | 21 (3/4) | The tune again with a closing extension. The same stops, harmonised as in a hymnal. |

## Instruments and SID techniques

- Pedal: 32-foot rank is a pure triangle two octaves below the written bass. The 16-foot rank is a square through a
  closed low-pass (230 Hz) on SID 4.
- Manual: 8-foot diapason (three squares on SIDs 3, 5 and 7 with slowly breathing width), 4-foot octave (triangles on
  SIDs 1 and 5), mixture (the chord with its octave and twelfth as a one-frame arpeggio, heard as one bright timbre).
- Congregation: left choir of squares (SIDs 2 and 3), right choir of sawtooth voices (SIDs 6 and 7), each with
  soprano, alto and tenor, a breath at the attack and no vibrato.
- Reed descant: sawtooth through a resonant low-pass. Trio flutes: soft triangle (8-foot) and narrow pulse through the
  SID 1 low-pass (4-foot). No vibrato on organ stops.
- The harmony is triads and sevenths. The F-flat of the refrain is the one colour chord.

## Transition

Enters on A-flat from Region 8's E-flat 7. Ends on A-flat 7, the dominant of Region 10's D-flat.

The earlier notes of this file (a refinement-pass version with bells, fugato and chorale blocks) described blocks
that no longer exist and were removed.
