# Christmas After Dark

[![Latest release](https://img.shields.io/github/v/release/chrisgleissner/sid-noel?label=release)](https://github.com/chrisgleissner/sid-noel/releases/latest)
[![Download](https://img.shields.io/badge/download-christmas--after--dark.zip-brightgreen)](https://github.com/chrisgleissner/sid-noel/releases/latest/download/christmas-after-dark.zip)
[![CI](https://github.com/chrisgleissner/sid-noel/actions/workflows/ci.yml/badge.svg)](https://github.com/chrisgleissner/sid-noel/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/chrisgleissner/sid-noel/graph/badge.svg)](https://codecov.io/gh/chrisgleissner/sid-noel)

A 45-minute circular Christmas composition for ten SIDs, built around public-domain carols, with a full-frame
fireplace animation.

## Run it yourself, step by step

You do not need to build anything or know how to program.

**What you need**

- A **Commodore 64 Ultimate**. It is the only machine this was tested on. (An Ultimate 64 may work; untested.)
- A TV or monitor in **PAL** (50 Hz) mode, with sound.
- A **USB stick** (or SD card) and a computer to copy files onto it.
- Physical SID chips are **not** needed.

**Steps**

1. On your computer, download
   [christmas-after-dark.zip](https://github.com/chrisgleissner/sid-noel/releases/latest/download/christmas-after-dark.zip).
2. Unzip it (on most systems: right-click the file and choose "Extract"). You get a folder called `sid-noel`
   with `sidnoel.prg`, `sidnoel.reu`, `sidnoel.cfg` and a `README.md`.
3. Copy the whole `sid-noel` folder to the top level of your USB stick. Do not rename the folder or the files.
4. Safely eject the stick, plug it into the C64 Ultimate and switch the machine on.
5. Open the Ultimate menu and its settings (F2), and set:

   | Menu | Setting | Value |
   | --- | --- | --- |
   | C64 and Cartridge Settings | RAM Expansion Unit (REU) | Enabled, 16 MB |
   | C64 and Cartridge Settings | Command Interface | Enabled |
   | U64 Specific Settings | System Mode | PAL |
   | U64 Specific Settings | CPU Speed | 64 |
   | U64 Specific Settings | Turbo Control | C64U Turbo Registers |

   The sound chip settings are in `sidnoel.cfg`; the program loads them itself.
6. In the Ultimate file browser, open your USB stick, then the `sid-noel` folder.
7. Select `sidnoel.prg` and choose **Run**. Loading takes a moment, then the fireplace appears and the music starts.
8. Sit back. It repeats every 45 minutes until you reset the machine.

**If something does not work**

- The program shows a message and stops: check the settings in step 5, and that the folder is called `sid-noel`
  and contains all three files.
- No picture or a garbled picture: make sure the machine is in PAL mode and the CPU speed and turbo settings are set.
- No sound: check the volume of your TV and of the C64 Ultimate audio mixer.

More detail, including the full sound chip settings, is in the `README.md` inside the zip.

## About

It runs natively on the C64 Ultimate (C64U) from the REU with no host attached, and loops
seamlessly. Eight SIDs are the UltiSIDs; the two socket SIDs add optional width and echo, so the piece is complete
without physical chips.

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
  and runs a snow simulation: 104 flakes in four depth layers carried by wind, eddies and flutter, with weather that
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

This section is for developers; to just play it, see [Run it yourself](#run-it-yourself-step-by-step). CI (`.github/workflows/ci.yml`) runs the host gate on every push and pull request.

## Deliverables

- A release package: `sidnoel.prg`, `sidnoel.reu`, `sidnoel.cfg`, a user README and `SHA256SUMS`
  (`./build.sh package`).
- A YouTube video of 4 h 30 min 17 s (six repeats of the cycle) captured from the hardware.

## Layout

- `music/`: score generation and regions. `tools/`: renderer, preview, checks, packaging.
- `art/`: uPic scene. `native/`: 6502 player and uPic engine. `capture/`: hardware capture scripts.
- `tests/`: pytest suite. `docs/`: direction, progress, state and testing notes. Start with `AGENTS.md`.

## Credits

- uPic technique (full-frame animation by REU-streamed bitmap and colour data): Aleksi Eeben.
- Carols are traditional and in the public domain; the arrangements are original.
- Playback target: Ultimate 64 / C64 Ultimate by Gideon's Logic.
