# Testing

Entry points (run from the repository root with the project venv, `.venv/bin/python -m ...`):

| Purpose | Command |
| --- | --- |
| Install dev tools | `uv pip install --python .venv/bin/python -e '.[dev,render]'` (`render` adds pyresidfp and scipy) |
| Lint | `.venv/bin/ruff check .` |
| Host tests with coverage gate | `.venv/bin/python -m pytest -m "not slow and not render and not capture and not hardware"` |
| Everything runnable locally | `.venv/bin/python -m pytest` (adds the second build, the node render of region 1 and the reSIDfp preview; needs `/home/chris/dev/c64/sidwave`, node and pyresidfp, else those tests skip) |
| Check a hardware capture | `.venv/bin/python tools/check_capture.py capture/out/upic/<name> --reference build/<preview>.wav [--mp4 file.mp4]` (exit 0 pass, 1 fail, 2 nothing checked) |
| Same through pytest | `SIDNOEL_CAPTURE=capture/out/upic/<name> SIDNOEL_REFERENCE=build/<preview>.wav .venv/bin/python -m pytest -m capture` |
| Check a rendered image | `.venv/bin/python tools/stream_checks.py build/cycle.reu --stats build/cycle-stats.json` |
| Check near-unison beating | `.venv/bin/python tools/beating_check.py build/cycle.reu [--from S --to S] [--max-seconds X]` (exit 1 only when `--max-seconds` is exceeded) |

Markers: `slow`, `render` (sidwave/node/pyresidfp), `capture` (real capture directory), `hardware` (C64U, never in CI).
The coverage gate (`--cov-fail-under`, in `pyproject.toml`) applies to the default selection. The default run builds the
whole cycle in a temporary directory (about 15 s) and never writes to `build/`.

Layout: `tests/` (tests), `tests/fixtures/synth.py` (synthetic streams, audio, frame sequences and MP4s with
injectable defects), `tests/fixtures/carols.json` (golden carol intervals; regenerate deliberately with
`python tests/test_carols.py --update`). Check code: `tools/score_checks.py`, `stream_checks.py`, `audio_checks.py`,
`video_checks.py`, `check_capture.py`.
