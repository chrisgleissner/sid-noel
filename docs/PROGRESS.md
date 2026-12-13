# Progress

Updated after every completed step. Legend: [x] done and verified, [~] in progress, [ ] open, [!] blocked or decision needed.

Last update: 2026-12-07 (Claude, release 1.0.2)

## Phase A: capability proof

- [x] Repository/tool discovery; revisions recorded in STATE.md
- [x] Ten-SID map verified on C64U (ENV3 identity, two ARMSID in sockets)
- [x] Offline render pipeline: SIDWave windows, trace, splice, REU image (`tools/render_stream.mjs`)
- [x] Native REU stream player on C64U: 50.125 Hz, seamless wrap, 1 MHz and 64 MHz identical
- [x] Hardware audio/video stream capture (packet continuity checked)
- [~] Native cycle 2: image identity (build id), loader path, static picture, `capture/play.py` (Codex)
- [!] U64 Elite compatibility (now reachable, fw 3.15a): only one socket SID (6581), socket 2 empty, so 9 SIDs max.
      Decision: move essential roles (lead, bass) off socket 2, so a missing SID 10 only loses doubling and colour;
      the player reports which SIDs passed ENV3. To verify on the U64 after native cycle 2.

## Phase B: artistic reference (~6 min)

- [x] Vocabulary, instrument library, arranger, symbolic analysis, per-SID level tool
- [x] Reference score draft (Embers, Hearth theme, Silent Night 12/8, First Noel, Window); refinement 1 done
- [x] First hardware recording of the reference v1 (C64U, 60 s, picture, zero packet loss); user verdict: trite
- [x] Reference v2 rendered (274 s, 325 KB stream); emulated MP3 sent to user for listening
- [ ] Reference v2 hardware recording (after the uPic work frees the C64U)
- [~] Reference v2 (music/score2.py): calm 68 BPM, rolled EP, counter-lines, phrase dynamics, Silent Night 3/4,
      frame-accurate micro-timing (note objects with len; SIDWave rejects 1-frame grids with ties)
- [ ] Hardware level calibration: UltiSID vs ARMSID (vs 6581 on U64) per-SID levels
- [ ] Composition review cycle 1 against the rubric below; up to 4 refinement cycles
- [x] Static picture art cycle 3 (dithered gradients); shadows noisy, tree lost green: folded into animation brief
- [x] Animation engine: raster-synced 50 Hz PAL / 60 Hz NTSC, fire, room light, sprite candles, 3-depth snow, tree
      lights, embers; zero missed frames or late music IRQs on C64U (cycles 1-4)
- [x] Multicolour conversion plateaued after 4 cycles; FLI unstable with turbo + music IRQ
- [~] User decision: full-frame uPic (384x256, 16 colours per pixel, runtime palette), photographic look, PAL only.
      Claude Opus agent, docs/briefs/upic-scene.md, phases U1-U4
- [ ] Independent cross-model review 1 (Codex reviews music and visuals)

## Phase C: full 45-minute cycle

- [ ] Regions 1-10 per `music/ROADMAP.md`; remaining carols: What Child Is This, God Rest Ye Merry,
      We Three Kings, O Come O Come Emmanuel, O Tannenbaum, Coventry Carol
- [ ] Circular junction (end flows into opening; splice/wrap state diff = 0 for sounding voices)
- [ ] Composition review cycles on the full piece; independent review 2

## Phase D: validation and release

- [ ] Full-cycle hardware recording on C64U (doubles as long-run test); U64 check
- [ ] **Composition review gate passed** (below), then:
- [ ] YouTube master: 4 h 26 min 20 s video (six complete cycles), cropped borderless picture, from a
      hardware capture; thumbnail, title, description, credits (user uploads)
- [ ] Commands for the 45-minute edition
- [ ] Release package (PRG, REU image, cfg, README, checksums); independent review 3
- [x] Private GitHub repo https://github.com/chrisgleissner/sid-noel created and pushed (user request); push after each milestone

## Composition review gate (must pass before the YouTube master)

Each criterion gets a written verdict with evidence (score excerpt, analysis numbers, recording timestamps):

1. Expressiveness: phrasing, dynamics contour (not flat), articulation, vibrato and timbre change serving phrases.
2. Compositional quality: memorable original melodies, voice leading, harmonic interest without mechanical
   extensions, form and long-range thematic development, counterpoint, no aimless sections.
3. Mood: warm, relaxed, intimate winter evening; festive but not kitsch; never elevator music.
4. Christmas identity: carols recognisable where intended, reharmonised with taste, about 20-30% of material.
5. Stylistic evolution: gradual, no audible boundaries, influences recognisable as principles, not imitation.
6. Ensemble: all ten SIDs meaningful, clear roles, no congestion, stereo balance, melody always audible.
7. Sound: no harsh or fatiguing timbres, no clicks, levels balanced on real hardware (UltiSID and ARMSID).
8. Circularity: the cycle boundary is not detectable.

The gate uses symbolic analysis, signal analysis of hardware recordings, an independent reviewer and the
user's listening when available. I cannot hear the music: verdicts on mood and beauty are reasoned, not heard,
and are labelled as such.

## Log

- 2026-12-13 (later): The user found the swaying candles too hectic. Calmer model (commit adf0748): sway 5.1 s,
  flicker shift by draught (at most one step in still air), height without the fire level. C64U probe:
  effects_peak 2,067, candles matched the model in 5,500 of 5,500 frames, image changes on 11-16 % of frames
  (99.5 % before). The user approved the probe clip. Full recording and CRT export from `build/final103/candles4/hw6`.
  Master: 277,576 frames compared, 0 alignment mismatches, effects_peak 2,191; 4 one-frame picture glitches
  (whole picture shifted, frames 158234, 164159, 191754, 233485) and 10 network-lost frames repaired by repeats.
  CRT export (one 4K encode plus the intro head, preset medium): 823,752 frames, all checks passed, 6x SHA-256
  07ceedf7...ca09a5.
- 2026-12-13: After watching the scene-fix export the user found the candles nearly still, their bodies sterile
  and the room brown, with 1.0.1 as the reference. Fixed: slow sway and still-air flicker (candles.s, cd_shtab),
  0.5 px lean steps, wax in flame entry 9 and firelight 7, larger halo, room exposure 1.2 and more chroma on the lit
  entries. C64U probe: effects_peak 2,151, candles matched the model in 4,500 of 4,500 frames, image changes on
  99.4-99.8 % of frames. Master `capture/out/upic/candles3/master`: 277,564 frames, 0 bad, effects_peak 2,226,
  24 network-lost frames repaired. CRT export running.
- 2026-12-12: Scene fixes after 1.0.2 on branch `scene-fix-after-1.0.2` (not released; music unchanged): fir
  dot (A), round moon (B), moonlit snow (B2), moon raised high in the sky at the user's choice, candles that change
  on most frames and lean with the snow's mean wind (C), calmer fire motion with even turbulence strength (F0).
  C64U probe of fix C: strict check passed over 6,015 frames, candles matched the model in every frame. The user
  asked for decisions without review gates; F1/F2 (fire realism study and prototypes) were dropped. Final C64U
  recording and CRT export follow from `build/final103/scene-fix/hw3`.

- 2026-12-11 (evening): Updated 1.0.2 build (`build/final103`, build id 6d3223fd: Hark! recomposed, We Wish You
  lighter, picture rounds 1 to 3, `music/sidwave/` removed again at the user's request) recorded on the C64U and
  exported (`capture/out/upic/final-20261211-103`). Master: `late_irq` 0, `overruns` 0, 19 network-lost frames and 1
  glitch frame repaired; export 137,292/137,292 frames matched. The capture directories were deleted by accident
  after the encodes; the 6x audio was rebuilt from the encoded cycle. Package zip 0b0a6b4f...; the tag 1.0.2 and the
  release assets are updated. Open: the user uploads the new video, removes the old one, and merges PR #4.

- 2026-12-11: Release 1.0.2 final run done on the C64U (`capture/out/upic/final-20261210-102`). Probe 13/13, master
  277,875 frames with `late_irq` 0, `overruns` 0, 0 missing packets; two one-frame glitches (115901, 168684), cause not
  pinned down, repaired by `capture/repair_capture.py` (only 168684 lies in the exported cycle). CRT export: 137,292 of
  137,292 frames matched with a frame map (4 duplicated and 1 substituted OBS frame), 6x video 4:33:54. Package zip
  2,339,415 bytes. Tooling fixed on the way (5b1d76a, ab497b9, 44269e1, 9f78441, f2dda69). All `TODO(1.0.2-final)`
  markers filled. PR body and release notes drafted in `build/final102/`. Open: the user watches the video and merges.

- 2026-12-10: User: "Continue and do not stop until we have a new release published and a new youtube video is
  ready to be uploaded" (authorises publishing the 1.0.2 GitHub release; the user uploads the video). State:
  SIDWave PR #92 (Ultimate Audio sampler, sidwave 1.7) merged, release 0.12.0 in progress; sampler calibrated on the
  C64U (docs/STATE.md); reference carols revision 2 done (Jingle Bells, Carol of the Bells, O Holy Night, Silent
  Night; review docs/reviews/reference-1.0.2-review.md); picture iteration 5 (tree depth) in progress; composer
  phase 2 (remaining 14 carols) started; test_song_skip hang being root-caused. Work stopped 2026-12-07 to
  2026-12-10 on the account's spend limit.

- 2026-12-07: Ultimate Audio sampler proven on the C64U (fw 1.2.1, FPGA 126): stream `$FD` records, sampler
  detection, REU bank at `$C00000`; 21 lab hits on the frame grid, pitch within 3 ppm of the divider formula,
  linear volume, pan, re-trigger and voice reuse verified, 0 late IRQs, 0 overruns; mapping disabled plays the SID
  music unchanged. Mixer: sampler -6 dB, Left 3 / Right 3; volume 63 sits 1.2 dB under the full SID mix. Details in
  docs/STATE.md "Ultimate Audio sampler". SIDWave 0.12.0 with full sampler support is being implemented (user
  request) after an independent design review. Note: the hardware runs replaced /USB2/sid-noel/ on the C64U.

- 2026-12-07: Ultimate Audio sampler (release 1.0.2): score API `digi()`, stream version 2 with `$FD` records, REU bank
  at `$C00000`, native detection/records/silencing, host preview and tests done. Hardware proof on the C64U
  (firmware 1.2.1): 16 lab hits on the 50.12 Hz frame grid within 2.1 ms, pitch within 3 ppm, volume linear, pan
  monotone, silence after the last hit, music unchanged with the mapping disabled. Two bugs found on hardware and
  fixed with regression tests: the loader rejected version 2 headers, and the sampler variables sat inside the effects
  telemetry that `effects_init` clears. Details: `docs/STATE.md` "Ultimate Audio sampler".

- 2026-12-07: Release 1.0.2 started on branch `release-1.0.2` (brief docs/briefs/release-1.0.2.md, DIRECTION
  "Release 1.0.2"). Diagnostics (docs/reviews/multisid-1.0.1.md): median 3.5 independent lines per carol, the
  loudest SID holds 50% of the power (SID 4 in 12 of 18 carols), SID 10 never gated, SID 9 a detuned copy of SID 8,
  stereo pan is per UltiSID mixer channel (SIDs 1-4 left, 5-8 right), 49% of notes on static instruments, no looping
  wavetables, low-pass only. Running: sampler engine (Sonnet), sample library (Sonnet), picture regrade (Opus),
  reference carols Jingle Bells, Carol of the Bells, O Holy Night, Silent Night (Opus).

- 2026-12-07: Release 1.0.1 prepared (PR #2): 56-LED tree string in four colours, fire glints on the baubles,
  natural colour grade, CRT export at scanline strength 0.2 / blur 0.25, song skip (SPACE/F7/CRSR RIGHT next,
  F1/<-/SHIFT+CRSR previous). Hardware fixes found on the C64U: the loader copied only one byte of the key scan
  (DEX/BPL from 185), and the UltiSID volume fade moved a DC offset instead of fading (now an envelope fade).
  All seven keys pressed through `machine:input` on the release build land on the right song. Full recording
  `capture/out/upic/final-20261206-v101`: every check passed, 0 bad frames, 134,052/134,052 CRT frames matched;
  exports 804,312 (6x) and 134,052 (single) frames. Spot check of the MP4 stills and the LED close-ups passed.
  Note: after the user's power cycle the C64U answered `streams:start` with "Network Host Resolve Error".

- 2026-12-06: The user watched the revision 5 video and approved it. PR #1 merged (f368d99); tag `1.0.0` pushed.
  The drafts 1.0.0-rc1 and rc2 on GitHub are obsolete. A GitHub release and package were not made.

- 2026-12-06 10:40: Revision 5 YouTube video ready for the user's review:
  `capture/out/upic/final-20261206-rc10/export-crt/christmas-after-dark-6x.mp4` (4:27:26, 804,312 frames, 4K,
  CRT edition). Master (rc10) and export checks pass; spot check (202 points) clean. Regions 3 and 4 restored
  to their pre-revision-5 form at the user's request. Two check fixes on the way: palette deadline counter
  unwrap, drift-aware envelope correlation. All work on branch `revision-5`, PR #1; the user merges after
  watching. Not done until the merge decision: pixel-exact export, release package, release.

- 2026-12-06: Revision 5 (user: "too weird", "trying too hard"; brief docs/briefs/recompose-traditional.md).
  Causes of the reported faults measured first (docs/reviews/timbre-lab.md, including an isolated C64U hardware
  test: UltiSID and the ARMSID sockets match reSIDfp within 1 dB). All ten regions recomposed as traditional
  arrangements (commit 59dacb6): 1 music box (Jingle Bells, Deck the Halls), 2 chorale and Ländler (Good King
  Wenceslas, O Tannenbaum), 3 pastoral ballad and procession (The First Noel, Hark!), 4 chip waltz and polka
  (We Wish You, Jolly Old Saint Nicholas), 5 carillon and recorder consort (Carol of the Bells, Ding Dong
  Merrily), 6 march over the deep bass and a jig (God Rest Ye, I Saw Three Ships), 7 O Holy Night with the
  aria's roughness removed, 8 trumpet and antiphonal violins (Angels We Have Heard on High), 9 organ hymn and
  cradle song (Adeste Fideles, Away in a Manger), 10 guitar lullaby and music box (Silent Night, Joy to the
  World). Every region renders with windowsVerified and 0 harsh starts. Old rc8 export stopped (obsolete).
  Next: full cycle render, CI gate, docs, scene rebuild, probe, master, CRT export.

- 2026-12-05 11:55: Final run (docs/HANDOVER-FINAL-RUN.md) started. On the final render: check_attacks 0 findings,
  ./build.sh ci pass (258 tests, coverage 90.35%). Audio references rendering; weather, scene, probe, master and
  exports follow. Cycle length 135,476 frames; the constants are committed together with the new weather table.

- 2026-12-05 06:30: Recomposition done (brief docs/briefs/recompose.md). All ten regions rewritten, each with its
  own style, instruments, tempo and SID technique (music/ROADMAP.md revision 4); reviews in
  docs/reviews/recompose-1.md and recompose-2.md (the per-region NOTES metrics are not refreshed yet). Final
  full-cycle render build/cycle.reu: 134,972 frames (44.9 min), windowsVerified, 0 unallowed discrepancies,
  0 routing problems, 0 harsh note starts; `./build.sh ci` passes (90.35 % coverage). SIDWave player faults
  around padL1 and echo followers are worked around in the score and documented in
  docs/reviews/sidwave-player-bug.md with fixtures.

- 2026-12-04 18:00: Second round in progress. Done in code and verified on the host: snow in front of the firs,
  physically modelled snowfall (engine equals the model in py65), scripted opening title, CRT export through
  OBS and C64 Stream with the intro. Waiting for the C64U (settings differ from the playback baseline) for the
  probe, the new master recording and the exports. Details in docs/REPORT.md, "Second release round".

- 2026-12-04 09:40: Done. The 4 h 26 min 20 s 4K UHD YouTube master (800,976 frames) and the single-cycle
  edition are exported and verified, in capture/out/release/ with the thumbnail, SHA256SUMS and the release
  package. Recording on the C64U 2026-12-03: 270,008 pixel-exact frames; 11 frames lost to network packet loss
  repeat the previous frame (c64stream behaviour). The user skipped the listening gate. Draft pre-release
  1.0.0-rc2 holds the hardware-verified PRG, REU and configuration. Details in docs/REPORT.md.

- 2026-12-03 13:10: User instruction: as soon as neither c64bridge session (c64bridge-5f, c64bridge-b3) needs
  the C64U, run a 1-minute rendering smoke test, verify it, then record and export the full 4 h 26 min 20 s
  YouTube video ready for upload. The user is unavailable and asked not to stop until done. The c64bridge
  sessions have priority (user) and will send "C64U free"; sid-noel waits for that message. No power cycle
  was authorised, so the recording runs on the firmware the C64U has then; its version is recorded.

- 2026-12-03 13:20: All host work is done; only the C64U recordings remain (user hold on hardware).
  The committed tools rebuild the score, the stream (`build/cycle.reu`, 1,162 s), the scene REU and the PRG
  bit for bit, so the candidate is reproducible. The full-cycle host preview passes the level, silence,
  clipping, loudness and loop seam checks; click detections are scored pulse attacks and low pulse edges.
  Draft GitHub pre-release `1.0.0-rc1` holds the PRG, REU, configuration, README and checksums
  (`tools/github_release.sh`, c64stream tag scheme, never published by the tooling). The hardware run is
  scripted as `capture/final_run.sh probe|master|export|package`. `docs/REPORT.md` is updated.

- 2026-12-03 12:20: The ecru session released the C64 Ultimate at 12:15. The device still runs ecru's
  RAM-loaded Ultimate 64-II 3.15a test firmware; the normal firmware needs an authorised power cycle through
  the dedicated C64U outlet. The user asked to leave every physical device alone for now because of other work
  in progress. No hardware step until the user lifts that hold, and then ask about the power cycle first.
  The video receiver now writes PNG frames on a background thread with an 8 MiB socket buffer (00d4992).
  OBS with the c64stream plugin was assessed and not used: it conceals audio gaps and drops engine frame
  numbers. The full-cycle host reference was restarted after the first run died without output.

- 2026-12-03: Native raster telemetry now flags any unexpected final picture line. The strict scene check
  passed a contiguous 100-frame hardware sample and failed the same sample with one raster line corrupted.
  The capture script checks the live SID and mixer baseline under the hardware locks before uploading. The
  renderer splits a window after exhausting its verified contexts and holds the configured SID master volume
  across window and cycle boundaries. The C64U is unreachable, so final playback and capture remain pending.
  The renderer's waveform check now recognises the score's combined saw-and-pulse shawm in Region 6.
  An export smoke test from an older hardware capture preserved 1,200 pictures across six repeats. The largest
  timestamp deviation was two PAL clock ticks. The score review is in `docs/REPORT.md`.
  All 165 windows passed in the next trace. Two verified windows had no overlap and the merge stopped without
  an image. The merge now compares register states at that cut and passes a regression test with zero pre-roll
  and post-roll. The full-cycle render was restarted.

- 2026-12-03, continuation: A C64U reference probe delivered 6,015 complete pictures with no corrupt
  rasters, replay gaps, lost packets or audio check failures. Original RAM settings were verified after
  restoration. Raster telemetry now counts late pictures over the recording interval, since the old sticky
  flag could be set during warm-up. The final 133,496-frame render has zero unallowlisted score discrepancies,
  routing errors or held-gate sustain rises. Twelve envelope restarts are aligned with the scored phrasing
  and remain part of the hardware listening check. Native stream checks passed, with at most 30 register
  corrections at a splice. The SIDWave ceiling was raised from 45,000 to 50,000 cycles for the offline
  compiler trace. Native timing still requires zero raster faults and packet loss on the C64U. The matching
  PRG, REU and checksums are in `build/final/`. The accepted six-cycle runtime is 4 h 26 min 20 s.
  The full hardware recording is pending release of the console by the other agent.
  The native candidate archive and hardware-derived thumbnail are staged locally. Export validation checks
  every video timestamp, rejects audio padding and compares all five repeat joins against the source PCM.
  The six-repeat smoke export passed. An injected 192-sample audio gap at a join failed the regression test.

- 2026-11-30 17:45: Fourth limit stop (to 17:40); five agents resumed. Since 12:45: renderer self-verification
  done (0 discrepancies on the old cycle, 3 allowlisted inaudible; SIDs 9/10 registers fixed; filter modes from
  the score; tied-note pre-roll). CI green after a B008 lint exemption and range-based region length tests.
  New defect class found: a legato voice dies when its sustain rises under a held gate (SID envelope decays to
  0); composers removed the pattern from Regions 2-5 and 8-9, tooling agent adds a permanent check and a generic
  fix (renderer one-frame retrigger). C64U SID/mixer config was changed by an unknown session and restored;
  captures now verify the config first.

- 2026-11-30 12:45: Third limit stop (to 12:40). Resumed the four composers and the renderer agent. Landed
  meanwhile: fidelity gate derives filter modes from the score and pre-rolls tied notes (84f6a8b), so the
  composers restore their intended high-pass and band-pass sounds. Scene is complete; the C64U loan to
  c64bridge-8c (08:10-11:00) has ended.

- 2026-11-30 08:10: Scene complete. Fire glitch root cause: fire frames crossing a 512 KB REU boundary (the C64U's
  REU DMA does not carry into the next block); fixed, 90 s capture 0 bad frames. Blue-hour window with moon, solid
  frame, bauble glints, full-cycle REU layout (room for ~9.7 MB music). Capture receiver drops 15-25% of video
  frames at host load 30-60: the verification and master captures need a quiet machine (all renders finished,
  other sessions throttled). C64U lent to c64bridge-8c 08:10-11:00 while the music is finished.

- 2026-11-30 07:45: Second limit stop (03:xx to 07:40). All six agents resumed. Committed so far: regions 2, 3, 6
  and 7 rewritten (deep bass, fugati, cantus firmus, recital to climax), region 1 outro, renderer window
  verification and sparse pre-roll retries, window frame fully warm wood. In progress: regions 4, 5, 8, 9, 10,
  scene items, verification render.

- 2026-11-30 02:50: All agents stopped at the 5-hour limit (reset 02:40) and were resumed from their saved state:
  four Fable composers (regions 1-10), renderer self-verification (Sonnet), scene and captures (Opus). Render
  fidelity review found 22 wrong-music clusters caused by SIDWave context sensitivity; the renderer now verifies
  each window against a score oracle. CI green, coverage 92.5%, Codecov upload in place. Machine load reached 37
  and dropped capture video packets: renders now run niced and one at a time; the master capture needs a quiet
  machine.

- 2026-11-29 23:20: Full-cycle render done: build/cycle.reu, 2689.62 s, 7.06 MB stream, 9 player faults avoided by
  retry, worst splice 26 regs, loop join clean (only released voices differ). Host preview running. Release
  package script and draft report done (Sonnet). Exporter and test-infrastructure agents (Sonnet) running.
  Fire approved by user; window to be reworked as blue hour with a moon backlighting trees.

- 2026-11-29 22:55: Regions 2-5, 8, 9 delivered by the agents (6-7 finishing). Full cycle builds: 3064 beats,
  2690 s (44.8 min); full render running. YouTube kit drafted (docs/YOUTUBE.md). Fire glitch every 3-5 s (user)
  with the fire agent. Plan for the master: one continuous 4.5 h C64U capture (about 13 GB of frames, no joins);
  fallback 6x the 45-minute capture.

- 2026-11-29 22:15: User approved v4 ("let's use that"), asked to continue to the end without stopping or
  asking. Full cycle restructured: music/kit.py, music/regions/ (r01, r10 from v4, bit-identical), music/cycle.py,
  ROADMAP revision 3. Four Opus agents compose regions 2-9 (two each, brief docs/briefs/regions.md). uPic agent:
  fire round 3 and an REU layout that fits 45 minutes of music.

- 2026-11-29 21:30: uPic audio fixed (music buffer on an odd page overwrote the SID address table at $ED00).
  Hardware capture with v4: whole-run envelope correlation 0.87-0.92 against emulation. Fire centred, logs
  generated, fire clipped at the hearth stone. Video sent. Next fire round: remove the detached streaks at the
  top, asymmetric natural logs, calmer ember bed, white core.

- 2026-11-29 22:00: v4 carol-driven reference rendered (316 s) and sent. uPic procedural fire done (120 s
  hardware capture clean on video). User: fire to be centred/tapered, natural logs, fire must start inside the
  firebox; C64U plays clicks, no music. Capture audio correlates only 0.28 with emulation: music path broken in
  the uPic engine. Agent resumed on both (audio first).

- 2026-11-29 21:00: v3 sound built (C64 chord arpeggios, PWM pads, ping-pong echoes, sparkle layer,
  cross-rhythm ostinato, per-SID filter motion); SID 1 cutoff ramps hang SIDWave's player, so SID 1 uses constant
  per-section offsets. User: needs far more Christmas identity (carol quotes). v4 = carol-driven rewrite.

- 2026-11-29 20:05: Renderer traces each window in a child process with a time limit (SIDWave player runaways
  are retried with a shorter pre-roll). v2 emulated preview sent to the user.

- 2026-11-29 evening: SIDWave issue #37 filed (hard-restart minimum checked before ties). Separate trace crash
  (illegal opcode, context-dependent) worked around by retrying windows with shorter pre-roll. Codex usage limit
  until 22:00; cycle 4 finished by a Claude agent.

- 2026-11-29: User feedback: music trite/MIDI-like; picture needs filmic 50/60 Hz animation, no borders, no
  repetition. Expression layer (music/expr.py) and new reference (music/score2.py) in progress; animation engine
  brief issued to Codex. Final deliverable: 4 h 30 min YouTube video (6 cycles); YouTube cannot loop on the uploader's side.

- 2026-11-29: U64 Elite reachable (fw 3.15a, REU 16 MB, UCI on; one 6581 in socket 1, socket 2 empty, so 9 SIDs). Private repo created and pushed.

- 2026-11-29: Phase A done on C64U. Reference draft rendered (358 s, 616 KB stream). Two Codex workers had
  hung for ~55 min on stdin; relaunched with stdin closed and a stall monitor added.
