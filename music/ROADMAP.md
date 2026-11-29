# Composition roadmap (45-minute cycle), revision 3

Revision 3 follows the user's approval of reference v4 (2026-11-29): "that song is much better. let's use that."
Every region is now carol-driven like v4. Recognisable public-domain Christmas melodies are quoted clearly,
reharmonised, passed between instruments and combined with counter-melodies, in the C64 sound of v3/v4:
chord arpeggios, PWM pads, filtered echoes and per-SID filter motion. See docs/DIRECTION.md.

Fixed for the whole cycle: 44 frames per beat (68.35 BPM). No triplets (44 frames do not divide by 3); a livelier
feel comes from eighth and sixteenth subdivision. Each region is one module in `music/regions/`, and
`music/cycle.py` assembles them.

| Region | Target length | Key | Carols | Module |
| --- | --- | --- | --- | --- |
| 1 Embers | 2.4 min | Db | Jingle Bells (music box, ballad), Deck the Halls | r01_embers.py (from v4) |
| 2 Hearth | 5.0 min | Ab | Good King Wenceslas (4/4), O Tannenbaum (3/4) | r02 |
| 3 Noel | 5.0 min | F | The First Noel (3/4), Hark! The Herald Angels Sing (4/4) | r03 |
| 4 Window | 5.0 min | Bb | We Wish You a Merry Christmas (3/4), Jolly Old St Nicholas / Up on the Housetop (4/4) | r04 |
| 5 Bells | 5.0 min | G minor to Bb | Carol of the Bells (Shchedryk) ostinato in a bright reharmonisation, Ding Dong Merrily on High | r05 |
| 6 Wassail | 5.0 min | Eb | God Rest Ye Merry, Gentlemen (major reharmonisation), I Saw Three Ships | r06 |
| 7 Holy Night | 5.0 min | C to Db | O Holy Night (3/4), the climax of the cycle | r07 |
| 8 Gloria | 5.0 min | F | Angels We Have Heard on High (Gloria melisma), It Came Upon the Midnight Clear | r08 |
| 9 Faithful | 5.0 min | Ab | O Come, All Ye Faithful, Away in a Manger (3/4) | r09 |
| 10 Return | 2.9 min | Db | Silent Night (3/4), Jingle Bells, Joy to the World, music-box outro | r10_return.py (from v4) |

Character of each region (user, 2026-11-29: "some part of the song to be spherical and sublime whereas other
parts are comforting and feature very deep base line, others meanwhile bring more orchestra and yet others
reminiscent of a quiet piano bar or a private audience in a concert hall, yet all christmassy"):

The cycle must excel in its contrasts and be a showcase of what the C64 SID can do, while staying immersive and
Christmassy (user). Contrast between neighbouring regions in density, register, timbre and space is a goal in
itself.

| Region | Character |
| --- | --- |
| 1 Embers | intimate, quiet piano bar (approved v4, keep) |
| 2 Hearth | comforting, very deep bass line (low octave-1 bass, warm sustained pads) |
| 3 Noel | orchestral (strings, brass and woodwind choirs, antiphonal left/right) |
| 4 Window | quiet piano bar (electric piano, brushes, walking upright bass, jazz voicings) |
| 5 Bells | spherical and sublime (high shimmering arpeggios, echoes, slow filter swells, wide stereo) |
| 6 Wassail | comforting, very deep bass line |
| 7 Holy Night | private audience in a concert hall: a solo recital (one lead and one accompanying instrument), growing to an orchestral climax |
| 8 Gloria | spherical and sublime |
| 9 Faithful | orchestral (Adeste), then a chamber-recital Away in a Manger |
| 10 Return | approved v4, keep |

Long-range relations:

- The Jingle Bells head motif ("jingle bells, jingle bells") recurs as a music-box or vibraphone answer in most
  regions.
- The snow motif (bells Eb6 Bb5 C6) marks transitions between regions.
- Each region ends on a pivot into the next region's key, so the cycle flows without breaks. Region 10's music-box
  outro leads into Region 1's intro, which closes the loop.
