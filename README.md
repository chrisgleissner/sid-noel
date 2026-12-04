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

## How it works

- **Music.** Ten regions of carol arrangements, written as Python scores, are rendered offline into a stream of
  SID register writes, one list per video frame, and stored in the REU. On the C64 a small player sends one frame
  of writes to the ten SID chips 50 times a second. Every sound comes from the C64's own sound chips.
- **Picture.** 384 x 256 pixels in 16 freely chosen colours, drawn with Aleksi Eeben's uPic technique: the normal
  display is off, and the CPU at 64 MHz changes the border colour once per pixel in step with the TV beam.
  The 16 palette colours are set through the C64U's command interface every frame, which animates the firelight,
  tree lamps and the dusk outside without redrawing pixels.
- **Animation.** In the pause between two pictures the C64 streams the next fire frame from a pre-rendered video
  texture (random segment order, so it never loops, plus a slow burn over minutes), moves the candle flames,
  and runs a snow simulation: 96 flakes in four depth layers carried by wind, eddies and flutter, with weather that
  changes over minutes and leans gently towards heavier snow in fuller passages of the music.
- **Memory.** The picture takes 48 KB of the C64's 64 KB, so music, fire frames, palettes and tables live in the
  16 MB REU and are copied in by DMA as needed. Code fills the gaps, including the RAM under the switched-off ROMs.
- **Verification.** The snow code is proven equal to a Python model in a 6502 emulator, and every frame of the
  hardware recording is checked against what the program must have drawn.
- **Video.** The C64U's video and audio streams are recorded losslessly, checked, given a 12-second title
  sequence, scaled to 4K at the true PAL rate of 50.1245 frames per second, and optionally passed through a CRT
  look with the c64stream OBS plugin.

The full explanation, with the memory maps, the frame schedule, the snow physics and the checks, is in
[docs/TECHNICAL.md](docs/TECHNICAL.md).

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
