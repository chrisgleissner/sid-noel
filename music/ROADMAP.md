# Composition roadmap (about 45.7-minute cycle), release 1.0.2

## Release 1.0.2: every carol arranged to the reference standard (2026-12-10)

The four reference carols (Jingle Bells, Carol of the Bells, O Holy Night, Silent Night) are unchanged. The other
fourteen carols were re-arranged one region at a time, each with its own palette, hand-written counter-lines and
SID techniques in the foreground. Descriptions per carol: `docs/reviews/reference-1.0.2.md`.

- Region 3 lost the 1.0.1 opening solo of The First Noel so that Hark! fits in the region's length.
- Region 10 grew from 151.8 s to 209.1 s because Joy to the World is now a full carol after Silent Night.
- Cycle length: 137,292 frames, 2739.02 s (45 min 39.0 s) at 50 Hz. 15 sample hits in the whole cycle.

| Region | Start | Carols | Style | Featured SID techniques | Samples | Tempo (BPM) | Key |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 Embers | 0:00 | Jingle Bells; Deck the Halls | sleigh ride (reference); Renaissance dance band | shawm with fast PWM and a grace frame, trill wave table, pulse drone flipping a fifth, sackbut walk | sleigh shakes; tambourine | 107 swing; 125, 4/4 | Db |
| 2 Hearth | 3:25 | Good King Wenceslas; O Tannenbaum | folk band by the fire; chamber waltz | concertina and whistle in octaves, a 19-bar canon, one-frame glint arpeggios, written dulcimer tremolo, legato cello with glide | guitar | 83, 4/4; 94, 3/4 | Ab |
| 3 Noel | 7:58 | The First Noel; Hark! the Herald Angels Sing | consort of canons (refined); festive town band with bells (recomposed after 1.0.2) | bow-bite filter envelopes, late vibrato, sackbut blat; cornet tune, two-horn chorale, tuba oom-pah, glockenspiel broken chords (one gate per note, middle-high register), flute descant, sleigh bells | none | 75, 3/4; 94, 4/4 | F, D Dorian; F |
| 4 Window | 13:25 | We Wish You; Jolly Old Saint Nicholas | 5/4 clockwork hocket (rebalanced); comic toy-shop 4/4 | hocket across 8 SIDs, light PWM arpeggios through open low-pass filters (no b9s, after 1.0.2); toy piano hammer frame, whisper through a high-pass, bassoon glides, tick-tock | wood block | 94, 5/4; 83, 4/4 | Bb |
| 5 Bells | 18:27 | Carol of the Bells; Ding Dong Merrily on High | carillon (reference); change ringing | Plain Hunt peal panned odd/even, triangle-sawtooth clang, slurred clarion Gloria, Gloria canon a bar later a fourth lower | bell; handbell | 125, 3/4; 94, 4/4 | Gm; Bb |
| 6 Wassail | 23:02 | God Rest Ye Merry, Gentlemen; I Saw Three Ships | march over a very deep bass; Irish jig | hard-synced reed (fixed formant), band-pass noise wind, interlocking one-frame off-beat chords, resonant plucked deep bass; grace-note cuts, PWM accordion | chime; tambourine | 94, 107, 125; 6/8 jig | Cm; Eb |
| 7 Holy Night | 27:40 | O Holy Night | aria to massed choir (reference) | (unchanged) | none | 68, 6/8 | C, Ab, Db |
| 8 Gloria | 32:41 | Angels We Have Heard on High | radiant counterpoint and dialogue | breathing square through a high-pass, band-pass viola, narrowing cornett, sparkle frame, Gloria passed bar by bar and run in three-voice canon, one-frame halo chords, timpani falling a fifth | crotales | 83, then 94, 4/4 | F |
| 9 Faithful | 37:14 | O Come, All Ye Faithful; Away in a Manger | majestic organ and two choirs; chamber trio with harp | organ ranks (32-foot triangle to mixture arpeggio), trumpets with a rip, trompette-en-chamade low-pass, timpani; legato cello, harp | choir "ooh" with fade; harp | 75, 4/4; 75, 3/4 | Ab |
| 10 Return | 42:10 | Silent Night; Joy to the World | lullaby (reference); restrained hymn | reed pipe with opening low-pass, flugelhorn with swelling low-pass, glass bell canon, one-frame shining chord, Mason's imitation; music-box goodnight | glockenspiel | 6/8, 2.4 s per bar; 83, 2/4 | Db |

Key joins: Region 1 ends on Eb7sus4 (into Ab), 2 on C7 (F), 3 on F7 (Bb), 4 on D7 (G minor), 5 on G7 (C minor),
6 on G7 (Region 7's C), 7 in Db (Region 8 starts in F), 8 on Eb7 (Ab), 9 on Ab7 (Db), 10 in Db
(Region 1's Db).

The revision 5 table below is kept for reference. It no longer describes the music.

## Revision 5: traditional recomposition (2026-12-06)

The user heard the 1.0.0 video and found the music "too weird" and "trying too hard". The wish: a quiet Christmas
evening with traditional, singable songs, each different in style from the previous one. Brief:
`docs/briefs/recompose-traditional.md`. Measured causes of the faults: `docs/reviews/timbre-lab.md`.

What changed:

- Regions 1, 2, 5, 6, 8 and 10 were rewritten. Region 7 keeps its composition and got timbre fixes (no echoes on the
  aria, harp below the aria, narrower vibrato). Region 9 keeps its form with plain hymnal harmony. Regions 3 and 4
  are unchanged (the user liked the canons and the 5/4 hocket).
- Toolkit: per-bar tempo changes (`Block.tempo` in `music/expr.py`), accompaniment helpers in `music/trad.py`,
  automatic echo voices removed from `music/kit.py`, SID 9 unison detune narrowed to 3 cents,
  `tools/sid_lab.py` and `tools/lab_compare.py` (isolated hardware timbre lab), `tools/beating_check.py`.
- Cycle length: 44 min 34.4 s (134,052 frames).

| Region | Start | Style | Carols | Tempo (BPM) | Key |
| --- | --- | --- | --- | --- | --- |
| 1 Embers | 0:00 | music box, flute, harp | Jingle Bells, Deck the Halls | 94, 4/4 | Db |
| 2 Hearth | 3:17 | harmonium chorale; Ländler | Good King Wenceslas, O Tannenbaum | 75, 4/4; 107, 3/4 | Ab |
| 3 Noel | 8:02 | consort of canons (unchanged) | The First Noel, Hark! | 75, 3/4 | F, D Dorian |
| 4 Window | 13:13 | 5/4 hocket (unchanged) | We Wish You, Jolly Old St Nicholas | 94, 5/4 | Bb |
| 5 Bells | 18:07 | carillon; recorder consort | Carol of the Bells, Ding Dong Merrily | 107, 3/4; 94, 4/4 | Gm, Bb |
| 6 Wassail | 22:53 | march over a very deep bass; jig | God Rest Ye, I Saw Three Ships | 94, 107, 125 (march); 6/8 jig | Cm, Eb |
| 7 Holy Night | 27:32 | aria to massed choir | O Holy Night | 68, 6/8 | C, Ab, Db |
| 8 Gloria | 32:32 | trumpet; antiphonal violins | Angels We Have Heard on High | 83, then 94, 4/4 | F |
| 9 Faithful | 37:17 | organ hymn; organ trio | Adeste Fideles, Away in a Manger | 75, 4/4; 62.5, 3/4 | Ab |
| 10 Return | 42:11 | guitar lullaby; music-box goodnight | Silent Night, Joy to the World | 6/8, 2.4 s per bar | Db |

The revision 4 table below is kept for reference. It no longer describes the music.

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
