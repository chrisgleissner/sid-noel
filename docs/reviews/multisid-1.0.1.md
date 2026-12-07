# Why ten SIDs sound like one: measurements of release 1.0.1

Date 2026-12-07. Inputs: `build/cycle.reu` and `build/master.yaml` of 1.0.1 (not rebuilt). Tool: `tools/multisid_report.py`
(subcommands `lines`, `idiom`, `filters`, `registers`, `levels`; test `tests/test_multisid_report.py`). Host emulation is reSIDfp,
8580, excerpts only. Labels: **measured** (computed from the stream, score or host render), **inferred** (reasoning from
measurements; nobody listened).

## Summary

Ranked root causes of "it sounds like one SID". Causes 1 to 4 explain the thin sound; causes 5 and 6 explain "MIDI-like".

1. **Score: few independent lines at once (composition).** Measured: per carol the median number of independent lines is
   3.5 (carol medians 2 to 7; 9 of 18 carols have a median of 3 or less). The 90th percentile of the per-carol 90th
   percentiles is 7.6. Of 30 scored voices, median 4 voices sound at once (carol p90 4 to 17; the carol median reaches 10 or more only in
   O Holy Night, 11, and Adeste Fideles, 14). Frame-weighted, 45% of the busy time has 3 or fewer independent lines (T1).
2. **Level balance: one SID carries the mix (score levels plus SID volumes).** Measured: the loudest SID holds a median 50% of
   the mix power (SID 4 in 12 of 18 excerpts: bass, kick and lead voices, volume 15, score levels 10 to 12); the two loudest
   hold a median 74%. The effective number of SIDs (inverse Simpson index of the power shares) has a median of 2.9 and is 1.0
   in Away in a Manger (99% on SID 4). The accompaniment sits on SIDs 1 and 5 at `$18` volume 5 (9.5 dB below volume 15) and
   on SIDs 8 and 9 at volume 10 (T2, T3).
3. **Two of ten SIDs add nothing independent (arrangement and render).** Measured: SID 10 is never gated in the whole cycle;
   SID 9 has no score voices and is gated exactly when SID 8 is (46% of frames each), a 3 cent detuned unison copy, equal
   level (for example -33.0 dB for both in Good King Wenceslas). Eight of the 30 voices have no pattern (keysL2, keysR3,
   padR1 to padR3, echo, atmos, spare). The score fills 22 voices on 8 SIDs, 6.4 voices scheduled on average (T1, T3).
4. **Stereo: pan is per UltiSID, not per SID (mix configuration).** Measured: `native/sidnoel.cfg` pans UltiSID 1 (SIDs 1 to 4)
   Left 3 and UltiSID 2 (SIDs 5 to 8) Right 3. The `pan: Center` overrides of SID 4 and SID 8 in `music/instruments.py` have no
   effect, so the dominant SID 4 is left. With the preview gain model (Left 3 = 1.0 / 0.4, an assumption) the left channel is
   a median 2.9 dB louder (p10 0.3, p90 6.3 dB) and L/R correlation is 0.75; with hard pans it is 0.02, because each carol
   puts its content on one or two SIDs. Inferred: the image is a mono-like source with a tilt to the left, and SIDs 5 and 7 are
   below -40 dB in most excerpts (T1, T2).
5. **Synthesis idiom: static timbres, filter only as a fixed low-pass (instrument design).** Measured: 49% of note events use
   a plain instrument (static waveform plus ADSR, at most a fixed cutoff). No instrument has a looping wavetable (0 of 92).
   Only 10 of 92 instruments have a filter table with more than one step. The only filter mode ever written is low-pass; SIDs
   3, 7, 9 and 10 never filter; SIDs 1, 2, 5 and 6 have a median cutoff register of 1024 (SID 1 section ramps are disabled on purpose, see `music/expr.py`).
   Chord arpeggios exist in 5 of 10 regions and are slow in Region 4 (8 and 16 frames per step); only Regions 2, 6, 7 and 9 use
   1 to 3 frames per step (T3, T4).
6. **Score idiom: hymn harmonisation with imitative orchestration (composition, inferred).** Measured: instruments are named
   after orchestral models (celesta, harp, flute, clarinet, viol, organ ranks); portamento is used in 134 of 15,974 notes
   (R7 only); noise-based percussion is concentrated in Regions 4 and 6 (1,265 of 1,823 noise events); pitch writes are 12 to 109 per
   second per region (286 in R7), far below a 50 Hz per-voice wavetable style (T5). Inferred: block-chord hymns on single
   timbres per line sound like a GM synthesizer arrangement; the thing that makes a C64 tune sound like one (fast
   arpeggio chords on one voice, waveform sequencing, filter sweeps per note, drum programs) is mostly absent.

Not a cause (measured): audibility. Of 1,696 SID-seconds with a sounding voice in the excerpts, 89 (5%) were more than
20 dB under the loudest SID, concentrated in O Holy Night (60 of 234) and Adeste Fideles (17 of 156). Mix level is low
(RMS -19 to -31 dBFS, peak 0.2 to 0.7) but the same for all SIDs, so it does not explain the one-SID impression.

Open items:
- Per-voice (not per-SID) audibility is not measured; the 20 dB test is per SID and second.
- The true C64U gain of `Left 3` and `Right 3` is unknown; a capture of a one-SID test would settle the model (rows with the
  hard-pan bound give the range).
- Legato slurs are not split into notes; they count as one note, so the independent line counts are upper bounds.
- Carol boundaries are section groups (R1 includes the Jingle reprise in the second carol, R3 "Hark" is a 29 s coda, R4
  and R6 groups are approximate); 14 of the 18 level excerpts are 20 s, 4 are 30 s.
- No listening: the MIDI-like finding rests on structure counts. A blind A/B of one carol with and without SID 9 and with
  SID 4 lowered by 6 dB would test causes 2 and 3 cheaply.
- Pairs found by lag candidates only; echoes with several lags are not found (the score has no automatic echoes, so few exist).

## Method

- Stream: all 134,052 frames decoded to a register file per frame; voices need gate, waveform, non-zero SID volume and an
  approximate ADSR envelope of at least 0.1 (-20 dB; exponential decay and release, 48 dB over the table time).
- Lines: per 5 s window and voice pair, voice B copies voice A when their gate patterns overlap (intersection over union at
  least 0.6, 0.5 for echoes) and the pitch classes agree on at least 80% of the shared frames, at lag 0 (unison or octave copy)
  or at a lag of 1 to 64 frames (echo; lag candidates from onset differences). Copies are merged; a "line" is one merged group
  with a sounding voice. Noise voices have pitch class -2 and merge when they are gated together.
- Levels: reSIDfp 8580 per SID, 3 s warm-up from the register file at the window start, RMS per second; stereo from the
  UltiSID pans (Left 3 1.0/0.4, Right 3 0.4/1.0, sockets 0.75/0.75, as in `tools/preview.py`) and a hard-pan bound.
- `tools/preview.py` is stereo and uses the same per-UltiSID pan; the stereo numbers here come from the same gains.
- Stems: `build/stems-1.0.1/` (not committed): `<region>-<carol>-sidNN.wav` mono per SID and `-mix.wav` stereo, 48 kHz,
  each file normalised to peak 0.89, so compare levels with T6, not by ear.

## T1 Score and stream: voices and lines at once (busy frames only)

| R | Carol | gated med/p90 | sounding med/p90 | independent lines med/p90 | SIDs sounding med/p90 | frames with 1 SID | unison/octave/echo pairs |
|---|---|---|---|---|---|---|---|
| 1 | Jingle Bells | 8/11 | 6/8 | 3.0/5 | 2/4 | 21% | 84/32/24 |
| 1 | Deck the Halls (+ Jingle reprise) | 9/10 | 7/9 | 4.0/6 | 3/4 | 15% | 80/0/0 |
| 2 | Good King Wenceslas | 9/9 | 9/9 | 5.0/6 | 4/4 | 0% | 222/84/0 |
| 2 | O Tannenbaum | 9/11 | 8/10 | 5.0/7 | 4/5 | 26% | 98/18/0 |
| 3 | The First Noel | 3/5 | 3/5 | 2.0/5 | 2/4 | 16% | 6/26/0 |
| 3 | Hark! (coda) | 4/4 | 4/4 | 4.0/4 | 3/3 | 1% | 2/0/0 |
| 4 | We Wish You | 4/7 | 3/5 | 3.0/4 | 3/5 | 21% | 12/4/13 |
| 4 | Jolly Old St Nicholas (+ augmentation) | 4/7 | 4/5 | 3.0/4 | 4/5 | 17% | 66/2/0 |
| 5 | Carol of the Bells | 3/10 | 3/10 | 3.0/7 | 3/5 | 18% | 42/4/0 |
| 5 | Ding Dong Merrily | 4/4 | 4/4 | 4.0/4 | 3/3 | 5% | 4/18/0 |
| 6 | God Rest Ye | 4/6 | 4/5 | 4.0/5 | 4/5 | 1% | 0/2/0 |
| 6 | I Saw Three Ships | 3/4 | 2/4 | 2.0/4 | 2/3 | 26% | 0/0/0 |
| 7 | O Holy Night | 10/16 | 11/16 | 7.0/9 | 5/8 | 5% | 292/303/7 |
| 8 | Angels We Have Heard | 10/11 | 7/10 | 4.0/7 | 3/5 | 19% | 262/24/0 |
| 9 | Adeste Fideles | 14/17 | 14/17 | 7.0/9 | 7/9 | 0% | 272/476/0 |
| 9 | Away in a Manger | 4/4 | 4/4 | 3.0/3 | 2/2 | 2% | 6/54/0 |
| 10 | Silent Night | 8/9 | 6/9 | 3.0/6 | 3/4 | 11% | 84/2/0 |
| 10 | Joy to the World (coda) | 3/9 | 3/7 | 3.0/4 | 2/3 | 38% | 6/4/0 |

"gated" counts voices with the gate on; "sounding" adds release tails (envelope at least 0.1); "lines" removes doubles.
Pairs are window-level counts of detected copies (unison, octave, echo).

## T2 Levels, stereo and audibility (host reSIDfp excerpts)

| R | Carol | excerpt | top SID (share) | top two | effective SIDs | SIDs >20 dB down while gated | L-R dB (model) | L/R corr (model / hard pan) |
|---|---|---|---|---|---|---|---|---|
| 1 | Jingle Bells | 11 s, 30 s | SID 4 (61%) | 95% | 2.0 | 0/109 | +5.9 | 0.93 / -0.04 |
| 1 | Deck the Halls (+ Jingle reprise) | 83 s, 20 s | SID 4 (32%) | 60% | 3.7 | 0/92 | +0.7 | 0.77 / 0.27 |
| 2 | Good King Wenceslas | 280 s, 20 s | SID 4 (72%) | 82% | 1.8 | 0/76 | +3.7 | 0.79 / 0.11 |
| 2 | O Tannenbaum | 423 s, 20 s | SID 4 (50%) | 66% | 3.2 | 8/131 | +3.1 | 0.76 / 0.10 |
| 3 | The First Noel | 614 s, 20 s | SID 6 (66%) | 100% | 1.8 | 0/38 | -2.2 | 0.66 / -0.09 |
| 3 | Hark! (coda) | 769 s, 20 s | SID 6 (55%) | 80% | 2.5 | 0/57 | -0.6 | 0.69 / -0.00 |
| 4 | We Wish You | 832 s, 20 s | SID 4 (28%) | 44% | 5.9 | 0/93 | +1.8 | 0.70 / -0.01 |
| 4 | Jolly Old St Nicholas (+ augmentation) | 978 s, 20 s | SID 3 (42%) | 60% | 4.3 | 0/142 | +3.0 | 0.75 / 0.01 |
| 5 | Carol of the Bells | 1107 s, 30 s | SID 4 (34%) | 62% | 4.2 | 0/132 | +1.9 | 0.73 / 0.06 |
| 5 | Ding Dong Merrily | 1264 s, 20 s | SID 4 (36%) | 65% | 3.7 | 0/52 | +2.7 | 0.73 / 0.01 |
| 6 | God Rest Ye | 1417 s, 20 s | SID 4 (48%) | 79% | 3.0 | 1/94 | +1.1 | 0.70 / 0.01 |
| 6 | I Saw Three Ships | 1505 s, 20 s | SID 2 (49%) | 75% | 2.9 | 0/76 | +2.2 | 0.73 / 0.01 |
| 7 | O Holy Night | 1873 s, 30 s | SID 4 (59%) | 74% | 2.6 | 60/234 | +4.9 | 0.82 / 0.04 |
| 8 | Angels We Have Heard | 2085 s, 20 s | SID 3 (46%) | 72% | 3.2 | 0/59 | +2.6 | 0.73 / -0.01 |
| 9 | Adeste Fideles | 2317 s, 20 s | SID 4 (50%) | 65% | 3.4 | 17/156 | +3.5 | 0.82 / 0.20 |
| 9 | Away in a Manger | 2464 s, 20 s | SID 4 (99%) | 100% | 1.0 | 0/38 | +7.8 | 1.00 / 0.03 |
| 10 | Silent Night | 2570 s, 30 s | SID 4 (61%) | 93% | 2.1 | 2/78 | +6.6 | 0.92 / 0.06 |
| 10 | Joy to the World (coda) | 2659 s, 15 s | SID 3 (78%) | 93% | 1.6 | 1/39 | +6.2 | 0.92 / 0.11 |

Effective SIDs = 1 / sum(share squared). L-R is the left minus right level; correlation of the left and right mix
(model gains / hard pans).

## T3 Per-SID register state over the whole cycle

| SID | $18 volume | frames with a voice gated | filter on (low-pass) | cutoff register p10/med/p90 (of 2047) | resonance med |
|---|---|---|---|---|---|
| 1 | 5 | 35% | 100% | 112/1024/1024 | 0 |
| 2 | 15 | 39% | 100% | 184/1024/1024 | 0 |
| 3 | 15 | 33% | 0% | 0/0/0 | 0 |
| 4 | 15 | 79% | 100% | 28/96/167 | 4 |
| 5 | 5 | 31% | 100% | 112/1024/1024 | 0 |
| 6 | 15 | 46% | 100% | 256/1024/1024 | 0 |
| 7 | 15 | 26% | 0% | 0/0/0 | 0 |
| 8 | 10 | 46% | 100% | 157/467/1024 | 2 |
| 9 | 10 | 46% | 0% | 0/0/0 | 0 |
| 10 | 15 | 0% | 0% | 0/0/0 | 0 |

Modes written: low-pass only (100% of filtered frames). Routing: SID 1 and 5 all voices, SID 2 and 6 voice 3, SID 4 voice 1,
SID 8 all voices. SID 10 is never gated.

## T4 Instrument idiom per region (defined instruments; in brackets the note events that use them)

| R | instr. | note events | plain | wave_seq | attack_prog | pwm | filter_dyn | vibrato | hard_restart | porta | ring_sync | noise | chord arps (frames/step) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 8 | 1542 | 4 (916) | 0 (0) | 2 (306) | 1 (237) | 0 (0) | 1 (83) | 0 (0) | 0 (0) | 0 (0) | 1 (128) | 0 (-) |
| 2 | 9 | 1614 | 3 (490) | 0 (0) | 0 (0) | 4 (887) | 1 (90) | 3 (322) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 204 (2,3) |
| 3 | 8 | 778 | 0 (0) | 1 (89) | 1 (89) | 7 (598) | 1 (180) | 2 (2) | 0 (0) | 0 (0) | 0 (0) | 1 (89) | 0 (-) |
| 4 | 11 | 1726 | 4 (800) | 2 (319) | 4 (480) | 1 (42) | 2 (404) | 0 (0) | 4 (641) | 0 (0) | 1 (3) | 2 (697) | 340 (8,16) |
| 5 | 9 | 1489 | 3 (633) | 1 (240) | 2 (402) | 3 (250) | 0 (0) | 2 (280) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (-) |
| 6 | 11 | 2648 | 4 (798) | 0 (0) | 1 (275) | 0 (0) | 2 (711) | 3 (603) | 0 (0) | 0 (0) | 1 (261) | 2 (568) | 192 (2) |
| 7 | 12 | 1080 | 2 (71) | 2 (139) | 2 (139) | 3 (500) | 4 (447) | 6 (790) | 2 (60) | 2 (134) | 0 (0) | 1 (7) | 159 (3,11,22) |
| 8 | 7 | 2803 | 3 (2383) | 1 (22) | 1 (22) | 1 (99) | 0 (0) | 3 (398) | 1 (22) | 0 (0) | 0 (0) | 1 (22) | 0 (-) |
| 9 | 10 | 1510 | 8 (1198) | 2 (312) | 2 (312) | 1 (156) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 2 (312) | 101 (1) |
| 10 | 7 | 784 | 4 (615) | 0 (0) | 1 (55) | 1 (92) | 0 (0) | 2 (114) | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (-) |
| all | 92 | 15974 | 35 (7904) | 9 (1121) | 16 (2080) | 22 (2861) | 10 (1832) | 22 (2592) | 7 (723) | 2 (134) | 2 (264) | 10 (1823) | |

A note can use several techniques. plain = no wavetable, pulse table, vibrato, hard restart, ring or sync, and no filter
table with more than one step. wave_seq = steps with different waveforms; attack_prog = finite wavetable (noise or octave
strike on the attack). Absent classic techniques: looping arpeggio wavetables (none), 1-frame chord arpeggios on single
voices as a general voice (only R9 mixture, 101 events), drum programs on a shared channel (noise percussion mainly R4 and R6),
portamento and slides (134 notes, R7), band-pass, high-pass or notch filtering (none), filter sweeps per note (10 instruments),
cutoff on SID 1 and 5 static, hard restart on 7 instruments, sync or ring used by 2 instruments (264 notes).

## T5 Register activity per region (writes per second over all SIDs; waveform share of gated voice-frames)

| R | freq writes/s | PW writes/s | ctrl writes/s | filter writes/s | tri/saw/pulse/noise share | MIDI p05/p50/p95 |
|---|---|---|---|---|---|---|
| 1 | 24 | 191 | 18 | 1 | 46/0/52/1 | 44/61/78 |
| 2 | 42 | 309 | 16 | 18 | 10/3/87/0 | 37/60/84 |
| 3 | 12 | 118 | 5 | 33 | 0/25/75/0 | 36/62/75 |
| 4 | 34 | 12 | 15 | 60 | 41/0/50/9 | 41/69/86 |
| 5 | 28 | 44 | 12 | 2 | 25/0/75/0 | 34/62/74 |
| 6 | 44 | 0 | 19 | 35 | 4/54/35/7 | 27/43/79 |
| 7 | 286 | 137 | 9 | 131 | 21/45/34/0 | 34/63/90 |
| 8 | 109 | 17 | 23 | 1 | 37/58/4/0 | 36/60/69 |
| 9 | 67 | 35 | 13 | 2 | 26/8/66/0 | 27/60/80 |
| 10 | 28 | 19 | 12 | 0 | 15/57/28/0 | 44/56/77 |

Redundant writes are already removed from the stream. R1 to R3 spend most writes on slow pulse-width sweeps (191, 309 and
118 per second): a pad idiom, not a per-note one. Pitch writes of 12 to 44 per second in R1 to R6 mean the voices hold
steady pitches. Inferred reference: a typical player updates frequency of each active voice every frame (up to 50
per second and voice), so these regions are one to two orders of magnitude below that.

## T6 Per-SID stems (RMS dBFS of the raw SID output, `-` = below -100 dB)

| Stem | window | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | S9 | S10 | mix RMS | mix peak |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 Jingle Bells | 11-41 s | - | -32.8 | -64.7 | -30.2 | -44.3 | - | -45.1 | -52.5 | -52.5 | - | -30.1 | 0.34 |
| R5 Carol of the Bells | 1107-1137 s | -76.6 | -25.5 | -58.7 | -24.8 | -71.4 | -30.3 | -27.7 | -32.7 | -32.8 | -97.6 | -22.4 | 0.58 |
| R7 O Holy Night | 1873-1903 s | -44.5 | -25.6 | -27.0 | -19.5 | -44.5 | -28.2 | -33.2 | -32.7 | -33.8 | - | -19.6 | 0.72 |
| R10 Silent Night | 2570-2600 s | -74.6 | -59.3 | -25.4 | -22.7 | -72.8 | -59.4 | -43.5 | -35.7 | -35.6 | -97.6 | -22.9 | 0.34 |

Windows: Jingle Bells from the first chorus, Carol of the Bells from the upper-bell entry, O Holy Night from the second refrain
(climax), Silent Night from verse 2. In Jingle Bells SIDs 1, 6 and 10 are silent, SID 3 is below -60 dB and SID 4 plus SID 2 hold 95% of the power; in
Silent Night SIDs 3 and 4 hold 93%. Even in the O Holy Night climax SID 4 (-19.5 dB) is at least 6 dB above every other SID.
