# Handover: final run to the YouTube video and release 1.0.0 (2026-12-05, 11:45 UTC)

Read `AGENTS.md` and `~/.claude/CLAUDE.md` (C64U power rules: never switch any outlet, no reboot, no flash) first.

## User's standing instructions

- Do not stop until the YouTube video is ready, verified and the release 1.0.0 is created.
- Do not skip tests or checks. Minimise tokens: use Codex Luna 6 (`codex exec -m gpt-6-luna ... < /dev/null`)
  for mechanical, fully specified steps with exact commands and acceptance checks, and verify its output; Opus only
  for hard reasoning. No Fable. Short replies.
- Order (user, 11:40): master -> CRT export (the YouTube upload) -> spot check -> hand the file to the user ->
  then the pixel-exact export with its format checks -> release package -> release 1.0.0.
- Never wait on process-name patterns; wait on a PID, a file or a background-task notification. No sleep loops.
- Commit: `git commit -m "..." -- <paths> && git pull --rebase --autostash && git push`; never `git add -A`; no
  attribution lines.

## State

- Music recomposed (all ten regions; reviews in `docs/reviews/recompose-*.md`). SIDWave player bug fixed
  (sidwave #89, release 0.11.1; `../sidwave/sidwave` built from main). Final render `build/cycle.reu` at 11:07:
  135,476 frames, windowsVerified true, 0 discrepancies. Check the composer's last commit message: it states
  whether `build/cycle.reu` matches the committed music. If it does not, re-render first (`docs/HANDOVER.md`,
  "Pipeline"; about 40 min) and check `build/cycle-stats.json` (windowsVerified true, discrepancies 0) and
  `.venv/bin/python tools/check_attacks.py build/cycle.reu` (0 findings).
- A 60 s C64U probe with the previous render passed every check (capture/out/upic/final-20261205-pre).
- The scripts read the cycle length from the stream; `art/snow_model.py` and `art/snow_weather.py` hold
  `CYCLE_FRAMES` = 134972 and must be set to the new length (135476) before the weather table and tests.
- The c64bridge-99 Claude session is waiting to use the C64U after the master recording. When the master
  stage has finished, send it "free" (SendMessage to `uds:/run/user/1000/cc-socks/3910890.sock`); if it is using
  the device when you need it, send "need it back" and wait for "released".
- sidwave side tasks (not blocking): release run 47511059517 re-run through npm trusted publishing (check
  `npm view sidwave dist-tags`, GitHub Release `sidwave@0.11.1`); PR #91 was merged before 3 checks finished
  (run 47514498336) - confirm they passed; if one failed, fix it on main.

## Steps (from /home/chris/dev/c64/sid-noel)

0. The composer confirmed (commit e87c5f8) that `build/cycle.reu` matches the committed music exactly. Not yet
   run on this final state, do it first: `.venv/bin/python tools/check_attacks.py build/cycle.reu` (must report
   0 findings) and `./build.sh ci` (must pass, coverage >= 90%). If either fails, fix before continuing.

1. Length constants: set `CYCLE_FRAMES = 135476` in `art/snow_model.py` and `art/snow_weather.py` (take the
   number from `build/cycle-stats.json` "frames").
2. References (about 30 min, in the background):
   `cp build/cycle.reu build/final/cycle.reu`;
   `nice .venv/bin/python tools/preview.py build/cycle.reu --seconds 135 -o build/final/proof-reference.wav`;
   `nice .venv/bin/python tools/preview.py build/cycle.reu --loop --seconds 2730 -o build/final/full-cycle-reference.wav`
   (cycle seconds + about 17).
3. Weather and scene: `.venv/bin/python art/snow_weather.py`;
   `nice .venv/bin/python art/upic_build.py build/cycle.reu build/upic/scene.reu`;
   `native/upic/build.sh build/upic/scene.reu build/upic/scene.prg`;
   `.venv/bin/python -m pytest -q` (all pass); `cp build/upic/scene.reu build/upic/scene.prg build/final/`;
   rewrite `build/final/candidate.sha256` with the new scene.reu/scene.prg hashes and the unchanged sidnoel.cfg
   line. Commit the source changes (snow constants, tests if touched, art/out/upic outputs, docs).
4. Probe (5 min): `RUN=capture/out/upic/final-20261205-rc7; LOAD_LIMIT=8 capture/final_run.sh probe $RUN`.
   Every line PASS; report.json end: overruns 0, late_irq 0, snow_skipped 0, fire_skipped 0; check.json
   bad_frames 0; audio missing 0.
5. Master (about 2 h): `capture/final_run.sh master $RUN` (run in the background). Must pass its checks. If
   network gaps: `capture/repair_capture.py`, then `MASTER=master-repaired` for the exports (docs/STATE.md).
   Then tell c64bridge-99 "free".
6. CRT export (the upload, about 2 h, real time in OBS; host must be quiet):
   `capture/final_run.sh crt $RUN` -> `$RUN/export-crt/christmas-after-dark-6x.mp4`, single cycle, thumbnail,
   SHA256SUMS. Frame counts are checked against 6 x cycle frames.
7. Spot check of `export-crt/christmas-after-dark-6x.mp4` (user requirement): screenshots and 3 s audio samples at
   fixed intervals covering every song across the whole video (at least one per region per cycle pass,
   e.g. every 90 s, plus the loop seams and the intro). Check: no black/corrupt/duplicated frames, picture
   matches the scene, audio non-silent where the score is not silent, no clipping, no clicks or dropouts, A/V
   sync at the seams. Write `capture/out/.../spot-check.md` with the findings and send the user a few
   screenshots plus the result. Then give the user the file path; the user checks and uploads it.
8. Pixel-exact export: `capture/final_run.sh export $RUN` (its format and frame checks must pass).
9. Release: `capture/final_run.sh package $RUN`; update the release folder, `docs/YOUTUBE.md` (upload filename,
   duration), `docs/REPORT.md`, `docs/PROGRESS.md`, README (durations, flake counts). Create GitHub release
   `v1.0.0` (user asked for release 1.0.0) with the release package zip and SHA256SUMS; video files are not
   attached (too large; the user uploads to YouTube).
