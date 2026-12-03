# Christmas After Dark

[![CI](https://github.com/chrisgleissner/sid-noel/actions/workflows/ci.yml/badge.svg)](https://github.com/chrisgleissner/sid-noel/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/chrisgleissner/sid-noel/graph/badge.svg)](https://codecov.io/gh/chrisgleissner/sid-noel)

A 45-minute circular Christmas composition for ten SIDs, built around public-domain carols, with a full-frame
fireplace animation. It runs natively on the C64 Ultimate (C64U) from the REU with no host attached, and loops
seamlessly. Eight SIDs are the UltiSIDs; the two socket SIDs add optional width and echo, so the piece is complete
without physical chips.

## Deliverables

- A release package: `sidnoel.prg`, `sidnoel.reu`, `sidnoel.cfg`, a user README and `SHA256SUMS`
  (`./build.sh package`).
- A YouTube video of 4 h 26 min 20 s (six repeats of the cycle) captured from the hardware.

## Build and run

Requirements: Python 3.12 or newer, Node 20 or newer, and for the full render a sibling checkout of SIDWave
(`../sidwave`, or set `SIDWAVE_DIR`). The uPic image and native player also need 64tass
(see `native/upic/build.sh`).

```bash
./build.sh install     # virtual environment and dev dependencies
./build.sh ci          # lint and tests: the local gate
./build.sh render      # compose the cycle and render the ten-SID register stream to build/cycle.reu
./build.sh preview     # host emulation to build/cycle.wav
./build.sh package     # release package
```

Playing on a C64U (copy `sidnoel.prg`, `sidnoel.reu` and `sidnoel.cfg` to the device and run the PRG) is described
in the README inside the release package. CI (`.github/workflows/ci.yml`) runs the host gate on every push and pull request.

## Layout

- `music/`: score generation and regions. `tools/`: renderer, preview, checks, packaging.
- `art/`: uPic scene. `native/`: 6502 player and uPic engine. `capture/`: hardware capture scripts.
- `tests/`: pytest suite. `docs/`: direction, progress, state and testing notes. Start with `AGENTS.md`.

## Continuing the work

To continue in a new Claude Code session started in this directory, paste this prompt:

```text
Continue "Christmas After Dark" in this repository. Read docs/HANDOVER.md first: it holds the binding rules,
the pipeline commands, the latest "Update" lines and the remaining work in order. Then read the last entries of
docs/PROGRESS.md and check git log for what changed since. Work autonomously to the end: the final music,
the full-cycle C64U master capture, the six-cycle YouTube export, the release package and docs/REPORT.md. Decide
yourself and record decisions in the docs. Use tokens sparingly: at most one Opus agent at a time, Sonnet for
everything else, short reports. Commit and push to main after every step and keep CI green. Before using the
C64U, check that no other session holds it.
```

docs/HANDOVER.md is updated at every milestone, so the prompt above stays valid.

## Credits

- uPic technique (full-frame animation by REU-streamed bitmap and colour data): Aleksi Eeben.
- Carols are traditional and in the public domain; the arrangements are original.
- Playback target: Ultimate 64 / C64 Ultimate by Gideon's Logic.
