# Composition roadmap (45-minute cycle), revision 4

## Revision 4: recomposition (2026-12-05)

The user rejected revision 3 as boring, predictable, harmonically thin and lacking SID character, and asked that
every region sound entirely different (style, instruments, technique) and that some regions use very deep organ
bass and a large choir of interacting voices. All ten regions were recomposed (brief: docs/briefs/recompose.md;
plan: docs/briefs/recompose-plan.md; reviews: docs/reviews/recompose-1.md and recompose-2.md). The fixed tempo of
revision 3 is gone: each region, and some sections, set their own frames per beat (a multiple of 4).

| Region | Style | Featured SID technique | Tempo / metre | Key |
| --- | --- | --- | --- | --- |
| 1 Embers | nocturne on a cantus firmus | morphing glass arpeggios (3-6 frames per step), ring bell | 62.5 BPM (48), 4/4 | Db |
| 2 Hearth | passacaglia over Good King Wenceslas | resonant gliding bourdon, recorder and viol consort | 68.2 (44) 4/4; 57.7 (52) 3/4 | Ab Mixolydian |
| 3 Noel | consort of canons, Renaissance polyphony | PWM viols without arpeggios, crossing pulse-width unison | 75 (40), 3/4; Hark in 4/4 | F, D Dorian |
| 4 Window | clockwork hocket | single-gate sixteenth arpeggios, drum programs on melodic voices | 93.75 (32), 5/4 | Bb, all twelve roots |
| 5 Bells | phasing bell minimalism | ring bells, arpeggio acceleration to a 1-frame timbre | 83.3 (36), 3/4 against 4 and 5 | G minor to Bb |
| 6 Wassail | dark procession over a drone | hard-sync fiddle with a pitch-sweep wavetable | 57.7 (52), 4/4 then 6/8 | C Aeolian to Eb |
| 7 Holy Night | aria to massed choir | 12/8 harp arpeggio, 8-SID choir over a 32-foot pedal | 6/8 | C, Ab, Db |
| 8 Gloria | still airborne chorale, prolation canon | breath, PWM and band-pass swells only | 53.6 (56), 4/4 | F |
| 9 Faithful | cathedral organ hymn, then an organ trio | organ ranks (32- and 16-foot pedal, diapason, octave, one-frame mixture), two choirs | 75 (40) 4/4; 62.5 (48) 3/4 | Ab with Fb |
| 10 Return | pedal-point Silent Night with a comb | hard-synced pulse comb, resonant opening low-pass | 68.2 (44), 3/4 | Db |

Deep bass and massed voices: Regions 7 and 9 (32-foot pedal on A-flat 0 / D-flat 1, choirs across the UltiSIDs);
Region 6 has the deepest moving bass line. Player constraints found during the recomposition are listed in
VOCABULARY.md ("SIDWave player constraints").

Revision 3 is kept below for reference.

## Revision 3 (2026-11-29)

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
