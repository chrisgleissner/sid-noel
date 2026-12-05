# AGENTS

## Purpose

"Christmas After Dark": a 45-minute circular, carol-driven Christmas composition for ten SIDs, played natively from
the REU on the C64 Ultimate (C64U), with a full-frame uPic fireplace animation. Deliverables: the on-device
program (PRG, REU image, configuration), a 4 h 26 min 20 s YouTube video (six repeats of the cycle, uploaded by the
user) and a release package. Private repository, github.com/chrisgleissner/sid-noel.

Priority order:

1. `docs/DIRECTION.md` is the source of truth for user verdicts and artistic direction.
2. Everything essential must sound complete on the 8 UltiSIDs; socket SIDs 9 and 10 are optional.
3. Only public-domain melodies. Never publish anything; the user uploads.
4. Keep host tooling testable on CPython; hardware drivers stay thin.

## Repo map

- `music/`: score generation (`cycle.py` builds the whole cycle to `build/master.yaml`), `regions/` (one module
  per region, score data), `kit.py`, `instruments.py`, `ROADMAP.md` (region table).
- `tools/`: `render_stream.mjs` (SIDWave master score to ten-SID register stream), `preview.py` (host emulation),
  `analyze_score.py`, `beating_check.py` (near-unison beating between voice pairs in a stream), `package_release.sh`, and the check modules (`audio_checks.py`, `stream_checks.py`,
  `video_checks.py`, `score_checks.py`, `check_capture.py`).
- `art/`: uPic scene source and build (`upic_build.py`). `art/out/` holds committed scene products.
- `native/`: 6502 sources (player, uPic engine), `native/upic/build.sh`, `sidnoel.cfg`.
- `capture/`: hardware drivers and capture/export scripts (C64U only). `capture/out/` is not committed.
- `tests/`: pytest suite, `tests/fixtures/` (small committed inputs), `conftest.py`. See `docs/TESTING.md`.
- `docs/`: direction, progress, state, handover, report, briefs. See the doc map below.
- `build/` is the gitignored artefact directory (hence the wrapper is `build.sh`, not `build`).

## Commands

```bash
./build.sh install          # venv + dev dependencies
./build.sh lint             # ruff, node --check tools/*.mjs, bash -n on shell scripts
./build.sh test             # pytest, everything except hardware and capture markers
./build.sh coverage         # pytest with branch coverage (coverage.xml)
./build.sh render           # music/cycle.py then tools/render_stream.mjs -> build/cycle.reu (needs ../sidwave, node)
./build.sh preview          # host emulation of build/cycle.reu -> build/cycle.wav (--seconds N)
./build.sh package          # tools/package_release.sh (needs build/upic/scene.{reu,prg})
./build.sh ci               # the single local gate: lint + tests
./build.sh ci --hosted      # what .github/workflows/ci.yml runs (no render/capture/hardware/slow tests)
./build.sh clean            # remove build/, dist/, coverage output, caches
```

`make <target>` forwards to the same script. Build commands for the uPic scene image, native PRG and hardware
capture are in `docs/HANDOVER.md` (Pipeline).

CI: `.github/workflows/ci.yml` runs `./build.sh ci --hosted` on push to main, pull requests and manually.
The repository is public, so hosted minutes are free. Coverage must stay at or above 90%.

## Binding rules

These are user rules. Keep them complete.

- Never use or switch the outlet "Mickey" (formerly "C64"). No power cycle, reboot, flash, outlet switching or
  saving configuration to flash. RAM-only configuration changes, restored afterwards. Hardware lock
  `/tmp/sid-noel-c64u.lock` (the capture scripts take it).
- All playback, hardware testing and recordings on the C64 Ultimate (C64U) only (user, 2026-11-29); do not use
  the Ultimate 64. Everything essential on 8 UltiSIDs; socket SIDs 9/10 optional.
- Never wait on process-name patterns (no `pgrep -f`, no `ps | grep`); wait on a PID or a sentinel file. No
  sleep-polling; use background tasks and their notifications, or Monitor.
- `codex exec` must be launched with `< /dev/null`. Delegation: Codex only for the simplest tasks, Sonnet for
  standard, Opus for the hardest (composition, picture).
- Never publish anything publicly; the user uploads the video.
- Commit and push often, and update `docs/PROGRESS.md` and `docs/HANDOVER.md` at every milestone.

Also read `~/.claude/CLAUDE.md` (C64U power control) and `/home/chris/.agents/memories/c64-cross-firmware.md`
before any hardware step.

## Hardware workflow (C64U only)

1. Check that nobody else is using the C64U and that no flash is active. Take the lock
   `/tmp/sid-noel-c64u.lock` (the capture scripts do this).
2. Build `build/upic/scene.reu` and `scene.prg`, then run `capture/upic_play.py` (see docs/HANDOVER.md), with
   `capture/upic_check.py` and `capture/upic_export.py` afterwards.
3. Verify audio by correlating the capture's log-energy envelope with the host preview (whole run at least 0.8),
   zero missing video frames, zero packet loss.
4. Restore any RAM configuration change. A restart needs the current task's authorisation and the dedicated C64U
   outlet only, never Mickey.

`./build.sh` and the test suite never touch hardware. Tests that do are marked `hardware` and excluded.

## Testing expectations

- `./build.sh ci` must pass before a change is called done. It is the single gate; hosted CI runs the subset
  `./build.sh ci --hosted`.
- Pytest markers: `slow`, `render` (needs the local sidwave checkout and node, or pyresidfp), `capture`
  (needs a real capture directory, `SIDNOEL_CAPTURE`), `hardware` (never in CI). Details, fixtures and entry
  points: `docs/TESTING.md`.
- Test pure functions and file-format checks before anything that needs a device. Add a regression test with
  every bug fix in `tools/` or `music/`.
- Music and picture quality are judged by the composition review gate in `docs/PROGRESS.md`, not by tests.

## Commit rules

- Commit and push after every step, own paths only:
  `git commit -m "..." -- <paths> && git pull --rebase --autostash && git push`.
- Several agents work in this tree. Never `git add -A`, never commit or revert another agent's files.
- No attribution lines (no Co-Authored-By, no generated-by footer). Plain, factual commit messages.
- Large artefacts (`build/`, `*.reu`, `*.wav`, `*.mp4`, `capture/out/`) stay out of git.

## Doc map

- `docs/DIRECTION.md`: user verdicts and binding direction.
- `docs/PROGRESS.md`: milestone checklist and log, including the composition review gate.
- `docs/STATE.md`: technical state (stream format, renderer, uPic engine, SIDWave workarounds).
- `docs/HANDOVER.md`: paste-in prompt for a new session; pipeline commands; remaining work.
- `docs/REPORT.md`: final report.
- `docs/TESTING.md`: test layout, markers, fixtures.
- `docs/YOUTUBE.md`: video master, title, description, credits.
- `docs/briefs/`: task briefs (regions, animation, art, native, refinement).
- `docs/reviews/`: adversarial reviews (render fidelity, composition) when present.
- `music/ROADMAP.md`, `music/VOCABULARY.md`: region table and musical vocabulary.
