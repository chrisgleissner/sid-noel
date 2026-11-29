# Brief: full-frame uPic fireplace scene with photographic look

User decision (2026-11-29): "I want full frame upic for the scene. I also want a photographic look."
Earlier requirements still hold. There are no borders. Colours change gently in the fire, the Christmas lights and
the outdoor scenery. The fire and candles flicker, snow falls and the tree lights glisten. The motion comes from
real image changes plus gentle palette changes. Nothing may visibly repeat, especially the snow. The animation runs
at 50 Hz and should look filmed, not chunky. The music plays from the REU stream at the same time and always has
priority.

## What uPic is

Aleksi Eeben's uPic is a 384x256 picture mode for the Ultimate 64 family and the C64 Ultimate. It has 16 colours,
and every pixel has its own colour. The VIC display is switched off, so the whole visible area is border. The CPU,
running at turbo speed, writes the border colour once per pixel in step with the raster beam. Read these
references:

- `/home/chris/dev/c64/farwater-hw/lib/ultimate-uci-oscar64/docs/UPIC_MANUAL.md`: the format, the line renderer,
  the raster-IRQ viewer, `uii_upic_irq_hook`, and the 64 MHz and 48 MHz paths.
- `/home/chris/dev/c64/farwater-hw/lib/ultimate-uci-oscar64/include/ultimate_upic_lib.c` and
  `tests/upic_test.c`: a working implementation in Oscar64 C.
- `/home/chris/dev/c64/farwater-hw/lib/ultimate-uci-oscar64/include/ultimate_common_lib.c`: `uii_setpalette`
  and `uii_setpalettecolor`, which send UCI control commands `$04 $52` and `$04 $53` (firmware 3.15 and later).
- `/home/chris/dev/c64/mandelbrot-upic/`: a complete uPic program, including the 48 MHz path.

Key constraints from the manual:
- The renderer is cycle-exact and uses about 82% of each PAL frame. About 18% is left, and the IRQ hook runs in it.
- uPic is PAL only.
- The picture occupies `$1000-$CFFF`, stored column-major: byte column c holds pixels 2c and 2c+1 for rows
  0-255, at `$1000 + c*256`.

## Repository state

Repository: `/home/chris/dev/c64/sid-noel`. Read `docs/STATE.md`, `docs/PROGRESS.md`, `native/player.s`,
`native/build.sh`, `capture/play.py`, `capture/export_animation.py`, `art/animate.py` and `art/README.md`.

The current player is a multicolour-bitmap engine. It has an REU music-stream IRQ, which takes about 426 cycles
per frame at 64 MHz, and raster-synced animation. It is proven on hardware. The music stream format is described in
STATE.md: `(index, value)` pairs per frame, with `$FF` ending a frame and `$FE` marking the wrap. The source
paintings are in `art/source/`; candidate C is the chosen scene.

## Phases (verify each on hardware before the next)

### U1. Feasibility on the C64 Ultimate

- Show a test uPic picture with the raster-IRQ viewer.
- Run the music stream player from the IRQ hook: one stream frame per video frame, REU DMA as now.
- Measure the following:
  - the free time per frame;
  - the hook duration;
  - a 512-byte REU fetch inside the hook;
  - whether the C64U firmware (1.2.1) accepts the palette commands, and how long `$04 $53`/`$04 $52` take
    end to end inside the hook. Can one or a few palette entries change every frame without disturbing the
    picture or the music?
- Capture with `capture/play.py`, adapted to keep the full 384x256 picture area of the 384x272 VIC stream instead
  of cropping to 320x200. Verify zero missing frames and correct pixels at both picture edges.

### U2. Photographic still

- Convert candidate C to 384x256, cropping to the right aspect without distorting it.
- Choose a 16-colour palette optimised for this scene, for example weighted k-means in OKLab. Give more weight to
  the fire, the window, the tree and the candles, and reserve some entries for palette animation (fire glow,
  tree lights, window light).
- Dither with blue noise or error diffusion so the result looks photographic. The dither must stay fixed between
  frames wherever the picture does not change.
- Compare the result with the source using a display-model metric (OKLab ΔE after a mild blur) and SSIM, and look
  at it yourself: it should read like a photo of a dark cabin at night lit by the fire.

### U3. Animation in uPic

- Fire: precomputed frames, played as a video texture without visible loops (jumps between similar frames chosen
  by a long-period PRNG), streamed from the REU into the fire's picture columns inside the hook. Measure that
  this fits in the time budget.
- Firelight on the room through palette changes of the glow entries.
- Candle flicker.
- Snow: a procedural particle system in the window with 3+ depths, wind gusts and masking, and restoration of
  the background under each flake.
- Tree lights: smooth independent twinkle using reserved palette entries plus pixel changes, and glints.
- Outdoor light: slow drift through palette changes.
- If the 18% budget is not enough for everything at 50 Hz, report the measured numbers and propose an approach,
  for example spreading work across frames or using the 64 MHz CPU in the hook. Music and the picture must
  never glitch.

### U4. Integration and proof

- The release PRG loads the REU image as the current player does and runs indefinitely.
- Make a 120 s PAL hardware capture showing zero missed frames, zero late music frames and zero picture
  corruption.
- Export a lossless clip and an MP4 at 384x256 scaled ×4, a still and zoom crops into `capture/out/upic/`.

## Rules (binding)

- Hardware: take the lock file `/tmp/sid-noel-c64u.lock` (play.py does this).
- Never power cycle, reboot, flash, touch smart outlets or save configuration to flash.
- Make RAM-only config changes and restore them afterwards.
- Never wait on process-name patterns (no `pgrep -f`, no `ps|grep`); wait on a PID or a sentinel file. No sleep-polling.
- Do not edit `music/` or `tools/`. Do not commit.
- Keep the current multicolour engine buildable: put the uPic engine beside it (for example `native/upic/`), not
  over it.
- Credit Aleksi Eeben for the uPic technique in `native/upic/README.md`, and use only code whose licence permits
  it. Check the licences in the farwater library and in mandelbrot-upic before reusing code.

## Report

Under 50 lines:
- files changed;
- commands run;
- measured budgets;
- palette-command findings;
- hardware verification numbers;
- your honest visual verdict with still paths;
- remaining weaknesses.
