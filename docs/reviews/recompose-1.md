# Recomposition review 1 (2026-12-05)

Summary: all ten regions are recomposed on the new region-owned vocabulary. Each region now has its own style,
instrument set, tempo, metre and featured SID technique; Regions 7 and 9 carry the deep pedal and the massed,
interacting choir. The review found two tempo-and-metre collisions in the distinctness matrix (medium), two places
where a region repeats itself (medium), a player limitation that the Region 4 arpeggios ran into (fixed before this
review), and several low-severity points. The medium findings are reworked in the same change set; the low ones
are listed as open. Render: see "Render verification" below.

Method: each region was read in its score (music/regions/rNN_*.py), checked with tools/region_metrics.py against
the old baseline (build/old/metrics.json), with the harmony-clash count (limit 32 per region) and with a compile of
every two-section window. Severity: high = breaks the brief or the user's requirements; medium = audible weakness
the brief asks to avoid; low = taste or polish.

## Distinctness matrix check

| Column | Result |
| --- | --- |
| Style | Ten different styles (nocturne, passacaglia, consort canon, clockwork hocket, phasing bells, drone procession, aria-to-choir, chorale and prolation canon, organ hymn and lullaby, pedal-point lullaby). Pass. |
| Featured SID technique | Morphing 3-frame arps (1), resonant gliding bourdon (2), PWM viols without arps (3), single-gate sixteenth arps and drum programs on melodic voices (4), ring bells and arp acceleration to a 1-frame timbre (5), hard-sync fiddle with a pitch-sweep wavetable (6), 12/8 single-gate harp arp and a 32-foot pedal under an 8-SID choir (7), breath, PWM and band-pass swells only (8), organ ranks and 1-frame mixtures (9), ring music box over a sub pedal (10). Pass. |
| Instrument set | Every instrument is defined in its region (`rNN_*`); no definition is shared. Ring-modulated triangles appear in 1, 4 (one far bell), 5 and 10, with different envelopes, strikes and modulator intervals. Pass, low note: the ring bell family is the cycle's recurring colour and is used deliberately as the bell motif. |
| Tempo / metre | **Finding (medium):** Region 2's Tannenbaum (3/4 at 44 frames per beat) had the same tempo and metre as Region 10 (3/4 at 44), and Region 9's lullaby (3/4 at 40) the same as Region 3 (3/4 at 40). Reworked: Region 2's 3/4 section now runs at 48 frames per beat (62.7 BPM) and Region 9's lullaby at 56 (53.7 BPM). No two regions now share a tempo-metre pair. |
| Texture | Sparse two SIDs (1), three-part counterpoint over a ground (2), two to five linear voices (3), pointillist (4), high and wide (5), dark and low (6), one SID to all ten (7), motionless four-part (8), massive then two lines (9), thin (10). Pass. |
| Key / mode | Db Lydian, Ab Mixolydian, F and D Dorian, Bb through all twelve roots, G Aeolian to Bb, C Aeolian to Eb, C-Ab-Db, F, Ab with Fb, Db. Pass. |

Deep organ and massed voices: Region 9 has 32- and 16-foot pedal ranks (Ab0, about 26 Hz, on a triangle; a
low-passed square at 16 feet), manual ranks stacked on SIDs 8, 1 and 5 and a one-frame mixture; its congregation
sings in two choirs left and right with antiphony, a canon and crossed parts. Region 7's choir spans all eight
UltiSIDs with canon, call and response and voice crossing over a 32-foot pedal that arrives for the climax.
Region 6 has the deepest moving bass (God Rest Ye in the bass at C1 to C3). Pass.

## Per region

| Region | Finding | Severity | Action |
| --- | --- | --- | --- |
| 1 Embers | Thinner than before by design (mean 5.0 voices against 7.9); 17 distinct chords. The cantus firmus is audible only as long notes, so the region depends on the glass arps' voice leading. | low | open |
| 1 Embers | The cantus echoes (SIDs 1 and 5) had no filter of their own; a low pulse pedal now sets that filter. | low | fixed |
| 2 Hearth | The second Tannenbaum repeated the first tune verbatim with one added viol. | medium | reworked: the viol takes the tune an octave down, the recorder plays a descant |
| 2 Hearth | Tannenbaum tempo-metre collision with Region 10 (see the matrix). | medium | reworked |
| 3 Noel | Four statements of The First Noel; repeated-bar share 0.19, the highest of the cycle. | medium | reworked: the Dorian canon's middle voice is now a canon by augmentation (half speed), share 0.16 |
| 3 Noel | The D Dorian canon produces B-C semitones (Renaissance passing dissonance). | low | open, 11 clashes in the region |
| 4 Window | The window renderer could not verify an arpeggio that starts on the last beat of a section and is tied into the next (the trace with the following section faults in the player). | medium | fixed: Region 4's arpeggios re-strike at every section boundary, in keeping with the clockwork style |
| 4 Window | Mean 3.5 voices: the hocket is deliberately pointillist, but the outro may sound sparse. | low | open |
| 5 Bells | The phase-I drone moves G-F-C-G instead of the planned stepwise descent: only C, F and G sit a semitone away from none of the three bell copies. | low | accepted, documented |
| 5 Bells | Leontovych's climax (E-flat) still meets the bells' D in a few places (5 clashes). | low | open |
| 6 Wassail | Verse 1 bars 1-8 are only drone, fiddle and frame drum: intended as the procession's bare opening. | low | open |
| 7 Holy Night | 24 chord changes per minute (slowest harmony rate with Region 1): the aria's 6/8 pace. Distinct chords 45 (old 55). | low | open |
| 7 Holy Night | Two whole-render discrepancies in the exemplar render: an echo dropped a half-beat repeated note, and the last lead2 note ran into the loop. | medium | fixed (repeated notes evened; lead2 ends a beat early) |
| 8 Gloria | 28 clashes (limit 32): the suspension chains make seconds by design. | low | open |
| 9 Faithful | The verse canon (left choir) made 31 clashes against the organ manual. | medium | fixed: the manual is voiced around the tune and the canon covers "come and behold him" only (27 clashes) |
| 9 Faithful | Lullaby tempo-metre collision with Region 3. | medium | reworked |
| 10 Return | 18 distinct chords, 25.8 changes per minute: a pedal region by design. | low | open |
| all | Wavetable breaths up to 36 semitones above a note left the SID's frequency range on the highest notes (Regions 2 and 9); found by compiling every window. | high | fixed (breaths at +24) |

## Render verification

The full-cycle render of this state (390 sections, about 2664 s) failed at window 65: Region 4, `w-ladder-1`, frames
47480-47800. Two earlier full renders had failed in Region 2 (a breath pitch above the PAL range) and at a Region 4
arpeggio tied across a section edge; both were fixed before this render. In this render 46 windows needed at least
one retry (159 retries in total) before window 65 failed.

The failure is in the SIDWave player, not in the score: in some window contexts the player shifts, drops or
mistunes notes of pluckL1 and keysL1 in the ladder, or runs away (trace timeout). Which voice is hit depends on the
data layout, so changes to the arpeggios, a plain hard restart on the plinks and 3-bar ladder sections each moved
the failure to another voice. A voice-by-voice ablation on an 8-section loop (`w-augment-3` to `w-ladder-5`) showed
that the windows verify when padL1 does not play in the ladder.

Changes to the ladder (severity high, fixed): padL1 is silent in this block; keysL1 plays a guide-tone counter-line
instead of a second arpeggio (keysR1 keeps its arpeggio); the ladder is cut into 3-bar sections; the wood-block roll
starts after an eighth rest. Region 4 rendered alone afterwards verifies: windowsVerified true, 0 discrepancies,
11 windows needed retries (48 retries). Harmony clashes in Region 4: 5 (limit 32). The full-cycle render of the
reworked state is reported in recompose-2.md.
