# Musical vocabulary: Christmas After Dark

One shared vocabulary for the whole 45-minute cycle. Influences supply principles, not imitation.

## Identity

- **Home key** D-flat major. Grid tempos only (whole frames per sixteenth): 40 frames per beat
  (75.19 BPM) for most of the cycle, 36 (83.54) for the livelier middle, 44 (68.35) for the slowest.
- **Hearth theme (H)**, 8 bars, the principal original melody. Rising 5-1-3 opening (Ab-Db-F), a
  descending line through the Lydian #11 (C over Gb), the peak Gb5 over the borrowed bVII (Cbmaj7),
  and an open ending on the fifth over Gb/Ab, so it can always continue.
  Harmony: `Dbmaj9 | Gbmaj7#11 | Ebm9 | Ab9sus4 Ab13 | Bbm9 | Cbmaj7#11 | Bbm11 Eb9 | Gbmaj9/Ab`.
- **Snow motif (S)**, a falling three-note figure (9-5-6, Eb-Bb-C in Db) for bells and plucks; used as
  an answering phrase, displaced against the bar.
- **Hearth cadence**: IVmaj7#11 - bVIImaj7#11 - Imaj9 (Gb - Cb - Db): two common tones, no dominant.
- **Breath cell**: the 3+3+2 (tresillo) grouping in eighths. It is shared by soul, Cape Verdean morna,
  Afro-Cuban, West African and Brazilian rhythm, so it is the bridge between regions: it moves from
  the bass into the plucked voices and percussion and back.

## Principles taken from the influences

- Evans/Guaraldi: rootless 3-5 note voicings that move by step; the left hand leaves space; quiet
  interplay; bells and celeste colours for Christmas without sleigh-bell clichés.
- Wonder/Gaye: singable melody with chromatic colour; long-form continuity (no stops, parts overlap);
  bass melodic in its own right.
- Jobim: melody notes on colour tones (9, #11, 13); chromatic inner-voice descent; quiet syncopation.
- Neo-soul (Rakei, La Havas, Hiatus Kaiyote): late-placed chords, 16th feel with light swing,
  occasional 5/4 or 7/8 bar that extends a phrase rather than breaking it.
- Cape Verde (Évora, Andrade): minor-major nostalgia (sodade), a 2-feel morna lilt, interlocking guitar
  and cavaquinho figures.
- Mande kora and desert blues (Jobarteh, Diawara, Bombino): cyclic interlocking ostinati over a modal
  pedal; melody ornamented by grace notes (SID slides).
- Ethio-jazz (Mulatu): minor pentatonic modes, vibraphone and muted brass colours in dialogue.
- Psychedelic soul and Khruangbin/YĪN YĪN: spacious grooves, echoes, economical melody, pentatonic
  colour.
- Maribou State/Sakamoto: slowly evolving pads and filters, restraint.
- Bach: independent lines; the Hearth theme and carols appear in canon and counterpoint.
- Galway: evolving pulse widths, filter swells and delayed vibrato as the expressive language of SID.

## Christmas melodies (public domain, written from the traditional tunes)

Silent Night (Gruber, 1818), The First Noel (traditional, printed 1823/1833), O Tannenbaum (German folk
melody), What Child Is This / Greensleeves (traditional), God Rest Ye Merry, Gentlemen (traditional),
O Come, O Come, Emmanuel (15th-century plainsong as printed 1851), We Three Kings (Hopkins, 1857),
Coventry Carol (16th century). Only the melodies are used, in new harmonisations. In the Bleak
Midwinter was dropped: the melody could not be reproduced with certainty.

## Ensemble (30 oscillators)

| SID | Pan | Roles |
| --- | --- | --- |
| 1 | left | electric piano (3), filter |
| 2 | left | strings (3), filter |
| 3 | left | plucks (2), woodwind (1), filter on woodwind |
| 4 | left | percussion (1), bells (1), vibraphone (1) |
| 5 | right | electric piano (3), filter |
| 6 | right | strings, unison copy of SID 2 detuned |
| 7 | right | plucks (2), soft brass (1), filter on brass |
| 8 | right | percussion (1), bells (1), vibraphone (1) |
| 9 | centre | bass (filter), kick, second lead |
| 10 | centre | lead, lead echo, atmosphere |

## Recomposition vocabulary (2026-12-05)

Instruments are built with the helpers in `music/instruments.py` (`pwm`, `pw_sweep`, `fenv`, `vib`, `breath`,
`strike`, `grace`, `flip`, `ring`, `sync`, `inst`) and are owned by one region (`rNN_*`); no instrument definition
is shared between regions. The old shared library is `music/legacy_instruments.py` (reference scores only).
`music/kit.py` holds the composition helpers (arpeggio lines, counter-lines, inner voices, canons by delay and
augmentation, modal mapping, hocket). A silent modulator or sync master is an instrument whose wavetable is
`[{"wave": "none"}]`; the clash count ignores it.

## SIDWave player constraints

Found while rendering the recomposed cycle with the window renderer (tools/render_stream.mjs); each one makes a
render window fail verification, so the score avoids it.

- An arpeggio that starts on the last beat of a section and is tied into the next section: re-strike arpeggios at
  section boundaries (Region 4 `_arp`).
- A repeated pitch whose second note is exactly as long as an echo's delay (22 or 44 frames for the lead's echoes,
  33 frames for the SID 10 echo behind lead2): the echo drops it. Make the notes equal (`_even_repeats`) or tie them.
- Arpeggios or held organ voices on padL1-3 (which carry the unison partners padR1-3) in dense blocks: the player
  mistimes, mistunes or drops notes of other voices (Regions 4, 5 and 9). Use other voices there.
- Too many distinct arpeggio tables in a window: the instrument table grows and the player fails in some window
  contexts (Region 4 ladder). Keep one or two arpeggio voices per dense block.
- A lead note held to a section's end: its echoes run into the next section and are cut. End it a few beats early.
- Wavetable, slide or detune pitches above B7: compile error in some windows (breaths at +24, not +36).

