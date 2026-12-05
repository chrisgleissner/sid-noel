# SIDWave player: voices mistimed, mistuned or the player runs away when padL1 (a unison source) plays in dense blocks

Summary: in four regions of the recomposed cycle, the SIDWave 0.11.0 player (SIDWave 1.6 documents, `cpu: turbo`)
produced wrong register writes for some render windows. The wrong voice was usually not padL1 itself but
another voice (keysL1, pluckL1, the lead's echo keysL2), and many window contexts ran away (trace timeout, or
`illegal opcode`). In every case the windows verified once padL1 (voice 22, the source of the unison voice
padR1, voice 25) or the lead with its echo followers stopped playing in the block. The smallest reproduction is
an 8-section loop of Region 4 (`tests/fixtures/sidwave-player-bug/r04-ladder-fails.yaml`), with a passing variant
that differs only in removing padL1 from six sections. The failure depends on the data layout: changes to unrelated
voices move it to another window or another voice. No player-side cause has been proven; the hypothesis is in
section 4. The SIDWave repository was not changed or reported to from this task.

## 1. Symptoms

All windows are from `tools/render_stream.mjs <score> --window-bars 4 --pre-bars 2 --post-bars 2
--voice-delay 9:1`, which traces each window with SIDWave's 6502 emulation of its own player and compares the
register writes with the score (tools/render_fidelity.py). Voice numbers are SIDWave voice ids (1-30, three per
SID). "pre/post" are the renderer's context variants (entries added to or dropped from the pre-roll and post-roll);
every variant was tried before the window was declared failed.

| Case | Block, window | Voice that went wrong | How |
| --- | --- | --- | --- |
| R4 ladder, padL1 plays (arpeggio at first, later guide tones) | full cycle: window 65, entries [140,141) (`w-ladder-1`), frames 47480-47800 | 4 pluckL1 (`r04_plinkA`) | missing notes: "gate off 16 frames inside an expected note" at frames 47560 and 47720. A direct trace of entries [26,29) of Region 4 showed pluckL1 shifted 32 frames early, one note replaced by a gate-off write of a wrong frequency (MIDI 36 or 52), and a later note 110 frames early in the context [25,28). Other contexts: trace timeout, `illegal opcode`. |
| R4 ladder, after the first changes | Region 4 alone: window 15 [28,29) (`w-ladder-2`), window 16 [30,31), window 14 [26,27) | 1 keysL1; 11 kick | keysL1: "pitch 66.00 vs score [79] (86 frames)"; "AD/SR 09/01 vs instrument [0, 9, 7, 6]" (wrong ADSR); kick: "onset +16 frames". Most contexts: trace timeout. |
| R5 slow section, padL1 plays a 4-tone arpeggio at speeds 2, 4, 9 and 18 | full cycle: window 90, entries [192,193) (`b-slow-2`), frames 64280-64496 | 2 keysL2 (echo of the lead, delay 22, detune -4 cents); 10 bass | keysL2: "pitch 11.97 vs score [69] (26 frames)" (best context), other contexts "gate off 2 frames inside an expected note", "gate off 336 frames"; bass: "AD/SR 00/ac vs instrument [11, 0, 15, 12]" and wrong waveform. Many contexts: trace timeout. |
| R9 verse and refrain, the diapason on padL1-3 (held chords, three unison sources) | Region 9 alone: window 7, entries [12,13) (`f-adore1-1`), frames 3680-4000 | 1 keysL1 (the octave rank); 3 keysL3 | keysL1: "onset +40 frames", wrong pitch, "gate off 82 frames inside an expected note", wrong waveform; keysL3: "onset +40 frames". Contexts pre -0, pre -1, post -1: trace timeout. |
| R10 second verse, the lead sings a descant (echo followers keysL2 and keysR2) and the choir plays on padL1-2 | full cycle: window 171, entries [379,380) (`r-silent2-4`), frames 132332-132728; window 170 [377,379) needed 8 retries | 2 keysL2 | "pitch 84.96 vs score [78] (122 frames)"; window 170: "pitch 68.96 vs score [84]", "gate off 129 frames", "gate off 255 frames". Contexts: trace timeout, `illegal opcode`. The same region rendered alone verified. |

Earlier, related: an arpeggio tied across a section boundary from the last beat of a section faulted the trace
of the window with the following section (Region 4, fixed by re-striking arpeggios at section boundaries).

## 2. Reproduction

Files (8 timeline entries each: `w-augment-3`, `w-augment-4`, `w-ladder-0` ... `w-ladder-5` of Region 4 at an
earlier revision, loop, SIDWave 1.6, 13 instruments):

- `tests/fixtures/sidwave-player-bug/r04-ladder-fails.yaml`
- `tests/fixtures/sidwave-player-bug/r04-ladder-without-padL1-passes.yaml`: the same document with padL1 (`v22`)
  removed from the `layers` and `levels` of entries 2-7 (the ladder). This is the only difference.

In both files padL1 plays plain notes with `r04_arpC` (for example `'~ Gb4@r04_arpC ~ ~ Eb4@r04_arpC ~ ~ Gb4@r04_arpC
~ ~ F4@r04_arpC ~ ~ Ab4@r04_arpC ~'`, length 1.0), not an arpeggio. Voice 25 (padR1) is `unison: {voice: 22, detune: 7}`.

Command (from the sid-noel repository, with ../sidwave/sidwave built):

    TRACE_TIMEOUT_MS=15000 node tools/render_stream.mjs tests/fixtures/sidwave-player-bug/r04-ladder-fails.yaml \
      -o /tmp/fail.reu --window-bars 4 --pre-bars 2 --post-bars 2 --voice-delay 9:1 --stats /tmp/fail.json

Output (exit 1, about 3 minutes):

    Error: window 2 entries [4,5) frames 1920-2400: no context traced and matched the score; best (pre +3 post -0 skip-pre-2): voice 1: 2 (wrong-pitch) frames 1960,2376 [pitch 66.00 vs score [79] (86 frames)]
      tried: pre -0 post -0: player fault (trace child ETIMEDOUT)
             pre +1 post -0: 11 discrepancies (voice 1: 11 (dropout,wrong-pitch,timing) frames 2398,2152,2174,2198,2222,2240,... [gate off 2 frames inside an expected note])
             pre +2 post -0: player fault (trace child ETIMEDOUT)
             pre -0 post +1: player fault (trace child ETIMEDOUT)

The same command on `r04-ladder-without-padL1-passes.yaml` exits 0 with every window verified.

A second pair from Region 9 (8 entries, `f-verse1-4` to `f-verse2-0`):
`r09-organ-fails.yaml` (window 3 [4,5): "voice 1: 1 (wrong-adsr) frames 1360 [AD/SR 40/00 vs instrument
[4, 0, 15, 8]]"; other contexts: wrong ADSR on voice 1, extra gates on voices 2 and 14) and
`r09-organ-without-padL1-3-passes.yaml` (padL1-3, voices 22-24, removed from all entries; the failing file has
keysL3, voice 3, removed instead, which shows that the mixture arpeggio on keysL3 is not needed for the failure).

## 3. What the ablations ruled in and out

| Factor | Test | Result |
| --- | --- | --- |
| padL1 (unison source) playing in the block | removed from the R4 loop; removed padL1-3 from the R9 loop; moved the R5 arpeggio and the R9 diapason to other voices | ruled in: the windows verify in every case |
| Other voices of the block | R4 loop with lead2 (9), percL (8), percR (20), keysR1 (13) or kick (11) removed; R9 loop with keysL3 (3) or keysL1 (1) removed | ruled out: still fails |
| Arpeggio tables | R4: fewer distinct arpeggio tables (fourth tone removed, `updown` to `up`) moved but did not remove the failure; R4 loop fails with padL1 playing plain notes; R9 fails with held chords on padL1-3 | ruled out as necessary; more tables made more contexts fail compile ("wavetable data exceeds 255 steps") |
| Instrument of the failing voice | pluckL1 with a plain hard restart instead of the test-bit restart; plinks without their wavetable | ruled out |
| Level ramps, filter curves | constant levels on v4, no level for v4, SID 4 filter curve removed (direct traces of R4 entries [26,29)) | ruled out |
| Section boundaries | ladder in 3-bar instead of 2-bar sections | moved the failure to other windows; not the cause |
| Data layout | small changes to one keysL1 pattern in the section after the failing one (one arpeggio offset, one tie) fixed the direct trace of [26,29) | the failure depends on the data layout, not on the music in the failing voice |
| Tempo | not tested | unknown |
| Follower voices | R10: lead with echo followers (keysL2, keysR2) plus padL1-2; fixed by moving the descant to wind and the choir to keysR1 and brass. R7: the SID 10 echo dropped a repeated note exactly as long as its delay (33 frames) | echo followers are involved in R5 and R10 (the wrong voice is the echo); the R7 case is a separate, deterministic echo behaviour |

## 4. Hypothesis (not proven)

The common element is a source voice with derived follower voices (padL1 with its unison padR1; the lead with its
echoes keysL2 and keysR2) playing in a dense block. The wrong writes land on other voices and on the followers,
and many contexts end in a runaway (`illegal opcode`, or a trace that never returns). That pattern fits a write to
player state outside the source voice's own slot, for example a follower's delay buffer or per-voice index that
overflows into another voice's pattern pointer, duration counter or instrument state when the source voice has
many events in the window, and not a wrong decoding of one pattern. Because removing or moving unrelated data
changes which window fails, the overflow probably depends on addresses or buffer positions that shift with the
data layout. A minimal reproduction inside SIDWave would start from `r04-ladder-fails.yaml`, trace entries [4,5)
with context [2,6), and compare the player's per-voice state for voices 1, 22 and 25 frame by frame with the
passing file.
