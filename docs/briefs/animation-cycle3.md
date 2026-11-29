# Brief: animation cycle 3, photographic look (Codex)

Same repository, ownership and hardware rules as `docs/briefs/animation-engine.md` (lock file, no power, flash,
outlets or flash saves, RAM-only config with restore, never wait on process-name patterns, no commits).

Cycle 2 removed the speckle but swung too far: the frame at 30 s is flat and cartoon-like. Brown fills the whole
room, the fireplace surround is a light-grey slab, and the night atmosphere is gone. The target remains a scene that
looks filmed: a dark cabin at night, lit mainly by the fire and candles, with soft light falloff, deep shadows and
a glowing blue window. Keep everything that worked: pines and snowy ground in the window, sprite candle flames,
warm tree lights, embers, zero missed frames.

## Direction

1. Grade before converting. Most of the room sits near black, dark brown or dark grey. Light falls off smoothly
   around the fire, the candles and the window. The stone surround is dark, lit only at its inner edges. Use
   source C's lighting as the reference, darker rather than brighter.
2. More colour resolution. Evaluate multicolour FLI (colour RAM per cell, screen RAM per raster line via $D011
   per-line badlines, or at least every second line) driven from the 64 MHz turbo CPU. Find out on hardware
   whether turbo-mode I/O writes are exact enough for FLI raster timing (VIC-II still runs at 1 MHz), and measure
   it. FLI gives smooth gradients without speckle, which is what a filmed look needs. If FLI cannot be made
   reliable with the music IRQ and the animation, use the best fallback you can measure (for example a
   colour-per-two-lines scheme, or a sprite underlay/overlay for gradient regions) and explain why.
3. Dithering: ordered patterns only inside gradients, mixing two neighbouring colours of a luminance ramp;
   flat regions stay flat; no isolated pixels (keep your speckle metric at 0) and keep luma MAE near cycle 1
   (0.05) or better. Report both metrics, plus SSIM on a blurred comparison.
4. Motion: a stronger flame simulation (tongues that rise, split and fade), visible firelight breathing on the
   floor, rug, mantel underside and chair edges, more snow in the window (three depths, the near layer larger
   and faster), slow drift of the moonlight. Tree lights and candles as in cycle 2.

Verify on the C64U (PAL 120 s, NTSC 20 s) with zero missed frames or late music IRQs. Deliver the same artefacts
in `capture/out/anim3/`, with a three-way still comparing cycles 1, 2 and 3 at 30 s. Report under 50 lines,
including the FLI timing findings.
