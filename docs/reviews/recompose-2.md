# Recomposition review 2 (2026-12-05)

Summary: the second review covers the state after the first rework and the second consultation
(`docs/reviews/recompose-consult-2.md`). Nine of the consultant's ten items are followed in full or in part.
Item 9 (more density in Region 4's ladder) is rejected, because the voices it would add are the ones that made
the SIDWave player fail there; the quint rank of item 5 is rejected for the same reason and because Region 9 is
at 27 of 32 allowed clashes. The full-cycle renders exposed player or oracle problems in Regions 5, 7, 8, 9 and
10, all fixed in the score or in the oracle. The final render verifies (0 unallowed discrepancies, 0 harsh note
starts). Open: Region 4's ladder and Region 9's manual are thinner than planned because of the player
workarounds; Region 9's pedal does not walk in the refrain; Regions 2 and 9 share 3/4 at 48 frames per beat.

Method: as in review 1 (score reading, tools/region_metrics.py against build/old/metrics.json, clash count,
compile of every two-section window), plus a render of every region on its own before the full-cycle render.

## Second consultation: decisions

| # | Item | Decision |
| --- | --- | --- |
| 1 | Region 9's lullaby, Region 10 and Region 1 make about nine slow, thin minutes across the seam. | Followed. Away in a Manger is now an organ trio (8-foot flute tune, 4-foot flute counter-line, walking 16-foot pedal at two notes to the bar) at 62.5 BPM instead of 53.7; the lead vibrato and the dyads are gone, and the organ stays to the end of Region 9. The region is 19 s shorter. |
| 2 | Regions 10 and 1 share the ring bell and the low-pass sub. | Followed for the bell: Region 10's music box is now a comb, a hard-synced pulse pluck (one noise frame, then a pulse synced to a silent master at the played pitch, its own oscillator a twelfth above, width opening from 12 to 50 %). Ring modulation stays in Regions 1 and 5. The sub pedal stays a low-passed triangle in both regions: in Region 10 it is the D-flat 1 pedal of verse 1 only, and verse 2 now has its own resonant pulse bass (item 4). |
| 3 | Region 10's second verse repeats the first. | Followed. The comb plays Silent Night an octave up in broken thirds (eighths: note, diatonic third below, note); the singer sings a new descant (F5-D-flat 6, on wind without echoes) instead of the tune; the falling bass is reharmonised as Db, Db, Db/C, Bbm, Ab sus4, Ab13, Gbmaj7#11, Db/F, Ebm, Db. The comb uses separate notes, not a single-gate arpeggio, so that each tooth is struck. |
| 4 | Region 10 has no filter or pulse event. | Followed. The walking bass of verse 2 is a pulse through a resonant low-pass (resonance 12) on SID 4, opened by the section curve from 0 to 600 over 20 bars and closed over the last four before `r-box`. |
| 5 | Region 9's 26 Hz pedal is felt on few systems; add a resultant quint rank and a walking pedal in the refrain. | Partly followed: the pedal walks in the organ trio (item 1). Rejected for the refrain: a quint rank adds two voices to the block where the player already failed (see below), and Region 9 is at 27 of 32 clashes; a walking pedal under the refrain's moving choirs adds passing dissonance against both choirs. |
| 6 | Regions 7 and 9 use the same choir idea. | Partly followed: Region 9's congregation now sings without vibrato (plain voices against Region 7's vibrato singers). The rewrite into octaves and sixths is not done; the antiphony and the crossing at F-flat stay. |
| 7 | Region 1's arpeggios never change rate. | Followed. In `e-cantus` the right arpeggio runs at 4, 4, 5, 5, 6, 6, 6, 5 frames per step over the long F and widens to four tones at Cbmaj7#11; the cantus narrows from 50 to 25 % width over each held note. |
| 8 | Region 1's `e-answer` throws the recognition away. | Followed. The bell first plays two notes, then three, and the whole Jingle Bells head only at bar 7; the breathy voice answers it in canon a fifth below, two beats later (Deck's tail moves to bar 4); the chord under the second entry starts on Gbm(maj7). |
| 9 | Region 4's ladder lost padL1 and the second arpeggio. | Rejected for this pass. Both were removed because the player faulted in the ladder's windows; adding socket SIDs or more pluck voices there brings back the same risk, and every attempt costs a region render. The circle of fifths keeps one harmonic speed. |
| 10 | Regions 3 and 8 are both arp-free slow-PWM polyphony. | Followed in part: the sackbut already has a per-note filter envelope; the stretto's unison landing is now two pulses whose widths sweep across each other (12 to 50 % and back) while their vibratos beat. |

## Distinctness matrix check

| Column | Result |
| --- | --- |
| Style | Unchanged from review 1 except Region 9's second part (organ trio instead of lullaby duet) and Region 10 (comb and descant instead of a second sung verse). Ten styles. Pass. |
| Featured SID technique | Region 10's technique is now hard sync (comb) and a resonant opening low-pass, no longer ring modulation; Region 6 also uses hard sync, but on a sawtooth fiddle with a pitch-sweep wavetable against Region 10's noise-struck pulse comb. Ring modulation: Regions 1, 4 (one far bell) and 5. Pass. |
| Instrument set | No instrument definition is shared; Region 10's bell recipe no longer matches Region 1's. Pass. |
| Tempo / metre | Region 9's trio is 3/4 at 48 frames per beat (62.5 BPM); Region 1 runs at 48 in 4/4, Region 2's Tannenbaum at 48 in 3/4 at 62.7 BPM. **Finding (low):** Region 2's 3/4 section and Region 9's trio now share the tempo-metre pair. They are five regions apart, and the textures (recorder and viol consort against an organ trio) differ. Open. |
| Texture | Region 9's second part is now three organ lines instead of a melody with dyads; Region 10's second verse has five lines (comb, descant, two choir voices, bass) instead of the same melody again. Pass. |
| Key / mode | Unchanged. Pass. |

## Per region

| Region | Finding | Severity | Action |
| --- | --- | --- | --- |
| 1 Embers | Items 7 and 8 (rates, cantus colour, the answer withheld). 2 clashes. | medium | reworked |
| 2 Hearth | Shares 3/4 at 48 frames per beat with Region 9's trio (see the matrix). | low | open |
| 3 Noel | Unison landing pulse widths (item 10). | low | reworked |
| 4 Window | The ladder texture is thinner (one arpeggio, a guide-tone line on keysL1, no pad) because of the player fault described in review 1. | medium | accepted, open |
| 5 Bells | The slow section's band-pass shimmer moved from padL1 to keysL1; on padL1 the player mistuned keysL2 in the render windows. The glockenspiel's final B-flat ends three beats early so that its echoes do not run into `b-exit`. | high (render) | fixed |
| 6 Wassail | No new finding. | | |
| 7 Holy Night | lead2's repeated notes in refrain 2 (made equal for the 22-frame echo) were 33 frames long, the SID 10 echo's delay, and that echo dropped one: lead2 now ties its repeats. | high (render) | fixed |
| 8 Gloria | The render oracle reported 15652 routing problems on SID 8: it did not read looping filter tables (`{"steps": [...], "loop": n}`), so the band-pass of `r08_choir` was not an expected filter mode. Fixed in tools/render_fidelity.py with a test; Region 8 verifies with 0 discrepancies and 0 routing problems. | high (oracle) | fixed |
| 9 Faithful | The player mistimed and mistuned keysL1 in the verse and refrain windows while the diapason played on padL1-3 (with their unison partners); a voice-by-voice ablation on an 8-section loop showed that the windows verify without them. The diapason now plays on lead2, keysR3 and vib (SIDs 3, 5 and 7) as a square with a slow width breath, without the socket-SID unison. Items 1, 5 (part) and 6 (part). | high (render) | fixed; the manual is less massive than planned |
| 10 Return | Items 2, 3 and 4. 5 clashes. | medium | reworked |
| 10 Return | Region 10 verified on its own, but the full-cycle render failed in `r-silent2` (window 171): the lead's left echo (keysL2) played wrong pitches while the lead sang the descant, with the choir on padL1-2. The descant now plays on wind (SID 2, no echo) and the choir on keysR1 and brass (SIDs 5 and 6). | high (render) | fixed |

## Render verification

Every region was first rendered on its own; then the full cycle (387 sections, 134972 frames, 44.9 minutes) was
rendered with `tools/render_stream.mjs build/master.yaml -o build/cycle.reu --window-bars 4 --pre-bars 2
--post-bars 2` and the voice delays in build/voice-delay.txt. Result (build/cycle-stats.json): windowsVerified
true, 42 windows needed retries (183 retries in total), 0 unallowed discrepancies (1 allowlisted: a gate held
in a rest on a sustain-0 instrument), 0 routing problems. `tools/check_attacks.py` reports 0 harsh note starts.

Three full renders after the first review failed before this one, each on a problem the region renders did not
show: Region 5's slow section (shimmer on padL1), Region 10's second verse (lead echoes, choir on padL1-2), and
the whole-render gate (Region 8's melisma entry two frames early at a splice; a held band-pass on SID 5 at the
start of Region 6 that the oracle did not expect). The last item was an oracle limitation: a filter keeps its
previous mode until the owner's first note in a section; tools/render_fidelity.py now models that, with a test.

Common cause of the player faults: the SIDWave player fails in some window contexts when padL1-3 (the voices
that carry the unison partners padR1-3) play arpeggios or held chords in dense blocks, and when a lead with echo
followers plays in such blocks. The score now avoids these combinations (VOCABULARY.md, "SIDWave player
constraints"). The fault is not reported upstream from this task (the SIDWave repository is out of scope); a
minimal reproduction is still to be made.
