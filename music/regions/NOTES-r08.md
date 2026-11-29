# Region 8 "Gloria" (F major)

Module: `music/regions/r08_gloria.py`. Build: `.venv/bin/python music/cycle.py 8`. 346 beats (about 304 s).
The render (`tools/render_stream.mjs`) exits 0.

## Form

| Block | Bars | Beats | Key / meter | What happens |
| --- | --- | --- | --- | --- |
| r08-intro | 6 | 24 | F, 4/4 | F-major arpeggios after Region 7's pivot into F. The snow motif (G6 D6 E6) plays on the left and right bells. The Gloria melisma is hinted on the vibes, far away. Bass enters in bar 3. |
| r08-angels | 21 | 84 | F, 4/4 | Angels We Have Heard on High in full. Verse 1 is on the voice (lead2). Verse 2 is on the flute, an octave up. The vibes play the Jingle Bells head. Refrain 1 is on the lead, with the alto line of the Barnes harmonisation on the brass. Refrain 2: the melisma interlocks note by note between bellL and bellR, the vibes play parallel sixths below it, plucked guitars play arp_pair, and soft brushes come in. |
| r08-midnight | 17 | 51 | F, 3/4 | It Came Upon the Midnight Clear (Willis) on the clarinet (wind). Interlocking nylon guitars, a slow high arpeggio layer and pads. A guide-tone counter-line is on the voice. Bells and vibes answer between phrases. |
| r08-interlude | 5 | 20 | F, 4/4 | Thin texture. The Gloria sequence passes between the left and right bells, with sixths on the vibes, plus sparkle, pads, a bass pedal line and a little shaker. The voice gives the Midnight Clear pickup as a call. |
| r08-midnight2 | 17 | 51 | F, 3/4 | Midnight Clear, reharmonised (Dm9, Bbmaj9#11, A13sus4-A9, Gm9/C). The melody passes voice -> vibes -> brass -> lead, one phrase each. Guide tones are on the clarinet. Ostinato (3 against 4), sparkle and shaker. |
| r08-angels2 | 23 | 92 | F, 4/4 | Angels, second statement and the climax of the region. Verse 1 is on the brass. Verse 2 is on the voice and the flute in octaves. Both refrains are on the lead, with interlocking bells, vibes in sixths, ostinato and brushes. A 2-bar tag ("in excelsis Deo") repeats on the voice and vibes and ends on the half cadence. |
| r08-outro | 6 | 24 | F -> Ab | Fmaj9, Dm9 and Bbmaj9 with the snow motif and a last melisma fragment. Then Dbmaj9 (bVI of F, which is IV of Ab) and Eb13sus4 -> Eb13 lead into Region 9. The snow motif in Ab (Bb5 F5 G5) plays over Dbmaj9. |

## Carol transcriptions (as used, in F; quarter = 1 beat)

Angels We Have Heard on High ("Gloria", arr. E. S. Barnes). The melody, and the alto line used as the
counter-melody, were checked against the LilyPond score in the English Wikipedia article. The verse matches the
Hymnary.org incipit 33355 43323 53213.

- Verse: `A4 A4 A4 C5 | C5. Bb4 A4(2) | A4 G4 A4 C5 | A4. G4 F4(2)` (played twice).
- Refrain: `C5(2) D5 C5 Bb4 A4 (eighths) | Bb4(2) C5 Bb4 A4 G4 | A4(2) Bb4 A4 G4 F4 | G4. C4(8th) C4(2) |
  F4 G4 A4 Bb4 | A4(2) G4(2)`. The second ending adds `F4(4)`.
- Alto (refrain, first ending): `F4 A4 G4 F4(3) G4 F4 E4(3) F4 E4 D4(2) C4. C4 C4(2) C4 E4 F4 G4 F4(2) E4(2)`.
  In bar 5 the E4 is changed to D4 so that it does not rub against the F in the chord.

It Came Upon the Midnight Clear (R. S. Willis, "Carol"). Checked against the Wikipedia LilyPond score, which is
in B-flat 6/8. It is written here in B-flat (`_MID_BB`) and transposed up a fifth to F. One 6/8 bar equals one
3/4 bar (eighth = 1/2 beat). The pickup sits at the end of bar 0. Phrases: `C5 | A5 E5 G5 F5 D5 | C5 D5 C5 C5 |
D5 E5 F5 F5 G5 A5 | G5. ...`. The third phrase (`A5 A4 A4 B4 C#5 | D5 E5 F5 A5 | G5 F5 E5 D5 E5 D5 | C5`)
tonicises D minor; it is harmonised A9 -> Dm9 / Bbmaj9#11 -> G9, so the minor colour passes quickly.

## Decisions

- **Interlocking Gloria.** `interlock()` splits a melody note by note between two voices on opposite sides
  (bellL on SID 2 left, bellR on SID 6 right). Each note rings until that voice's next note. A note stops early
  when the other voice moves a semitone away from it, so the A/Bb steps in the melisma do not overlap.
- **Second voice.** A canon two beats behind was tried first. In this stepwise sequence it caused A-against-Bb
  clashes on many beats, so the vibes play diatonic parallel sixths below instead (`sixth_below`). Parallel
  sixths are the usual second voice in choral settings of this melisma.
- **Brass counter-melody.** The alto line of the Barnes harmonisation replaces a generated guide-tone line,
  because it is part of the familiar sound of the carol.
- **Chords that stay clear.** At points where the melody sits on the root, F69 and Bb69 replace Fmaj9 and
  Bbmaj9, so the major seventh in the arpeggios does not rub against it. In Midnight Clear, C9sus4 replaces
  C13sus4 (that chord contains both A and Bb).
- **Counter-lines.** `guide()` is a local variant of `kit.guide_line`. It leaves out major sevenths and
  thirteenths, checks every melody note during the chord (not only the first one), and falls back to any chord
  tone that does not rub against the melody.
- **Flute.** The stock `flute` breath chiff (noise at +24 semitones) is outside the SID frequency range for
  melodies above about B5, and the render failed on it. `INSTRUMENTS["r08_flute"]` is a copy with the chiff at
  +12. Region 9 uses it too.
- `later()` runs kit helpers that cannot take rests (arp_pair, ostinato) and places their output after a rest.
- Helpers that Region 9 imports: `interlock`, `later`, `guide`, `pslice`.

## Clashes

`tools/analyze_score.py`: 2 clashes on a beat and about 10 off the beat. All are passing melody notes against
chord tones: the E of the Midnight Clear melody over G9, and E/F in the sixths line.

## Known weaknesses

- Reasoned only, not heard. The interlocking bells in octave 6 may sound busy at the climax. If so, lower the
  `bellL`/`bellR` dyn in r08-angels2.
- The Midnight Clear tune is written in 6/8 and played in 3/4 at 68 BPM, so the dotted-quarter pulse is slow
  (about 45 per minute). This fits the calm mood, but the 6/8 lilt depends on the guitars and is not accented.
- Region 7 was written at the same time. The intro assumes Region 7 ends on a pivot into F, as the brief says.
