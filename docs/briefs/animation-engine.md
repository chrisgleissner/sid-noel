# Brief: filmic 50/60 Hz fireplace animation (Codex)

Repository `/home/chris/dev/c64/sid-noel`. Read `docs/STATE.md` (Native and Visual sections), `art/README.md`,
`native/player.s`, `capture/play.py`. You own `native/`, `art/`, `capture/` and the Native/Visual sections of
STATE.md. Do not edit `music/` or `tools/`. Hardware rules as in `docs/briefs/native-player-proof.md`: lock file
`/tmp/sid-noel-c64u.lock`, never power cycle, reboot, flash, touch outlets or save config to flash; RAM-only
config changes, snapshot and restore. Never wait on process-name patterns (no pgrep -f, no ps|grep); wait on a
PID or a sentinel file. Do not commit.

## What the user asked for (verbatim intent)

No borders around the picture. Gently changing colours in the fire, the Christmas lights and the outdoor scenery.
Flickering fire, flickering candles, falling snow, glistening tree lights. Real image changes that give the scene a
gentle movement, not only colour changes. No visible repetition, especially in the falling snow. 50 Hz (PAL) or
60 Hz (NTSC) animation that looks as if someone filmed a real Christmas scene, not a chunky animation: aim for
some of the most fluent animation ever shown on a C64 screen.

## Constraints

- Music has priority: the REU stream IRQ must never be late (keep the existing timing counters). Music runs at
  50.1245 Hz on both PAL and NTSC; animation runs at the video frame rate (50 Hz PAL, 60 Hz NTSC), raster-synced.
- The C64 Ultimate runs at 64 MHz with C64U Turbo Registers (already used by the player). Measure what this gives
  you: CPU writes per frame, and REU DMA throughput in turbo (is it still one byte per 1 MHz cycle?). Design from
  measured numbers and record them in STATE.md.
- REU budget: 16 MB. The music stream will be at most 6 MB. Move the music stream offset if graphics need more
  than 1 MB below it; the header has graphics offset and length fields. Tell me the new layout and I will adapt
  the renderer (or make the offset a renderer option yourself in a separate helper; do not edit tools/).
- Release must still run on an Ultimate 64 (turbo via its own turbo register mode); verify on the C64U only.

## Design direction (adjust where measurements say otherwise; explain deviations)

1. Borders: the video edition will crop to the 320x200 picture, so the YouTube video has no border. On hardware,
   keep the border colour equal to the picture's edge tones and check whether the C64U/U64 video settings can
   crop or hide the border; report. Opening the top/bottom border with sprites is optional.
2. Temporal stability first: no dither shimmer. Use fixed screen-space dither thresholds (blue noise or ordered)
   with hysteresis, so a pixel only changes when the underlying image really changes. Fix the cycle-3 base image:
   deep shadows become calm (few colours, little dither), the tree regains its green, gradients stay in light
   falloff areas (fire glow, candle halos, rug, mantel).
3. Fire: render an offline fire simulation shaped by the source painting's flame mask, at high resolution, then
   quantise it with the stable dither into the fire cells. Generate enough frames (minutes) and play them as a
   video texture: jump between frames whose distance is small, chosen by a long-period PRNG, so the sequence never
   visibly loops. Cross-check: no jump is visible at 50 fps.
4. Fire light on the room: precompute several lighting levels for the area lit by the fire (mantel, stones, floor,
   rug, chair edges) and select the level per frame from the smoothed fire brightness, with dissolve masks so the
   light breathes rather than steps.
5. Candles: three flames with independent, noise-driven sway and flicker, plus a soft halo that follows the flame
   intensity. Sprites are a good fit for sub-cell motion; bitmap is fine if it looks better.
6. Snow in the window: procedural particle system, three or more depth layers (size, speed, brightness),
   sub-pixel positions, wind gusts from slow noise, varied flake drift; masked by the window frame and the chair;
   long-period PRNG so it never repeats. Snow settling on the sill is optional.
7. Outdoor scenery: slow colour drift of sky and snow light (minutes scale), using dissolve masks for transitions.
8. Tree lights: each light has its own incommensurate phase and period, smooth intensity steps through a colour
   ramp (use dither patterns for intermediate levels), occasional glints. Gentle, not disco.
9. NTSC: verify 60 Hz animation by switching the C64U to NTSC in RAM config (restore afterwards).

## Verification and deliverables

- `capture/play.py --video` run of at least 120 s on the C64U with the current `build/ref.reu`: zero missing video
  frames, zero late music IRQs, measured per-frame CPU and DMA budgets.
- `capture/out/anim/`: a lossless 50 fps clip (cropped to 320x200, scaled x4 with nearest neighbour) and an MP4
  preview, a contact sheet of 16 consecutive frames from the fire, the snow and the tree, and a per-region
  temporal flicker metric (fraction of pixels changing per frame in static areas must be about zero).
- Report under 50 lines: files, commands, measured budgets, verified results, remaining weaknesses.

Work in cycles: get the engine and one element (snow or fire) right on hardware first, then add the rest.
