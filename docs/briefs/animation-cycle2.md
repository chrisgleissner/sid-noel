# Brief: animation cycle 2, picture quality (Codex)

Same repository, ownership and hardware rules as `docs/briefs/animation-engine.md` (lock file, no power, flash,
outlets or flash saves, RAM-only config with restore, never wait on process-name patterns, no commits).

The engine from cycle 1 is a solid base: raster-synced 50/60 Hz, zero missed frames, static pixels stable.
The picture itself is now the weakness. Review of `capture/out/anim/fireplace-lossless.mkv` (frame at 30 s):

1. Noise. Walls, mantel, floor and the sky are covered in scattered single-pixel speckle (black, brown, orange,
   blue). It reads as dirt, not as light. This is the first priority.
2. Window: the sky is a noisy blue/black mix; the pines and snowy ground of the source are gone; snowflakes are
   few, small and hard to tell apart from the sky noise.
3. Tree: no readable silhouette; lights are green speckles instead of distinct warm points of light.
4. Candles: pink blobs; flames have no teardrop shape; bodies should read as cream wax.
5. Fire: colours are good, but the motion is small. Flames should rise and lick, with occasional rising sparks.
   The fire light on mantel, floor and rug should breathe visibly.

## Direction

- Base image: edge-preserving smoothing of the source (bilateral or mean-shift) before quantisation; large calm
  regions. Dither only in real gradients, with structured patterns (2x2/4x4 ordered) that mix two adjacent ramp
  colours; no isolated pixels in flat regions. Choose per-cell colours to keep edges (mantel, stone, chair,
  window frame, tree outline). Add a speckle metric (isolated pixels in flat regions) next to the luma MAE and
  drive it close to zero.
- Fine detail layer: consider hires sprites (multiplexed; you have the CPU budget) for snowflakes (1-px and 2-px
  flakes at three depths), candle flames, tree-light glints and sparks. Two-pixel horizontal steps of multicolour
  bitmap make slow motion look jerky; sprites move per pixel.
- Window: smooth vertical sky gradient, pine silhouettes and snowy ground from source C, clearly visible snow
  with varied size, speed and drift, and slow moonlight drift.
- Tree: dark green body with readable outline; about 25 warm lights (yellow, orange, white, a few red), each with
  its own slow twinkle and a soft glow; a star glint at the top.
- Candles: cream wax, teardrop flames (white core, yellow, orange tip), sway, breathing halo.
- Fire: larger motion amplitude in the simulation (rising tongues, turbulence), rare sparks, stronger visible
  light breathing on the room, still temporally stable.

Prioritise in the order above. Verify on the C64U as before (PAL 120 s, NTSC 20 s): zero missed frames or late
music IRQs. Deliver the same artefacts in `capture/out/anim2/`, plus a side-by-side still (cycle 1 vs cycle 2)
and a 2x zoom crop of each animated region over 8 consecutive frames. Report under 50 lines.
