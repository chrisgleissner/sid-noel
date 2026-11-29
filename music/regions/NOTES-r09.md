# Region 9 "Faithful" (A-flat major)

Module: `music/regions/r09_faithful.py`. Build: `.venv/bin/python music/cycle.py 9`. 334 beats (about 293 s).
The render exits 0. The module imports `interlock`, `later`, `guide`, `pslice` and the `r08_flute` instrument
from `r08_gloria.py`.

## Form

| Block | Bars | Beats | Key / meter | What happens |
| --- | --- | --- | --- | --- |
| r09-intro | 6 | 24 | Ab, 4/4 | Comes in from Region 8's Eb13. Abmaj9, Dbmaj9#11/Ab, Fm9, Dbmaj9, Bbm9, Eb13sus4. The snow motif (Bb5 F5 G5) plays on the left and right bells. The Jingle Bells head (C6 C6 C6) is on the vibes. |
| r09-faithful | 21 | 84 | Ab, 4/4 | O Come, All Ye Faithful in full. The verse up to "triumphant" is on the voice. "Come and behold him" is on the flute, an octave up. The refrain is on the brass, and the lead joins an octave above for the last "O come let us adore him". A guide-tone line is on the vibes. Guitars play arp_pair in the refrain, with soft brushes. |
| r09-manger | 17 | 51 | Ab, 3/4 | Away in a Manger (Kirkpatrick) as a lullaby on the vibes. Nylon guitars, a slow high arpeggio layer and pads. The music box answers at phrase ends. No drums. |
| r09-interlude | 4 | 16 | Ab, 4/4 | Both carols at once. "O come all ye faithful" (the head, bars 1-4) is on the brass. "Away in a manger" (bars 1-4, rewritten in 4/4) interlocks between the left and right bells. |
| r09-manger2 | 17 | 51 | Ab, 3/4 | Away in a Manger, reharmonised (Fm9, Gbmaj9#11, Db69/F, Bbm9/Eb). The first half is on the voice, the second half on the flute an octave up. Guide tones are on the vibes. Sparkle, ostinato (3 against 4) and soft shaker. |
| r09-faithful2 | 21 | 84 | Ab, 4/4 | O Come, All Ye Faithful, second statement, reharmonised (Ab69, Gbmaj9#11, Eb6, Cm7). The verse is on the lead, with the ping-pong echoes. "Come and behold him" is on the brass. In the refrain the lead plays with the voice an octave below and the flute an octave above. The last "O come let us adore him" adds interlocking bells, brass an octave below, ostinato, sparkle, brushes and shaker. Jingle Bells head on the vibes. |
| r09-outro | 6 | 24 | Ab -> Db | Quiet. The snow motif, then the last line of Away in a Manger ("the little Lord Jesus asleep on the hay") on the music box. It ends on Gbmaj9/Ab -> Ab13sus4, the dominant of D-flat, so Region 10's Silent Night (Dbmaj9, pickup Ab4) follows. |

## Carol transcriptions (as used, in A-flat; quarter = 1 beat)

O Come, All Ye Faithful (Adeste Fideles, J. F. Wade). Checked against the Wikipedia LilyPond score, which is in
G, and moved up a semitone. Pickup `Ab4` at the end of bar 0.
`Ab4(2) Eb4 Ab4 | Bb4(2) Eb4(2) | C5 Bb4 C5 Db5 | C5(2) Bb4 Ab4 | Ab4(2) G4 F4 | G4 Ab4 Bb4 C5 | G4(2) F4. Eb4 |
Eb4(4) | Eb5(2) Db5 C5 | Db5(2) C5(2) | Bb4 C5 Ab4 Bb4 | G4(2) Eb4 Ab4 | Ab4 G4 Ab4 Bb4 | Ab4(2) Eb4 C5 |
C5 Bb4 C5 Db5 | C5(2) Bb4 C5 | Db5 C5 Bb4 Ab4 | G4(2) Ab4 Db5 | C5(2) Bb4. Ab4 | Ab4(4)`.

Away in a Manger (W. J. Kirkpatrick, "Cradle Song", 1895, the tune sung in the UK). This is the tune the brief
asks for, not "Mueller". Checked against the Wikipedia LilyPond score, which is in F, and moved up a minor third.
Pickup `Eb4`. `Ab4 Ab4 Bb4 C5 (eighths) | Ab4 Ab4 C5 Db5 | Eb5 Eb5 F5 | Db5(2) Bb4 C5 | Db5 Db5 Eb5 |
C5 C5 Ab4 C5 | Bb4 F4 Ab4 | G4(2) Eb4 |`, then the first four bars again, then `Db5 Db5 Eb5 | C5 C5 Ab4 C5 |
Bb4 F4 G4 | Ab4`.

## Decisions

- **Ending.** Region 10 opens on Dbmaj9 with the Silent Night pickup Ab4. Region 9 therefore ends on Ab13sus4,
  approached from Gbmaj9/Ab, with the Ab pedal held in the bass for the last two bars. Keys, pads and bass fade
  over the last bars (levels about 4 / 2 / 4), so the change into Region 10 is quiet.
- **Combining the two carols.** Away in a Manger is in 3/4 and Adeste in 4/4, so they are only combined in the
  4/4 interlude. There the first four bars of Away in a Manger are rewritten in 4/4 against the Adeste head. The
  last bell note is changed from Db6 to Bb5, because Db6 would clash with the brass C5 over Eb13sus4.
- **Chords.** Where the melody sits on a root, the 69 chords (Ab69, Db69) replace maj9 chords, to avoid
  major-seventh rubs against the melody. At the cadence of "O come let us adore him", Ab69/Eb replaces
  Eb13sus4 on the half bar before the climax.
- The first statement of Away in a Manger is kept bare (no drums, vibes and nylon guitars) as the calm centre
  of the region.

## Clashes

`tools/analyze_score.py`: none on a beat. Two off the beat (passing tones against guitar notes).

## Known weaknesses

- Reasoned only, not heard. Three melody voices together in the last Adeste refrain (lead, voice an octave
  below, flute an octave above), plus brass and bells, may sound heavy. Lowering the `wind` dyn would help.
- The Adeste reharmonisation is mostly a change of chord colour. Its cadences stay close to the hymn.
