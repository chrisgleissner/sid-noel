# Direction

This document records the current artistic and technical direction of Christmas After Dark and the user
decisions behind it. It is updated whenever the direction changes. Detailed status is in `docs/PROGRESS.md`,
technical state in `docs/STATE.md`.

## Deliverables

- A 45-minute circular Christmas composition for ten SIDs, played natively from the REU on the C64 Ultimate,
  with an animated fireplace scene. It runs indefinitely with no host.
- A YouTube master of six complete cycles, about 4 h 26 min 20 s as accepted by the user. The picture and
  audio come from the C64 Ultimate. The user uploads the master after the composition review gate in
  PROGRESS.md has passed.
- A downloadable release (PRG, REU image, configuration, documentation, checksums).

## Hardware rules (user decisions)

- All composition playback, tests and recordings run on the C64 Ultimate.
- The Ultimate 64 counts as a 9-SID machine.
- Every composition must sound complete on the 8 UltiSIDs alone. The two socket SIDs (9 and 10) only add
  optional width and echo, so owners without physical SIDs lose nothing essential.

## Music

The user's verdicts so far:

- v1 sounded "trite, like some kind of MIDI song".
- In v2 the first half had "very strange parts". These were partly a renderer bug at window joins and partly
  "bop" sounds from bass and piano attack transients. Both are fixed.
- v2 after those fixes "sounds much better". The user still wants a more natural, more atmospheric sound that is
  less "on the nose", more typical C64 sound such as arpeggios, and less MIDI. The user also wants better use of
  the ten SIDs, with more complexity and smartness while staying warm and relaxing.

- On Christmas character (2026-11-29): "We are not getting Christmas vibes from the songs. The song sounds too
  generic. There need to be more themes and references of traditional Christmas songs, or even modern Christmas
  songs like Last Christmas or Jingle Bells or similar."

- Refinement brief (user): "the composition must excel in its contrasts and be truly a showcase of what the C64
  SID can accomplish whilst being truly immersive and Christmassy"; "truly astonishing, almost breathtakingly
  beautiful contrasts and truly innovative combinations"; "ensure nothing is trite, nothing is kitschy".

- North star (user): "the best, most sophisticated Christmas music ever composed for the C64 - truly out of this
  world, truly exceptional in terms of sophistication, mastery of instruments, deeply familiar with the SID music
  history as well as the entirety of musical expression, but also approachable and immediately haunting".
  Refinement brief: docs/briefs/refine.md.

- Revision 5 (user, 2026-12-05/06, after the 1.0.0 video): the compositions were "too weird" and "trying too
  hard". The user wants a quiet Christmas evening with traditional, singable songs, each different in style from
  the previous one, "not boring but also not confusing", with the C64 showcased through good use of its sound
  and not through cleverness. Specific faults: Region 5 lead off-key and hollow; Region 6 grating high fiddle;
  Region 7 roughness on the aria's low and middle notes; Region 8 lead rising to full volume on every note.
  Liked and kept: Region 3 (canons and stretto of The First Noel, the closing swell), Region 4 (We Wish You as a
  5/4 hocket), Region 7's composition, and Region 6's very deep bass under a melody.

Resulting direction:

- **Nothing trite, nothing kitschy:** no sleigh-bell-on-every-beat clichés, no sugary parallel thirds stacked
  on the melody, no predictable key-change "lifts", no music-box overuse, no carol quoted plainly twice in the
  same dress. Christmas identity comes from the melodies themselves, set with restraint, surprise and taste.
- **Christmas identity first:** every region is built on recognisable Christmas melodies, not original themes
  with occasional hints. Carols are quoted clearly, reharmonised, passed between instruments, and combined in
  counterpoint (two carols at once where their harmonies fit). Original material only links them.
- **Copyright:** only public-domain melodies are quoted (traditional carols and 19th-century songs such as
  Jingle Bells, Deck the Halls, O Tannenbaum, Silent Night, Joy to the World, Hark the Herald, O Holy Night,
  God Rest Ye, Good King Wenceslas, We Wish You a Merry Christmas, Carol of the Bells/Shchedryk, The First Noel,
  O Come All Ye Faithful, Away in a Manger, Angels We Have Heard on High, Jolly Old St Nicholas, Up on the
  Housetop). Modern songs such as Last Christmas are still under copyright: quoting their melodies would make
  the YouTube video liable to Content ID claims. Their sound is evoked instead (80s synth-pop chord colour,
  sleigh bells, warm bell-like leads) without using their melodies.
- **Mood:** calm, reflective, relaxing, warm, Christmassy and positive. Never elevator music, never negative.
- **Pace and harmony:** tempo 62-84 BPM. Major, Lydian and bright Dorian colours.
- **C64 idiom first:**
  - fast chord arpeggios (shimmering chords) instead of block chords;
  - PWM pads and leads with moving pulse width;
  - delayed vibrato, portamento glides and resonant filter sweeps;
  - echoes made from extra SID voices.
- **Atmosphere:** filtered ping-pong echoes of the melody, independent slow filter motion per SID, long release
  tails and space between phrases. Melodies are hinted and shared between instruments, not hammered home.
- **Complexity with warmth:**
  - several arpeggio layers at different speeds and registers;
  - counter-melodies on vibraphone and voice;
  - cross-rhythm guitar ostinati (3 against 4);
  - reharmonised carols;
  - long-range thematic development (see `music/ROADMAP.md`).
- **Percussion:** soft only (brushes, shakers, hand percussion) and absent for long stretches.
- **Expression:** phrase-level dynamics (crescendo and diminuendo per part), and rolled or laid-back timing of
  a few video frames, applied by the renderer.

### Revision 5 (2026-12-06): traditional recomposition

Direction recorded after the verdicts above (brief: `docs/briefs/recompose-traditional.md`; measured causes of the
faults: `docs/reviews/timbre-lab.md`). This supersedes the earlier goals "nothing trite", "complexity with
warmth" and "reharmonised carols" where they conflict.

- Each carol is a traditional arrangement: the tune in its normal rhythm and metre, functional hymnal harmony,
  two to four verses in different dress. Variety comes from instrumentation and texture, not from structure.
- Sound rules from the timbre lab: no ring modulation on melodic voices; no swept hard sync on a lead; no
  narrow pulses on high leads; a lead is never doubled at the unison or beaten against a steady voice in the same
  register; echoes of a vibrato lead are not detuned; a lead swells over a phrase and never jumps to full level.
- Region 3 and Region 4 are unchanged. Region 7 keeps its composition with the timbre fixes. Region 9 keeps its form
  with plain hymnal harmony. Regions 1, 2, 5, 6, 8 and 10 were rewritten (music box; chorale and Ländler; carillon
  and recorder consort; march over a very deep bass and a jig with tempo changes 94, 107, 125 BPM; trumpet with
  antiphonal violins; guitar lullaby in 6/8).
- An isolated C64U test of the Region 7 lead showed that UltiSID and the ARMSID sockets match the reSIDfp
  emulation within 1 dB, so the roughness was a mix problem and not a hardware problem.
- Cycle length is now 44 min 34.4 s (134,052 frames, `build/cycle-stats.json`). The earlier
  figure of 45:02 and the 4 h 26 min 20 s master length above refer to the 1.0.0 video.
- Picture: the tree lamps are brighter. Each lamp is a 2 x 2 pixel bulb (was one pixel), its peak colour is slightly
  whiter, the fade curve exponent is 0.6 (was 1.6) so lamps stay bright for most of the cycle, the fade cycle is
  5.1 s (was 6.8 s), and an unlit lamp is dark amber (palette entry 4) instead of the blue-grey needle tone.

### Release 1.0.2 (2026-12-07): the C64 sound multiplied

User verdicts on 1.0.1 (brief: `docs/briefs/release-1.0.2.md`):

- Music: repetitive, mechanically phrased and emotionally cold; generic synthesizer or MIDI sound instead of
  authentic C64 music; many passages sound as if one SID were playing; too little difference between carols; too
  little genuine happiness. Earlier revisions were too unconventional, revision 5 overcorrected towards conservative
  simplicity. Traditional SID and digi techniques are under-used.
- Picture: 1.0.0 too dark (brown tree, scanlines); 1.0.1 brighter but too orange, especially around the fireplace;
  material colours, tonal separation and photographic balance are missing.

Direction for 1.0.2, which supersedes earlier items where they conflict:

- **Multiply the C64 sound, do not replace it.** Ten expertly programmed SIDs, each with the inventiveness of the
  best traditional SID music: chord arpeggios even where voices would allow block chords, waveform sequencing and
  characteristic attacks, PWM and evolving wavetables, melodic articulate bass lines, delayed vibrato and
  portamento, resonant filter motion, SID percussion, voice reassignment, interlocking arpeggios, spatial dialogue.
  Not a 30-voice synthesizer, tracker, MIDI soundfont or sampled orchestra.
- **Melodies stay traditional and singable** (kept from revision 5); sophistication comes from harmony,
  accompaniment, counterpoint, orchestration and development. Successive verses develop; they are not only
  re-instrumented. This replaces revision 5's "variety comes from instrumentation and texture, not from structure".
- **Every carol has its own personality** (table in the brief), with real emotional contrast including happiness.
  Relaxing, not uniform or sleepy. No kitsch, no elevator music, no conspicuous cleverness.
- **Tempo and percussion:** the revision-3 range of 62-84 BPM and "soft percussion only" no longer bind; each carol
  takes the tempo and rhythm its character needs (for example a gently swinging Jingle Bells, a dance for Deck the
  Halls). Revision 5's sound rules from the timbre lab stay binding (no ring modulation on melodic voices, no swept
  hard sync on a lead, no narrow pulse on high leads, no unison doubling or beating of a lead, no undetuned echoes of
  vibrato leads, leads swell rather than jump).
- **Keep:** The First Noel's canons and stretto, the 5/4 hocket of We Wish You, O Holy Night's structure, the very
  deep bass under God Rest Ye.
- **Digitised audio, moderately:** real recorded bells, acoustic percussion, natural attacks, subtle vocal texture
  and possibly sparse fireplace crackle, through the Ultimate Audio sampler from the REU. Samples add warmth and
  transients that synthesis cannot; they never carry an essential part, and some carols use none. No MOD/tracker
  aesthetic. All audio comes from the C64 Ultimate; nothing is added on the host.
- **SIDWave carries the samples (user, 2026-12-07):** "I would like SIDWave to be used for the songs that you create.
  So it should be extended with truly exhaustive digisample support, including what the Ultimate sound gives us."
  SIDWave gains full Ultimate Audio sampler support (branch `ultimate-sampler` in the sidwave repository); the
  score's sample hits go through SIDWave's compiler and trace. `music/digi.py` with `build/digi.json` is only a
  temporary bridge until then.
- **Picture, user verdict on the first 1.0.2 regrade (2026-12-07):** "you appear to have overcompensated towards
  neutral tones. I want the scene to be warm. The only source of illumination is the fireplace." The whole room is
  firelit: brightness falls off with distance from the fire while the light stays warm; shadows are deep warm
  darks, not grey or blue. The window view is the only cool element. Materials stay distinguishable under the warm
  light, without a monochrome orange cast.
- **Picture, user verdict on regrade iteration 3 (2026-12-07):** the tree "seems to be quite spindly, lacking color
  depth, whereas in earlier iterations the tree had some nice darker areas"; "various spurious bright dots in the
  left chair". Keep the tree dense with dark inner shadows and tonal depth; no stray bright pixels in furniture.
- **User verdicts on the released 1.0.2 export (2026-12-11):** the candles looked two-dimensional (their curvature
  must show through shading); the firebox showed a dark-brown patch that came and went with the flames; the
  candle flicker showed its bounding box; Hark! sounded menacing and was recomposed (the new town-band version is
  "much better"); grade every part of the picture and its animations for realism and fix what is found.
- **Tree LEDs, user verdict on picture round 2 (2026-12-11):** the 2-pixel LEDs with a 5.1 s glow are right as
  they are; do not make them more prominent. The candles should still be more three-dimensional.
- **Picture:** warmth from local illumination and natural material colours, not a global orange cast; preserved
  tree visibility; subtle CRT look without darkening.

## Picture

The user's verdicts:

- The multicolour bitmap conversions (4 cycles) were not good enough.
- The user chose full-frame **uPic**: 384x256, 16 colours, every pixel its own colour, no borders, palette
  changeable at runtime. The look must be photographic.
- The uPic still is "good". The fire, however, "looks too much like it is being distorted. It does not burn
  naturally. I expect flames, actual flames."

- The fire after the rework: "the fire looks great now!" A recurring 1-3 frame overlay every 3-5 s was reported
  and is being fixed without changing the fire.
- The window: "the wintry scene outside ... looks too bright. think about a winter evening, just as evening
  transitions to night."

- Details (user): the window frame's top shows a dark blue area as if transparent; the frame must be solid wood.
  The fire's glow on the hearth and mantel is "great"; the round tree ornaments should gently reflect the fire's
  glow too, without becoming a distraction.

Resulting direction:

- **Display:** full-frame uPic, PAL 50 Hz. uPic is PAL only, so there is no NTSC version.
- **Look:** a photographic dark cabin at night, lit by the fire and candles. The window shows late blue hour:
  deep indigo sky, dim blue-grey snow, soft flakes; the room's warmth dominates.
- **Fire:** simulated, real flames (tongues rising from the logs, detaching, flickering, fading; white-yellow
  core, orange body, red tips). No warping of a still image. Played as a non-repeating video texture from the REU.
- **Other motion:**
  - candles that flicker;
  - snow in several depth layers with wind, never repeating;
  - tree lights that twinkle independently, with glints;
  - slow light drift in the window;
  - firelight breathing on the room through palette changes.
- **Priority:** music timing always comes first. Zero missed frames is a release condition.

## Working rules

- Hardware testing on the C64 Ultimate only (user, 2026-11-29).
- Automated tests must detect song and video playback problems; repo tooling follows the user's vivipi and
  c64bridge repositories where that benefits the outcome, without complexity for its own sake.

- Commit and push often, including direction and progress documents (user request).
- Track progress in `docs/PROGRESS.md` after every step and report milestones without being asked.
- The user judges sound. Claude cannot hear, so musical verdicts from Claude are reasoned, not heard.

- 2026-12-03: The user skips the composition review (listening) gate. The recorded cycle goes to the
  YouTube master and the release without a listening verdict.
