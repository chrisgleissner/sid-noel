# uPic engine

A full-frame 384×256, 16-colour picture engine for the C64 Ultimate (PAL, 64 MHz
turbo registers), with the SIDNOEL REU music stream and the animated fireplace scene.
It sits beside the multicolour engine in `native/`, which it does not change.

## Credit

The uPic picture mode and its display technique are **Aleksi Eeben's**
([Upic](https://csdb.dk/release/?id=263889)): the VIC display is switched off, so the
whole visible area is border, and the CPU at turbo speed writes the border colour once
per pixel in step with the raster beam. The exact one-dot pixel pitch at 64 MHz (an
immediate-operand load, patched before each line, in every eighth byte column, so that
16 pixels take 126 CPU cycles = 2 PHI2 cycles) and the raster-IRQ viewer structure are
also his.

`resident.s` is an independent 64tass implementation written from the published
timing description in the ultimate-uci-oscar64 `docs/UPIC_MANUAL.md` (sections 4-5).
No source code was copied from that library or from mandelbrot-upic; both are GPLv3,
and this repository has no licence that would allow GPLv3 code to be merged in.

## Files

| File | Content |
| --- | --- |
| `upic.s` | Loader (KERNAL on): REU and UCI checks, release search and REU load (as `native/player.s`), palette save, ENV3 test, PAL check; then copies the resident block to `$ED00` |
| `resident.s` | Renderer generator, raster IRQ (picture, then one music frame), REU music stream, UCI (blocking and per-frame), stop and palette restore |
| `effects.s` | Scene: fire video texture, candles, snow, tree lamps, per-frame palette |
| `snow_low.s`, `snow_draw.s`, `snow_draw_b.s` | Snow helpers and drawing code, copied to free RAM by `resident_init` |
| `u1test.s` | U1 feasibility variant (`SIDNOEL_UPIC_TEST=1`): palette command traffic and a timed 512-byte fetch in the hook |
| `build.sh` | `native/upic/build.sh IMAGE.reu [OUT.prg]` |

The scene image and its generated tables (`build/upic/scene_tables.s`) come from
`art/upic_build.py`. The PRG must be built after the image, because the loader checks
the image's build and graphics IDs.

## Frame schedule (PAL, 312 lines × 63 PHI2)

- Raster IRQ at line `$17`. Picture rows 0-255 on lines `$19`-`$118` (stream rows 9-264).
- Hook after the picture: one music stream frame (REU page fetch when needed), counters.
- Main loop in the remaining vertical blank: choose the fire frame, push the 16-colour
  palette (`$04 $52`), fetch the fire columns and candle patches from the REU, restore,
  move and draw the snow, update the lamps, collect the palette reply. Work stops at
  line `$0C`; a picture that interrupts the work is counted.
- The palette is pushed at the start of the vertical blank, so the firmware applies it
  before the next picture in almost every frame.

## Memory

`$0200` header copy, `$0240` variables, `$0280` effect counters, `$0340` telemetry,
`$0400-$08FF` snow save list and flakes, `$0900` lamps and candles, `$0952` snow weather,
`$0966-$09FF` and `$0A00-$0BFF` snow code, `$0C00` low block (palette, UCI buffers, snow and fire tables),
`$1000-$CFFF` picture, `$E000` renderer, `$E990` snow code, `$EA00` music ring (even page), `$EC00` nybble table,
`$ED00` register tables and resident code. Read telemetry with
`capture/upic_play.py`. REST memory reads stall the CPU for DMA and displace the
uPic picture, so captures read telemetry only before and after recording.

The full memory map and the snow design are in `docs/TECHNICAL.md`.
