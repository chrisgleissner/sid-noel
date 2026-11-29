# Render fidelity review: build/cycle.reu against build/cycle.yaml

Date 2026-11-29. Host only; no hardware was touched. Inputs: `build/cycle.reu` (134816 frames, 2689.6 s, 7062803 stream bytes),
`build/cycle.yaml`, `build/cycle-stats.json`, `build/voice-delay.txt`, `build/logs/render-cycle.log`.

## Summary

The stream does not play exactly what the score says. The result is good for most of the cycle and wrong in 22 short
clusters, almost all on five voices of the left-hand side of the essential eight SIDs.

- Compared: 21871 expected notes on 26 scored or follower voices, plus every gate, pitch, waveform and attack/decay value of the
  other voices. Voices 6-16 and 18-30 (apart from the optional-SID finding below) matched the score in all checks except one
  instrument-envelope mismatch on voice 6 (24:36.50) and one on voice 17 at frame 0 (see table). The 30 voices were checked frame by frame, not by sampling.
- 238 discrepancy records fall into 22 clusters (table below, full list in `render-fidelity-discrepancies.csv`).
  Voices affected: 1 (keysL1), 2 (keysL2, an echo of voice 12), 3 (keysL3), 4 (pluckL1), 5 (bellL), plus single events on 6 and 17.
  Kinds: 80 wrong-pitch, 63 onset timing, 35 gate dropouts, 15 gates held through rests, 13 envelope (AD/SR) mismatches, 12 wrong waveform,
  9 extra gates, 9 missing notes, 2 gaps of one or more beats where the gate is off inside a note.
- Cause of the clusters. Only 6 of the 238 records are within 6 frames of a window splice, so the splice logic itself is not the
  problem. The defects sit inside particular rendered windows. For 17 of the 18 clusters where a standalone SIDWave trace of the same
  region with three entries of context on each side could be run, that trace matches the score (0 bad frames) while the stream has between
  1 and 1145 bad frames in the same place (column "stream / standalone"). The 18th (cluster 21) is the end of the timeline, where the standalone trace has no loop wrap. The same SIDWave compiler and player therefore produce the
  right notes when the window is composed differently, so the defect depends on the window composition (pre-roll and post-roll
  entries), not on the score. Windows whose clusters could not be checked this way are the ones whose wider trace faults (timeout or
  illegal opcode), which is the same player instability that the render log reports for 9 windows. Example, voice 1 at 03:29
  (frame 10472, window 14): the score has chord Bb (58,63,65,68) then Db (61,63,65,68) then Bb; the stream plays C (60,63,65,70) from the
  next section 86 frames early. A trace of entries 28-30 alone, and of 28-31, plays the chords correctly; entries 27-30 (the window as rendered)
  do not.
- The ten-SID routing is correct for SIDs 1-8 and 10 voices of SID 9 per the table in "Routing". The filter and volume registers of the
  two optional socket SIDs are not at their configured values (finding S1): this comes from the SIDWave player itself.
- Window splices: all 166 splices have a register-state difference between the two traces (1 to 26 registers, none are exact); they are
  small phase differences in pulse width and filter tables, release tails of silent voices, and seven gate-bit differences (listed below).
  Only the gate differences are audible; no splice by itself produced a wrong note outside the clusters.
- Loop wrap: the wrap is well formed (`$FE` after the last frame, frame 0 is a keyframe that writes all 250 registers). The pads on voices
  22-27 are sounding at the last frame and are released by the keyframe, which is a release of a sustained pad at the loop point, not a click:
  the pitch is the same at both ends within 0.02 semitone. No other voice changes state across the wrap, apart from voice 17 (extra gate for
  one frame at frame 0, harmless, bell with sustain 0).
- Percussion voices 8, 11, 20 and the spare voice 30 are silent in the stream and in the score (the score has no drum notes at all: their
  only pattern is a rest). Nothing is written beyond SID 10.
- `sidplayfp` is installed but cannot play ten SIDs, and a three-SID cut of one region would not exercise the failing windows (they involve
  voices on SIDs 1-2), so no listen-proxy was built. `tools/preview.py` (reSIDfp, ten chips) remains the listening reference. Note that
  the preview should be rendered from the stream, not from the YAML, to hear these defects.

## Discrepancies

"Window" is the SIDWave render window that owns the frame (from the splice list in `build/cycle-stats.json`). "Stream / standalone"
is the number of bad frames (gate against score, or pitch outside 0.6 semitone of the score) within 60 frames of the cluster, measured in
the stream and in a standalone SIDWave trace of the section with three entries of context on each side. A standalone value of 0 means the
player reproduces the score for that region when the window is composed that way. Voices with a voice delay (2:1, 3:2, 6:1, 9:2, 12:1, 13:1,
14:2, ...) were compared at their delayed time; an onset counts as a timing error when it is not exactly at the scored frame plus that delay
(the stream matches the delay exactly on all 21000 other notes).

| # | Time | Voice (role) | Region / section | SIDWave window | Findings | Stream bad frames / standalone 7-entry trace |
|---|---|---|---|---|---|---|
| 1 | 00:00.00-00:00.02 | 17 (bellR) | R1 Embers / intro-0 | 0 | 1 extra-gate | 1 / 0 |
| 2 | 00:03.37-00:14.05 | 5 (bellL) | R1 Embers / intro-0 | 0 | 4 dropout, 1 extra-gate, 3 missing-note, 1 silent-in-note, 3 stuck-on, 3 timing, 4 wrong-pitch, 4 wrong-waveform | 438 / 0 |
| 3 | 02:32.58-02:47.44 | 4 (pluckL1) | R2 Hearth / r02-intro-1 | 11 | 1 stuck-on | 745 / 0 |
| 4 | 02:55.64-03:00.85 | 1 (keysL1) | R2 Hearth / wenceslas-3 | 12 | 3 timing, 1 wrong-pitch | 76 / 0 |
| 5 | 03:14.00-03:31.01 | 4 (pluckL1) | R2 Hearth / wenceslas-5 | 14 | 1 stuck-on | 853 / 0 |
| 6 | 03:21.90-03:30.60 | 1 (keysL1) | R2 Hearth / wenceslas-6 | 14 | 2 timing, 1 wrong-adsr, 10 wrong-pitch | 60 / 0 |
| 7 | 04:41.78-04:43.57 | 1 (keysL1) | R2 Hearth / hearth-interlude-2 | 18 | 2 timing | 0 / 0 |
| 8 | 07:18.19-07:20.66 | 5 (bellL) | R2 Hearth / hearth-coda-5 | 28 | 1 wrong-pitch | 120 / 0 |
| 9 | 07:33.87-07:39.18 | 3 (keysL3) | R3 Noel / r03-intro-1 | 29 | 3 timing | 0 / 0 |
| 10 | 07:36.46-07:40.55 | 1 (keysL1) | R3 Noel / r03-intro-1 | 29 | 2 timing, 16 wrong-pitch | 75 / 0 |
| 11 | 10:18.90-10:21.49 | 3 (keysL3) | R3 Noel / noel2-0 | 39 | 1 wrong-adsr, 1 wrong-pitch, 1 wrong-waveform | trace of context faulted (timeout/illegal opcode) |
| 12 | 10:21.05-10:26.34 | 5 (bellL) | R3 Noel / noel2-0 | 39 | 8 wrong-adsr, 7 wrong-pitch, 7 wrong-waveform | trace of context faulted (timeout/illegal opcode) |
| 13 | 12:40.03-13:02.87 | 4 (pluckL1) | R4 Window / w-intro-2 | 48 | 1 stuck-on | 1145 / 0 |
| 14 | 17:30.90-17:54.30 | 4 (pluckL1) | R5 Bells / b-intro-1 | 66 | 19 dropout, 1 extra-gate, 6 missing-note, 1 silent-in-note, 2 stuck-on, 25 timing | 347 / 0 |
| 15 | 17:49.18-17:51.85 | 1 (keysL1) | R5 Bells / bells1-1 | 66 | 2 timing | trace of context faulted (timeout/illegal opcode) |
| 16 | 24:15.53-24:35.74 | 3 (keysL3) | R6 Wassail / ships-6 | 92 | 4 dropout, 4 stuck-on, 4 timing, 13 wrong-pitch | 876 / 0 |
| 17 | 24:18.93-24:35.58 | 1 (keysL1) | R6 Wassail / ships-7 | 92 | 6 dropout, 8 timing, 25 wrong-pitch | 106 / 0 |
| 18 | 24:36.50-24:36.52 | 6 (wind) | R6 Wassail / tidings-1 | 93 | 1 wrong-adsr | trace of context faulted (timeout/illegal opcode) |
| 19 | 25:09.84-25:09.86 | 1 (keysL1) | R6 Wassail / rest-ye2-1 | 95 | 1 wrong-adsr | 0 / 0 |
| 20 | 37:01.75-37:02.64 | 5 (bellL) | R9 Faithful / r09-intro-0 | 137 | 1 timing, 1 wrong-adsr | 0 / 0 |
| 21 | 44:21.89-44:22.89 | 2 (keysL2) | R10 Return / outro-0 | 165 | 1 stuck-on, 1 wrong-pitch | 110 / 64 |
| 22 | 44:25.04-44:43.20 | 5 (bellL) | R10 Return / outro-0 | 165 | 2 dropout, 6 extra-gate, 2 stuck-on, 8 timing, 1 wrong-pitch | 263 / 0 |

Notes on the table.

- Clusters 3, 5 and 13 (voice 4, gate held 745, 853 and 1145 frames in rests): the instrument is `nylon` with sustain 0, so the held gate is
  inaudible. It is still a stuck gate: the voice is not released, and the next note on that voice depends on the hard restart to retrigger.
  Cluster 14 (voice 4, 17:30-17:54) is audible: 19 dropouts, 6 missing notes and 25 onsets 2 to 8 frames off.
- Clusters 2 and 12 (voice 5, bell): notes with waveform code 0 and pitch about MIDI 13 (frequency register near 18) for up to 64 frames, then 183
  frames of silence and three missing notes. Audible: the bell line of the first bars is missing for about 12 seconds.
- Clusters 4, 6, 10, 16, 17 (voices 1 and 3, arpeggiated keys): the arpeggio plays the tones of a neighbouring chord for one to three
  chord changes. Audible as a wrong chord; the harmony of the pads and bass is unaffected.
- Clusters 7, 9, 15, 19, 20 and 18: one to three onsets two or four frames off, or a single envelope-nibble mismatch. Minor.
- Cluster 21 (voice 2, echo of voice 12, 44:21): the echo of the last lead note of the cycle is cut by the end of the timeline in the
  standalone trace as well; in the stream it sounds 45 frames longer than the score. Minor.
- Clusters 11, 15, 18 could not be cross-checked: the three-entry context trace hit the player timeout or an illegal opcode.

### Window splices (166)

From `build/cycle-stats.json` (the register list per splice is truncated to 16 entries; 21 splices have more). Classes of the listed register
differences: ADSR/sustain registers of silent voices 493, frequency registers 357, pulse width 190, filter and volume registers 669 (409 of them on
SIDs 9 and 10), gate/waveform 10. Gate-bit differences at: frame 704 (voice 5), 8393, 10577, 39241 (voice 4, gate 1 to 0, sustain 0 plucks), 53849
(voice 4), 73969 (voice 3, gate off), 134009 (voice 5). The stream takes the state of the following window at each splice, so the effect is a step
in pulse width or filter cutoff phase, and the clusters above where a gate or chord differs.

### Loop wrap

`$FE` ends the stream, header frame count 134816 equals the frames decoded. The statistics file lists 40 registers that differ between the
end state and frame 0: voice 5 and voice 10 note registers (silent at the end), pad registers of SID 8 and 9 (same pitch within 0.02
semitone), and filter and volume registers of SIDs 4, 8 and 9. None of them is audible except the pad gate release described in the summary.

## Routing (step 4)

Voice n is SID (n-1)//3 + 1, channel (n-1)%3 + 1, which is the order of the SIDWave layout bases
(`$D400 $D480 $D500 $D580 $D420 $D4A0 $D520 $D5A0 $D440 $D460`) and of `ROLES` in `music/instruments.py`.

- Maximum register index written anywhere in the stream: 249 (SID 10, register 24). No index is 250 or above. Nothing writes beyond SID 10.
- Every role writes to its own SID channel: the decoded gate and pitch events of each voice match the notes of that voice in the score
  (voices 6-16, 18-30 with zero pitch or timing errors, 1-5 and 17 as in the table). Roles with no score notes (percL 8, kick 11, percR 20, spare 30)
  have zero gate events. The follower roles (keysL2 2, keysR2 14, padR1-3 25-27, echo 28) carry their source voice's notes (677, 677, 11
  rises each, 907 rises) at the scored echo delay and unison detune.
- Filter owner SIDs 1, 2, 4, 5, 6, 8: routing bits, volume nibble and filter mode are correct for every gated voice on all frames. SIDs 3 and 7 have
  no filter and stay at volume 15 with mode 0.
- Finding S1 (SIDs 9 and 10, optional sockets): these SIDs are configured without filter (volume 10 and 15). The stream writes
  routing bits, high-pass/band-pass/3-off mode bits and volume values that the score does not configure. SID 9: routing bits take all 8
  values (gated voices routed through the filter on 94002 frames), volume nibble 10, 11, 14 or 15 (82700 frames not 10), mode bits set on 97007
  frames (including 3-OFF, which mutes channel 3 of SID 9 unless it is routed). SID 10: wrong routing for voice 29 on 704 frames, mode bits
  on 2410 frames, between 12:27 and 13:02 and 17:17 and 17:54. The cause is the SIDWave player, not the renderer: a standalone trace of
  entries 0-4 already writes `$D455-$D457` every frame (0, 30, 96) and ramps `$D458` from 17 to 24. The essential SIDs 1-8 are unaffected, so
  the music is complete on the UltiSIDs, but the optional sockets sound different from the score (filtered, level changes).

## Method

1. `tools/decode_stream.py` decodes the REU image (header, `(index, value)` pairs, `$FF`, `$FE`) into a register file per frame (frame f is the
   state after frame f's writes) and per-voice series: gate, frequency converted to fractional MIDI at PAL 985248 Hz, waveform bits, AD, SR, pulse
   width. `python tools/decode_stream.py build/cycle.reu --voice 12` prints gate on/off, waveform and ADSR change events with mm:ss times.
2. `tools/render_fidelity.py` is an independent oracle: it reads the YAML groove text (entries of `length` beats, `len` overrides, `~` ties, `-` rests,
   chord-arpeggio objects, pattern repeat per section, tie continuation across sections, chord tones from the root in octave 3) and does not call SIDWave.
   Its frame total, 134816, equals the stream. Per voice it builds the expected note intervals (shifted by the voice delay; follower voices by the echo
   delay) and checks: gate off inside a note and gate on in a rest (runs of more than 4 frames, or not adjacent to a note boundary; the 2-frame
   hard-restart gap at note boundaries is allowed), onset frame of each non-legato note against the scored frame, pitch within 0.6 semitone of the
   chord tones (skipping the first 8 frames of plain notes for glide and wavetable pitch, 4 for arpeggios), waveform code against the instrument, and
   AD and release nibble at each gate rise. Routing and filter checks use the decoded `r21..r24` of each SID against `sids.overrides`.
3. Cross-check of cause: for each cluster the same oracle was applied to a standalone SIDWave trace (`traceDocument`) of the region with three
   entries of context each side. 17 of 18 runnable cases were clean (table); 4 faulted.
4. Frame sizes: maximum 248 writes in one frame, 3463993 writes in total, no malformed bytes, no bytes after `$FE`.

Limits of the oracle: it does not model sustain-level scaling by `levels` (only attack/decay and release nibbles are compared), pulse width and
filter table values, or vibrato depth (the pitch tolerance of 0.6 semitone hides vibrato and fine detune; the follower detune of a few cents
was not measured). The check is exact for note timing, chord content, gate state and routing. A pass therefore does not prove timbre;
it proves the right notes at the right frames.

## Tools and how to run

- `tools/decode_stream.py` and `tools/render_fidelity.py` (needs numpy and PyYAML; the repository `.venv` has both).
  `.venv/bin/python tools/render_fidelity.py --json out.json` runs the whole comparison in about 35 s and exits non-zero when any discrepancy exists.
- `tests/test_render_fidelity.py` tests the decoder (gate and pitch events, voice-to-SID mapping, malformed index) and the oracle (groove,
  ties, section repeat, chord arpeggio tones) on synthetic data.
- `docs/reviews/render-fidelity-discrepancies.csv` lists all 238 records (time, frame, voice, section, kind, frames, near splice, detail).

## Recommendation

Re-render the windows in clusters 2 to 6, 8, 10 to 14, 16, 17, 21, 22 with a different pre-roll and post-roll (for example three entries each side
as used in the cross-check, falling back when the player faults), then re-run `tools/render_fidelity.py` until it reports no discrepancy.
Decide separately whether the player's filter and volume writes to SIDs 9 and 10 are intended.
