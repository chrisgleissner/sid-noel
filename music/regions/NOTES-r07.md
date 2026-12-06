# Region 7 "Holy Night" (C, A-flat, D-flat)

Revision 5 (see the last section) kept the composition and changed its timbre. The sections below describe the
refinement-pass version. Where they differ from the revision 5 section (key plan, block names and lengths, echoes,
registers), the revision 5 section and the module docstring apply.

Module: `music/regions/r07_holynight.py`. Build: `.venv/bin/python music/cycle.py 7`.
Rewritten in the refinement pass (brief `docs/briefs/refine.md`, review `docs/reviews/composition-r06-r10.md`).
Character: a private audience in a concert hall. A solo recital (one voice, one piano) grows through a fugato
into an orchestral "Fall on your knees", which is the emotional and dynamic peak of the cycle.

Length: 336 beats (about 295 s), all in 6/8 bars of three beats. Render and loudness: see "Results".

## Form

| Block | Bars | Beats | Harmony | What happens |
| --- | --- | --- | --- | --- |
| hn-intro | 8 | 24 | C pedal, Cmaj9, Fmaj9/C, G9sus4 | "The lights go down": a deep C on the double bass, a tower bell (ring modulation) tolling twice, the snow motif once and augmented (C6 G5 A5 in dotted quarters), then the accompanist alone. |
| verse | 28 | 84 | C; real dominants (G9, G13), B7b9 -> Em7 at "the soul felt its worth" | Bars 0-10: voice and piano alone; the piano's left hand answers "O holy night" in the gap. Bars 12-19: a clarinet descant in contrary motion (trio). Bars 19-27: the double bass enters; from bar 24 a horn line and soft strings (four independent lines over the piano). Ends on G13sus4. |
| refrain | 24 | 72 | starts on vi (Am9), ends G9 -> Am9 (deceptive) | First "Fall on your knees", inward: the same singer, the piano now in flowing eighths, clarinet silent. Strings and bass enter under "O night divine". |
| fugato | 13 | 39 | Am - A9 - Dm - D9 - Gm - G9 - Cm - G7b9, then a G pedal | Four-voice fugato on the "Fall on your knees" head, bed silent: clarinet (A minor), horn (D minor), voice (G minor), double bass (C minor). Then a stretto over a G pedal, strings and a halo return, G7b9 opens into C minor. |
| knees | 24 | 72 | E-flat, starting on vi (Cm9) | The peak. Lead in octave 5 with the high Bb5 on "divine", horn counter-melody, clarinet alto, string section, harp, halo above the melody, inverted string pedal left and right, bass in octave 1. Under the top note: hard sync. |
| hn-coda | 15 | 45 | Eb69, Cm9, Abmaj9, Fm9, Dbmaj7#11, C13sus4 | "Night divine" as a three-voice canon at the bar (vibraphone, voice, horn, each an octave lower). Then the piano alone over a Db1 pedal with one bell stroke; the vibraphone's G stays as the fifth of C13sus4, with a second bell stroke on the opening G. |

The modulation is C major -> A minor (deceptive cadence) -> circle of fifths -> C minor -> E-flat major: the climax
is a minor third above the first refrain and is reached through the parallel minor. There is no semitone lift.
The exit is Eb -> Cm -> Ab -> Fm -> Dbmaj7#11 -> C13sus4 (the same pivot into Region 8 as before).

## Transcription and rhythm

Source: the melody MIDI from flutetunes.com (E-flat, 12/8 notated as 4/4 with one dotted-quarter pulse per
beat, "q e" as 0.75 + 0.25), checked against hymnary.org's incipit `33355 66461 55321`; the third note
("O ho-LY") follows the hymnal. The constants `OHN_VERSE` and `OHN_REFRAIN` are unchanged (golden test).

`to68()` maps every 12/8 pulse to 1.5 beats; "quarter + eighth" inside a pulse becomes 1 + 0.5 beats, the exact
2:1 of compound time. The previous `to34()` placed the pulses at 2 + 1 beats, which made the tune lopsided
(review R7 problem 1, top fix 2). Block lengths are unchanged by this (verse 84, refrain 72 beats).

In `knees` the melody is the refrain transposed up a minor third with one change: bars 18-19 take the
traditional optional upper note on "divine" (Bb5 for 4.5 beats instead of G5).

## What each SID does

| SID | Recital (intro, verse, refrain) | Fugato | Climax (`knees`) | Coda |
| --- | --- | --- | --- | --- |
| 1 (L) | piano left hand (`keysL3`, instrument `ep`) | halo arpeggio from bar 10 | halo arpeggio above the melody (`keysL1`), left string desk on the inverted pedal (`keysL3`), echo of the lead (`keysL2`) | piano left hand |
| 2 (L) | ring bell (`bellL`) with its silent modulator (`pluckL1`); clarinet descant (`wind`) | clarinet: subject 1, countersubject | clarinet alto; under the top note the same voice becomes the hard-synced sawtooth, `bellL` is its silent master | ring bell |
| 3 (L) | the singer (`lead2`) | voice: subject 3 | harp left hand (`pluckL2`) | voice in the canon |
| 4 (C) | double bass (`bass`, `r07_cbass`) from verse bar 19 | bass: subject 4, then the G pedal | lead (`lead`) and double bass | Db1 pedal |
| 5 (R) | piano right hand (`keysR1`) | halo arpeggio | halo arpeggio, right string desk, second echo of the lead | piano right hand |
| 6 (R) | snow motif (`bellR`); horn (`brass`) from verse bar 24 | horn: subject 2 | horn counter-melody; harp right hand (`pluckR1`) | horn in the canon |
| 7 (R) | silent | silent | silent | vibraphone: first canon voice, then the pivot note G |
| 8 (C) | strings pp from verse bar 24 and refrain bar 8 | strings return over the G pedal | string section (`r07_strings`, sawtooth) with a resonant filter swell to the top note | strings fade |
| 9 (socket) | detuned doubling of SID 8 | same | width of the string section | same |
| 10 (socket) | echo of the singer (`echo`) | echo of the voice entry | `atmos` shadows the lead's F5 and Bb5 | echo of the voice |

Everything essential is on SIDs 1-8. SID 7 is deliberately silent until the coda, so the vibraphone is a new
colour after the climax.

## Review findings

Region 7 section of the review:

- "Not the peak" (level, register, audibility, timbre, harmony, semitone lift): fixed. See "Results" for the
  level. Register: melody in octave 5 with Bb5 on top; the arpeggios are above it (Bb5-Bb6) and the strings
  below (Eb3-Bb4). Timbre: the first refrain is the voice, the climax is the lead. Harmony: the refrain starts
  on vi again and the climax has C9, F9/A, Eb/Bb (six-four), Bb9 -> Cm9 (deceptive), Abm69 (iv minor),
  Bb9 -> Bb7b9 -> Ebadd9. The lift is a minor third reached through C minor; "thrill" is removed.
- Problem 1 (12/8 conversion): fixed (`to68`).
- Problem 2 (no recital): fixed. Verse bars 0-10 are voice and piano only; strings, arpeggios, guitars are silent
  for the first 72 beats of the verse and the bass for the first 57.
- Problems 3 and 6 (guide-tone counter-lines): fixed. `guide()` is deleted. Every counter-line is written:
  clarinet descant and horn in the verse, the fugato, horn and clarinet in the climax.
- Problem 4 (refrain 1 the quietest block, nothing to grow from): the first refrain stays quiet by intent, but
  the region now grows from two voices, so the range is real (see "Results").
- Problem 5 (unison lead + brass, octave doubling): fixed. No melody doubling in the climax apart from the
  ping-pong echoes and the optional `atmos` shadow on SID 10.
- Fix 7 (coda): the SNOW in F is removed (Region 8 opens with it); Db pedal in octave 1.

Top fixes: 1 and 2 done. 5 (real counterpoint): fugato and canon. 7 (one statement per dress): the refrain is
heard twice in different instrument, register, key, harmony and texture; the verse once. 8 (clear octave 4):
done as above. 9 (seams): one snow motif at the entry (Region 6 no longer ends with it), none at the exit.
10 (harmony and cadences): B7b9 and Bb7b9, deceptive and six-four cadences; no Jingle Bells head.

Section 11 (showcase): ring-modulated bell (intro, coda); hard sync under the top note; resonant low-pass
swell on the strings. Section 12: the bed rests for the whole recital and for fugato bars 0-7.

Rejected or changed:

- Review fix 1 suggested the clarinet taking the tune at "Long lay the world". Rejected: a recital has one
  singer; the clarinet adds a descant instead, and the timbre change is saved for the climax.
- Review fix 4 suggested the sync on `lead` with `kick` as master. `kick` is a drum-kit voice and cannot play
  pitched notes without editing the shared kit. The sync is on `wind` (slave) with `bellL` (master), both on
  SID 2, where the SID 2 low-pass also softens it. The lead stays a clean pulse.
- Review section 12 suggested re-setting `S.voice_opts` for SID 9. Rejected: voice options are global for the
  cycle and would change the other regions.
- D-flat for the climax (ROADMAP "C to Db") is replaced by E-flat. The entry key (C) and the exit pivot
  (Dbmaj7#11 -> C13sus4) are unchanged.

## Decisions and local toolkit

- `piano()`: Adam's 12/8 broken chords as two hands (bass and tenor notes on the pulses, two chord notes after
  each pulse). The same figure returns on two guitars as the harp of the climax.
- The piano's left hand is on `keysL3` (voice 3), not `keysL1`: with written notes on voice 1 the SIDWave player
  produced wrong pitches and onsets in several render windows (the renderer's score check rejected them).
- `J()` joins three-beat bars and checks each one; `reinst()` changes the instrument of generated pad lines.
- Instruments: `r07_cbass`, `r07_ringbell`, `r07_carrier`, `r07_sync`, `r07_strings`.

## Known weaknesses

- Not heard (Claude cannot hear). The ring bell ratio (modulator 17 semitones above the bell) and the sync
  sweep (nine steps from Eb5 to F6 with portamento) are chosen by reasoning, not by ear.
- The fugato subject is four notes; it is an imitative sequence with a countersubject, not a full fugue.
- The top note is Bb5, which is the highest melody note of Regions 6 and 7; whether it is the highest of the
  cycle depends on the other regions.

## Revision 5: the timbre fix (2026-12-06)

The user called this region the favourite in style and composition, but heard a roughness "like quickly drizzling
rain drops on a metal foil" on the aria's lower and middle notes (27:45 and 28:35 in the 1.0.0 video). A stream
that plays the aria alone on the C64U and in the reSIDfp emulation matched within 1 dB on every note, on UltiSID and
on the ARMSID sockets (`tools/sid_lab.py`, `tools/lab_compare.py`, `docs/reviews/timbre-lab.md`). The cause is in
the mix: the aria's vibrato moves each harmonic by +-1 % past steady partials at the same pitch, from the harp
arpeggio (same SID, same octave range G3-C5) and from the aria's own echoes (detuned by -4 and +4 cents, vibrato
out of phase). `tools/beating_check.py` reports near-unison voice pairs in a stream.

Changes:

- No echoes on the aria in any block. The automatic echo voices were removed from `music/kit.py`.
- The harp plays below the aria (C3-G4). The room fifth sits two octaves lower. The halo arpeggios sit an octave
  above the tune.
- The aria's vibrato is narrower (depth 0.12).
- SID 9's unison detune is 3 cents (kit-wide).

Current form (module docstring): C major (aria over a broken-chord accompaniment, filter closing every bar), then A-flat,
then D-flat. A-flat turns into its own dominant over sixteen bars.

| Block | Bars (6/8, three beats each) | What happens |
| --- | --- | --- |
| hn-intro | 4 | The harp accompaniment alone (I, IV/1, I, iv/1) with the room fifths. |
| hn-verse1 | 28 | Verse 1: the aria on one SID over the broken-chord accompaniment. |
| hn-refrain1 | 24 | "Fall on your knees": sixteenth-note arpeggio, quiet centre choir; vi-iii with a 4-3 suspension. |
| hn-verse2 | 28 | A cappella in A-flat. Three choirs (left SIDs 2-3, right SIDs 6-7, centre SID 8) pass the tune, answer each other and enter in canon over an organ pedal. |
| hn-refrain2 | 24 | D-flat, everything, 32- and 16-foot pedal ranks. All voices stop and one triangle sings "born" alone, then the full ensemble returns on IV, iv(add6), I6/4 over a dominant pedal. |
| hn-coda | 6 | Choirs fade in canon. D-flat to C7b9 (V of F, Region 8). |

All blocks are 44 frames per beat (68 BPM). The region is 342 beats, 300.2 s (5:00).
