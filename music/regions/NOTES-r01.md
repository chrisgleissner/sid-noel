# Region 1 "Embers" (D-flat major)

Module: `music/regions/r01_embers.py`. Build: `.venv/bin/python music/cycle.py 1`. 306 beats, 198.5 s (3:19).
Recomposed in revision 5 (brief `docs/briefs/recompose-traditional.md`). The earlier arpeggio texture was rejected
by the user as too fast and too prominent.

## Material

- Jingle Bells (Pierpont, 1857), chorus, 16 bars, in the usual rhythm.
- Deck the Halls (Welsh traditional), 16 bars, A A B A.

## Form

94 BPM (32 frames per beat), 4/4, with small ritardandi at the end of each block.

| Block | Bars | What happens |
| --- | --- | --- |
| e-intro | 4 | Harp and bass alone. The celesta plays the first "jingle bells" once. |
| e-jingle | 16 | Jingle Bells on the celesta, its echo on the right SID half a beat later. Harp, triangle bass, sleigh-bell tick on beats 2 and 4. |
| e-deck | 16 | Deck the Halls on the flute. The celesta answers the phrase ends with the "fa la la" figure. A soft pad enters at the B part. |
| e-deck2 | 16 | The celesta has the tune and the flute answers the phrase ends. The pad plays throughout. |
| e-jingle2 | 16 | Jingle Bells again, with the pad under it. |
| e-coda | 8 | The pad and harp slow down (tempo 32 to 44 frames per beat). The celesta plays "jingle all the way" once more. The harmony ends on E-flat sus4, the dominant that Region 2's A-flat resolves. |
| e-rest | half a bar | Silence, so that held voices are released before Region 2. |

## Instruments and SID techniques

- Celesta / music box: triangle with a one-frame octave strike that decays to silence (`strike`).
- Harp: soft triangle pluck, broken chords in eighths below the tune (A-flat 3 to F4).
- Bass: round triangle through the SID 4 low-pass, roots and fifths.
- Flute: triangle with a delayed vibrato that starts only on held notes.
- Pad: pulse with slowly breathing width on SID 8 through a low-pass whose cutoff follows a per-block curve; SID 9
  doubles it (kit unison, 3 cents).
- Sleigh-bell tick: short high noise, one hit on beats 2 and 4.
- Everything essential is on SIDs 1-8. The echo on SID 5 is a quiet, filtered copy of the celesta.

## Transition

Ends on E-flat sus4 and a half bar of silence. Region 2 opens on A-flat with a D-flat/A-flat pedal. The cycle loop
joins Region 10's last chord (D-flat) to this region's opening harp chord on D-flat.
