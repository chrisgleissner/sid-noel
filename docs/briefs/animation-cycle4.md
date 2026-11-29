# Brief: animation cycle 4, converter quality (Codex)

Same repository, ownership and hardware rules as `docs/briefs/animation-engine.md` (lock file, no power, flash,
outlets or flash saves, RAM-only config with restore, never wait on process-name patterns, no commits).

Cycle 3 got the mood right: a dark cabin, firelight on the floor, denser snow. The engine and timing remain
excellent. Review of the frame at 30 s:

- The coarse checkerboard dither (2x1 multicolour pixels) dominates walls, mantel, rug and surround. It looks like
  a texture laid over everything, not like light.
- The tree is brown: its green body is lost. Lights are tiny dots.
- Candle bodies are flat light-grey blocks; wax should read as warm cream, lit from the flame.
- The fireplace surround reads as grey dotted outlines.

## Direction

1. Replace the hand-built ramps with an optimising converter: for every 4x8 multicolour cell, choose the three cell
   colours (screen RAM nibbles and colour RAM, with the global background) and the pixel indices that minimise a
   perceptual error measured on a display model: 4x nearest-neighbour upscale followed by a mild Gaussian blur
   (about how a viewer sees the 4K YouTube video), in a perceptual colour space (CIELAB or OKLab). Use error
   diffusion or a blue-noise threshold within the cell only where it lowers the display-model error, and
   simulated annealing or several restarts over the cell colour choice. Constrain colours so animated regions
   share cell colours with their frames.
2. Region weighting: higher weight for the tree (green body must survive), candles, fire, window, faces of the
   chairs; lower weight for deep shadow, which may stay flat black or dark brown.
3. Candles: cream wax (for example yellow and white ordered at fine scale, or light grey with yellow), warm side
   facing the flame, sprite flames as in cycle 3.
4. Hires option: test whether hires bitmap (320x200, two colours per 8x8) for selected static regions (stone,
   mantel edge, window frame) improves the display-model error; mixed mode per region is acceptable if the engine
   can switch modes with raster splits that stay stable with the music IRQ (you found FLI unstable; a few splits
   per frame may still be safe). Measure before adopting.
5. Keep cycle 3's grade, motion, snow, embers, lights and timing proof.

Report display-model error (OKLab ΔE mean on blurred upscale), SSIM, speckle count, for cycles 1-4. Verify on the
C64U (PAL 120 s, NTSC 20 s), zero missed frames or late music IRQs. Artefacts in `capture/out/anim4/` with a
four-way still at 30 s and the source painting next to it. Report under 50 lines.
