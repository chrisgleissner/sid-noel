# Handover prompt

Paste the block below into a new Claude Code session started in `/home/chris/dev/c64/sid-noel` if the current
session ends before the work is done. This file is updated at every milestone.

---

You are continuing "Christmas After Dark": a 45-minute circular, carol-driven Christmas composition for ten SIDs,
played from the REU on the C64 Ultimate with a full-frame uPic fireplace animation, delivered as a YouTube video
(six repeats of the cycle; 4 h 26 min 20 s for the 1.0.0 music, 4 h 27 min 26 s for revision 5) plus a release package. The user is away and asked you to continue to
the end without stopping and without asking questions. Decide yourself, record decisions, commit and push after
every step (private repo github.com/chrisgleissner/sid-noel, no attribution lines in commits).

Read first, in this order:
1. `docs/DIRECTION.md`: user verdicts and binding direction (music, picture, copyright: public-domain melodies
   only).
2. `docs/PROGRESS.md`: milestone checklist and log; the last log entries tell you where things stand.
3. `docs/STATE.md`: technical state (stream format, renderer, uPic engine, SIDWave workarounds).
4. `music/ROADMAP.md`: region table of the cycle. `docs/briefs/regions.md`: how regions are composed.
5. `~/.claude/CLAUDE.md` and `/home/chris/.agents/memories/c64-cross-firmware.md` for hardware rules.

Binding rules:
- Work fully autonomously and make all decisions like a principal engineer (user). Never ask; record decisions
  and their reasons in the docs.
- Never use or switch the outlet "Mickey" (formerly "C64"). No power cycle, reboot, flash, outlet switching or
  saving configuration to flash. RAM-only configuration changes, restored afterwards. Hardware lock
  `/tmp/sid-noel-c64u.lock` (the capture scripts take it).
- All playback, hardware testing and recordings on the C64 Ultimate (C64U) only (user, 2026-11-29); do not use
  the Ultimate 64. Everything essential on 8 UltiSIDs; socket SIDs 9/10
  optional.
- Never wait on process-name patterns (no `pgrep -f`, no `ps | grep`); wait on a PID or a sentinel file. No
  sleep-polling; use background tasks and their notifications, or Monitor.
- `codex exec` must be launched with `< /dev/null`. Delegation: Codex only for the simplest tasks, Sonnet for
  standard, Opus for the hardest (composition, picture).
- Never publish anything publicly; the user uploads the video.
- Commit and push often, and update `docs/PROGRESS.md` and this file at every milestone.

Pipeline (commands):
- Build music: `.venv/bin/python music/cycle.py` (whole cycle to `build/master.yaml`) or `music/cycle.py N` (one
  region to `build/region-NN.yaml`).
- Harmony check: `.venv/bin/python tools/analyze_score.py build/master.yaml`.
- Render stream: `TRACE_TIMEOUT_MS=15000 node tools/render_stream.mjs build/master.yaml -o build/cycle.reu
  --window-bars 4 --pre-bars 2 --post-bars 2 --voice-delay $(cat build/voice-delay.txt) --stats
  build/cycle-stats.json`
- Host preview: `.venv/bin/python tools/preview.py build/cycle.reu -o build/cycle.wav --seconds <s>`
- uPic scene image: `.venv/bin/python art/upic_build.py build/cycle.reu build/upic/scene.reu` then
  `native/upic/build.sh build/upic/scene.reu build/upic/scene.prg`
- Hardware capture: `.venv/bin/python capture/upic_play.py --reu build/upic/scene.reu --prg build/upic/scene.prg
  --seconds <s> --video --output capture/out/upic/<name>`, then `capture/upic_check.py` and
  `capture/upic_export.py` (see docs/STATE.md, uPic section). Verify audio by correlating the capture's
  log-energy envelope with the host preview (whole run at least 0.8).

State at 2026-11-29 22:30: five background agents were running when this was written. Four were composing
regions 2-3, 4-5, 6-7 and 8-9; one was working on the uPic fire round 3 and the REU layout. They commit their
own files as they go. Check `git log` and `music/regions/NOTES-r*.md` to see how far each got.

Update 23:20: all regions done and rendered to build/cycle.reu (render it again if build/ was cleaned). Agents
running: fire/window/captures (Opus), release exporter capture/release_export.py (Sonnet), test infrastructure
(Sonnet). Window feedback: blue-hour evening, moon backlighting trees.

Update 23:40: adversarial reviews running (docs/reviews/: render-fidelity, composition-r01-r05,
composition-r06-r10). Next: Fable 5.2 agents (Agent model "fable") refine the regions from those reviews toward the
character map and contrast goal in music/ROADMAP.md (user request). The 4.5 h master capture waits for the
final music.

Update 00:10: reviews done (docs/reviews/). Four Fable agents are refining regions 1-3, 4-5, 6-7 and 8-10 per
docs/briefs/refine.md. Region 7 must be the loudest and most moving climax. Repo is PUBLIC; CI must be green
with at least 90% coverage and a Codecov upload (CODECOV_TOKEN secret). After the refinement: rebuild the cycle,
render, re-review, then the uPic scene and the 4.5 h C64U master capture, then capture/release_export.py.

Auto-continuation: the live session has a recurring cron job (minutes 17 and 47 every hour) that resumes the
work after token exhaustion. If the session itself ended, start a new session with this prompt.

Update 08:10: scene ready (build/upic/scene.reu with old cycle music; rebuild with the final music). C64U lent
to session c64bridge-8c until 11:00. The master capture needs host load < 4: wait for all renders, and ask
sessions c64bridge-8c and farwater-6f (cross-session messages) to throttle; send them "capture starting/done".

Update 13:05: the C64U is back with sid-noel. Before 13:00, 9 SID/mixer settings were found changed by an
unknown session (addresses collapsed to $D400, mirroring on, split off, pans swapped). c64bridge-8c restored
them in RAM (diff 0 against its 08:08 snapshot). Before every capture, read back the SID addressing and
mixer settings and compare them with the expected baseline (UltiSID 1 $D400, UltiSID 2 $D420, sockets
$D440/$D460, range split 1/4, mirroring disabled); abort the capture on any difference.

Update 2026-11-30 evening: the C64U is in use by the user's 1541ultimate session (user). Do not touch it.
Before any capture, ask that session (cross-session message) for a free window, and wait for its release.

Remaining work, in order (current as of 2026-11-30 evening):
1. Music: regions 1-10 are refined and committed. Build the cycle (`music/cycle.py`), render it with the
   self-verifying renderer (fidelity gate must pass, 0 sustain raises), check `dead.py`-style silent voices,
   loudness per 8 s (Region 7 loudest, peak < 0.95) and the loop join (Region 10 into Region 1).
2. Rebuild the uPic scene with the final `build/cycle.reu` (`art/upic_build.py`, `native/upic/build.sh`). The
   scene itself is done: fire glitch fixed (512 KB REU boundary), blue-hour window with moon, solid frame,
   bauble glints.
3. When the C64U is free (ask the session that holds it) and host load is below 4: verify the C64U SID and mixer
   config against the baseline, run a 120 s verification capture, then capture a full music cycle with trim
   margin into `capture/out/upic/master/`. Leave `--samples` at zero so REST memory reads stay outside the
   capture. For both runs, use `capture/upic_check.py <capture>/frames --strict --report <capture>/check.json
   --palettes <capture>/palettes.npy`, then `tools/check_capture.py <capture> --reference <matching-preview.wav>`.
   Require every raster pixel and fire replay step to pass, zero transport gaps, and zero flagged late picture
   finishes. Use the frame count in the final REU header and the exact PAL cadence to select the export range.
4. Export with `capture/release_export.py` (true 50.1245 Hz rate, A/V sync): the 4 h 26 min 20 s YouTube master
   (6 x the cycle), the single-cycle edition and a thumbnail. The chapters in docs/YOUTUBE.md assume the
   music starts at its original opening. For that opening, capture through the first wrap and the end of
   the next cycle, then trim the earlier footage.
   Use `--verify` to check every exported video timestamp and every audio join. Verified repeated exports reject
   a trim that needs silence padding. Select exactly one stream cycle for the sixfold export. Review the
   envelope offsets in the sync sidecar and run the capture audio checks against the matching emulation.
5. `tools/package_release.sh` for the release package; finish docs/REPORT.md (remove TODO(final) markers).

Update 2026-12-03: capture baseline comparison now runs under both device locks before uploads. The build
monitors the final raster line of every picture, and strict scene validation fails on any corrupt frame or
fire replay gap. The C64U at 192.168.1.146 did not answer stock or TRX status probes. Awaiting availability.
Render and host validation logs are under `build/final/`. The console came online for a 120 s reference probe
with 6,015 clean pictures and no lost packets. SID settings were applied in RAM and restored. The user reports
another LLM now owns the console. Wait for release before the next hardware operation.

Update 2026-12-03 12:20: HARDWARE HOLD by the user: do not use any physical device until the user says so.
The ecru session has released the C64U, but it still runs ecru's RAM-loaded 3.15a test firmware. Before the
probe, ask the user whether to power cycle through the dedicated C64U outlet (REST poweroff first, automatic
startup verified, never Mickey) to return to the normal firmware.

Update 2026-12-03 13:20: host work is complete (see docs/REPORT.md). When the user lifts the hold and has
decided on the power cycle, run `capture/final_run.sh probe`, then `master` (about 90 minutes, quiet host),
`export` and `package`, finish the hardware `TODO(final)` items in docs/REPORT.md and the listening gate, and
replace the draft release (a new rc via `tools/github_release.sh` if anything changed). The user publishes.

Update 2026-12-03 20:00 (usage limit stop): the master recording is done: capture/out/upic/final-20261203-1751-b/master (270,008 frames,
5,387 s, C64U firmware 1.2.1, 0 bad frames, 0 replay mismatches, 0 late IRQs, settings restored). 11 video
packets and 1 audio packet were lost before reaching the host socket (socket drop counter 0), so 11 frames
were dropped, 6 inside the selected cycle. capture/repair_capture.py (uncommitted tests pending) rebuilt
them in capture/out/upic/final-20261203-1751-b/master-repaired (exact static picture, fire and palette; snow, candles and lamps held for one
frame; one 4 ms audio packet crossfaded). The repaired capture passes upic_check --strict (270,019 frames,
0 bad, 0 gaps). Next: tools/check_capture.py on master-repaired with build/final/full-cycle-reference.wav,
then `capture/final_run.sh export` with the run dir pointing at master-repaired (MASTER=master-repaired), add a test for repair_capture.py, run ./build.sh ci, document the repair in docs/REPORT.md, then
package and a new draft rc via tools/github_release.sh. The 60 s probe and export smoke test passed
(capture/out/upic/final-20261203-1751-b/probe-export.mp4).

Update 2026-12-04 00:40: the user skipped the composition review gate and chose a 4K UHD master (3840x2160,
picture x8 nearest-neighbour, centred). The 4K export of the repaired master (lost frames repeat the previous
frame, as c64stream does) runs in capture/out/upic/final-20261203-1751-b/export (log 6x.log): one encode of
the cycle, repeated six times, also kept as the single-cycle edition, with --verify. When it exits,
build/final/finish-export.sh (started detached) checks frame counts, runs the exported-cycle audio checks,
writes spot frames, the release package and SHA256SUMS, and writes export/FINISHED (0 = ok) and
export/finish.log. Remaining after that: read finish.log and 6x.sync.json (verify, verify_single), fill the
last TODO(final) items in docs/REPORT.md (file sizes, checksums, 4K encoding), update docs/YOUTUBE.md if
needed, create a new draft rc with tools/github_release.sh, commit and push.

Update 2026-12-04 09:40: the work is done. Deliverables are in capture/out/release/ (4K six-repeat master,
single-cycle edition, thumbnail, SHA256SUMS, sync sidecar, release package) and in the draft pre-release
1.0.0-rc2. Nothing remains except the user's upload and publishing the draft.

The current candidate is `build/final/scene.reu` and `build/final/scene.prg`. Verify against
`build/final/candidate.sha256`. Its full score and stream checks passed. Use `--temporary-baseline` with the
candidate if the bench's SID addressing or mixer differs from the project's settings. The capture command
reads the current values, applies and verifies the requested baseline in RAM, and verifies restoration
when it exits. Use a fresh output directory for every try.

## State 2026-12-04 evening: second release round

Code done and host-verified (docs/REPORT.md, "Second release round"): snow in front of the firs, new snow
physics, opening title (`capture/intro.py`), CRT export with the intro. Remaining, all on the C64U once it is
free and at the playback baseline:
1. Build `build/final/scene.reu` and `scene.prg` from the current tree (`art/upic_build.py`,
   `native/upic/build.sh`), update `build/final/candidate.sha256`.
2. `capture/final_run.sh probe`, look at the snow (`capture/upic_check.py` reports `snow_on_firs_pixels_mean`).
3. `capture/final_run.sh master`, repair if needed, then `export` (exact edition with the intro) and `crt`
   (CRT edition with the intro), checksums, `capture/out/release/`, docs, a new draft rc. Never publish.

## State 2026-12-06: revision 5 (traditional recomposition)

Read first: `docs/DIRECTION.md` ("Revision 5"), `docs/briefs/recompose-traditional.md`, `docs/reviews/timbre-lab.md`,
`music/ROADMAP.md` (revision 5 table) and `music/regions/NOTES-r*.md`.

- The user rejected the 1.0.0 music ("too weird", "trying too hard"). All regions except 3 and 4 were recomposed or
  fixed (1, 2, 5, 6, 8, 10 rewritten; 7 timbre fixes; 9 plain hymnal harmony). Regions 3 and 4 are unchanged.
  The cycle is about 44.6 minutes (44 min 34.4 s, 134,052 frames in `build/cycle-stats.json`).
  The six-repeat master length of 4 h 26 min 20 s (and the 1.0.0 export in `capture/out/upic/final-20261205-rc8`)
  is obsolete; the revision 5 export (`capture/out/upic/final-20261206-rc10/export-crt`) is 4 h 27 min 26 s.
- Tree lights (1.0.1, faster in 1.0.2): 56 LEDs (2 pixels wide since 1.0.2) on two channels, four colours. Each glow
  lasts 256 frames (5.1 s); each channel's palette entry repeats after 512 frames (10.2 s, measured on the C64U),
  one glow for each of its two colours, so one LED glows once every 10.2 s (20.5 s until 1.0.2). Dark LEDs in
  entry 1, colour
  switched while a channel is dark (`art/upic_build.py` `place_leds`/`led_string`, `native/upic/effects.s`
  `led_switch`). Palette grade (1.0.2): `source_grade` relights the painting (its warm light divided out, firelight
  the only light: amber near it, the same warm light further away; warm ivory wax, warm grey stone, evergreen needles),
  one palette entry per material role (`upic_scene.fit_palette`), flame entries 8-11 on the fire ramp, and
  `grade` (no chroma gain, mid-tone lift 0.06). Review: `docs/reviews/picture-1.0.2/`. Song skip: `native/upic/keys.s`, `skip.s`. The committed scene outputs
  in `art/out/upic/` must be rebuilt with the final cycle.
- Revision 5 is rendered (a full render of `build/cycle.reu` was running when this was written; check
  `build/cycle-stats.json`: `windowsVerified` true, 0 discrepancies, and note `frames`).
- Next steps, in order, as in `docs/HANDOVER-FINAL-RUN.md` (its length constants and file names refer to the 1.0.0
  render; use the new values):
  1. `.venv/bin/python tools/check_attacks.py build/cycle.reu` (0 findings) and `./build.sh ci`.
  2. Set `CYCLE_FRAMES` in `art/snow_model.py` and `art/snow_weather.py` to the `frames` value from
     `build/cycle-stats.json`; copy `build/cycle.reu` to `build/final/`; render the host references
     (`proof-reference.wav`, `full-cycle-reference.wav`, cycle seconds plus about 17).
  3. Weather table and scene rebuild: `art/snow_weather.py`, `art/upic_build.py`, `native/upic/build.sh`,
     tests, `build/final/candidate.sha256`.
  4. Probe on the C64U (`capture/final_run.sh probe <run>`), then master, CRT export (the YouTube upload), spot
     check, pixel-exact export, release package, release. Hardware rules in `AGENTS.md` apply (C64U only, never
     Mickey, lock `/tmp/sid-noel-c64u.lock`).
  5. (Done 2026-12-06) Fill every TODO-CYCLE in `docs/YOUTUBE.md`, `README.md`, `docs/DIRECTION.md`, `music/ROADMAP.md` and this file
     from the final cycle length and the export's sync sidecar.

## State 2026-12-10: release 1.0.2 (branch `release-1.0.2`)

Read `docs/briefs/release-1.0.2.md`, `docs/DIRECTION.md` "Release 1.0.2" and the PROGRESS log first. User goal:
continue until the 1.0.2 release is published and the YouTube master is ready for the user to upload.
Remaining, in order: (1) SIDWave 0.12.0 release and the main sidwave checkout rebuilt; (2) composer phase 2 (14
carols) with the review principles; (3) move `music/digi.py` from the `build/digi.json` bridge to SIDWave sampler
voices / `sidwaveSamplerEvents`, encode `samplerWrites` as `$FD` records in `tools/render_stream.mjs`, remove the
bridge; (4) picture iteration 5 (tree depth), scene rebuild; (5) full render, CI green, set cycle constants
(HANDOVER-FINAL-RUN.md steps), host references; (6) C64U probe, full recording, checks, CRT export (6 cycles),
single cycle, thumbnail, README screenshot; (7) version 1.0.2, docs, release notes, package, checksums, PR, GitHub
release (publishing authorised by the user, 2026-12-10).

## State 2026-12-13 (later): calmer candles

The user found the candles of that build too hectic (a flicker on every frame, even in still air). Commit adf0748:
a slow sway (5.1 s) and a flicker only in a draught; the height no longer follows the fire level. Candidate
`build/final103/candles4/hw6`; recorded in `capture/out/upic/candles4/master`; the CRT export goes to
`capture/out/upic/candles4/export-crt/`. The `candles3` export was stopped and is superseded.
Done: the export passed all checks (823,752 frames, audio/video sync PASS); the upload kit is
`capture/out/upic/candles4/export-crt/youtube-upload.txt` and `docs/YOUTUBE.md`. Remaining: the user uploads and
merges PR #5. Announcement drafts are local in `build/final103/candles4/announcements.md`.

## State 2026-12-13: candles and colour after the review of the scene-fix video

The user found the candles nearly still, their bodies no longer breathing with the fire, and the room brown. Fixed
on the same branch (commits 9baae5c, 60c48db): a slow sway per flame and a still-air flicker (6502 and model),
larger sway and height steps, wax in flame orange and firelight, a larger candle glow, a brighter room and orange
lit tones. Candidate `build/final103/candles3/hw5`; recorded on the C64U in `capture/out/upic/candles3/master`
(277,564 frames, 0 bad, 24 network-lost frames repaired in `master-repaired`); the CRT export runs into
`capture/out/upic/candles3/export-crt/`. The earlier scene-fix export (`capture/out/upic/scenefix-final`) is
superseded. Remaining: finish the export, update docs/YOUTUBE.md and the PR, the user uploads and merges.

## State 2026-12-12: scene fixes after 1.0.2 (branch `scene-fix-after-1.0.2`)

The picture and animation fixes A, B, B2, C and F0 (`docs/RELEASE-NOTES-1.0.2.md`, "After 1.0.2 (unreleased)") are
committed on the branch, one commit per fix plus follow-ups; the music is unchanged. The candidate for the C64U run
is `build/final103/scene-fix/hw3` (scene.reu, scene.prg, sidnoel.cfg, references linked from `build/final103`).
F1/F2 were dropped at the user's request. Remaining: record and export on the C64U, open the PR against main; the
user watches the video and merges.

## State 2026-12-11 (evening): updated 1.0.2 build released

After the user reviewed the first export, Hark! was recomposed, the We Wish You arpeggios were made lighter, and
the picture went through three rounds (candle shading, flame mask, steady fire back wall, calmer motion). The
updated candidate `build/final103` (build id 6d3223fd) was recorded, exported and packaged in
`capture/out/upic/final-20261211-103/` (artefacts and checksums: `docs/REPORT.md` "Artefact locations"). The tag
1.0.2 and the GitHub release assets point to this build. Remaining: the user uploads the new video
(`docs/YOUTUBE.md`, "Replacing the first upload"), removes the old one, and merges PR #4. Announcement drafts are
local only in `build/final103/announcements.md`.

## State 2026-12-11: release 1.0.2 final run finished

Steps (1) to (6) of the list above are done. The candidate (`build/final102`, build id db83fd15) was recorded on the
C64U, exported and packaged in `capture/out/upic/final-20261210-102/`; checksums are in `docs/REPORT.md` "Artefact
locations". Two one-frame glitches (frames 115901 and 168684) appeared in the master. Their cause is not known; frame
168684 lies in the exported cycle and was replaced by a repeat of the previous frame. Remaining: the user watches the
video, merges the PR (`build/final102/pr-body.md`) and publishes the release (`build/final102/release-body.md`, with
the package zip). Nobody has listened to the music; subjective review is open.
