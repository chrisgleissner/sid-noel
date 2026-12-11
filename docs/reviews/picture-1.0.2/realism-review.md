# Realism review of the fireplace scene (release 1.0.2 final capture)

Independent visual review, 2026-12-11. Material: the raw hardware capture
`capture/out/upic/final-20261210-102/master-repaired/frames/` (277,593 frames at 50 Hz, 92.5 min, with
`palettes.npy`) and the CRT export `export-crt/christmas-after-dark-single-cycle.mp4`. Every frame of the capture
was scanned for the measurements below. Coordinates are capture-frame pixels (384 x 272; picture row = y - 8).
Evidence images are in `realism/`.

The scale is photographic/filmic realism: 10 = could be mistaken for graded film footage at this resolution,
5 = clearly a drawn picture with some convincing parts. It is not a grade of the picture as C64 art, where it
would score much higher.

## Summary

**Overall: 5 / 10.** The still parts (mantel, chairs, throw, tree form, composition, warmth) are convincing and
the picture is temporally clean (no pixel outside the animated areas changed in 277,593 frames). The realism
is lost in the two things the eye watches: the fire itself and the light it should throw.

Top 5 issues:

1. **The flames read as lava-lamp blobs, not fire.** Large flat cream-white areas (palette entry 11, median
   314 px, up to 996 px) with a 1-2 px orange rim, detached oval droplets, rings with holes, and bases that
   float in front of the logs. Shape topology changes completely within 2 frames (40 ms).
   (`03-`, `05-`, `06-`, `19-`)
2. **The room does not breathe with the fire, and the firebox is black.** The emitted flame light varies by
   x2.8 (min to max; x1.78 between the 5th and 95th percentile), but only entry 7 responds: 3,280 px (3.3 % of
   the picture) and a luminance swing of x1.17. The mean room luminance differs by 1.9 % between the lowest and
   the highest fire. The firebox back wall, its sides and the logs, which would be the brightest lit surfaces,
   are static near-black. (`01-`, `02-`)
3. **Candles** (partly in progress): flat bodies, box-shaped flames, a uniform random walk with no rest
   position (14.5 image changes per second, all 32 images used equally), static blotchy halos, and flame colours
   that pulse with the hearth because they share entries 8-11. (`10-`, `12-`)
4. **Measurable repetition in the fire.** A periodic pulse of exactly 32 frames (0.64 s) and its harmonics carry
   about 20 % of the flame-area variance, and 19 % of the time the fire shows exactly the frame it showed 7.68 s
   earlier (short cycles in the segment graph).
5. **Posterized, hard-edged tone shapes and stray pixels.** The back wall above the mantel, the candle halos,
   the rug's light pool and the firebox band are flat shapes with sharp borders; five single entry-7 pixels
   flicker with the fire in dark areas; the static dot lattice around the moon reads as frozen snow.
   (`17-`, `18-`, `21-`, `23-`)

## Measurements from the 50 Hz capture

| Quantity | Result |
| --- | --- |
| Static picture stability | 0 changed pixels outside fire, candles, window and tree in all frames. Entries 0-6 never change. |
| Fire frames | 1,020 distinct firebox images, a new one every frame; each shown about 279 times in 92.5 min. |
| Fire animated area | x 112-276, y 106-185 (the firebox opening extends to x of about 300). |
| Fire periodic lines | Flame area (entries 10+11) spectrum: 1.5625 Hz line 141x the local background, 10.9 % of variance; 0.781 Hz 5.1 %; 3.125 Hz 2.2 %; 0.39 Hz 1.7 %. Autocorrelation at lag 32 frames 0.27, at lag 16 -0.05. |
| Fire loop recurrence | Share of frames identical to the frame N steps earlier: 256: 10.8 %, 384: 19.3 %, 640: 14.7 %, 768: 14.3 %, 1024: 13.9 %. Most common recurrence gap 384 frames (7.68 s). Example from the start of the capture: segment labels 1-11-19-1-11-19-1-9-15-1-9-15. Only 197 distinct runs of four segments occur among 2,168. |
| Flame rise | Median 3 px per 2 frames (about 75 px/s), spread 0-8 px. Plausible for the scale. |
| Flame size | Entries 10+11: 319 to 1,786 px (5th-95th percentile 473-1,212). |
| Firelight entry 7 | (178, 98, 57) at the lowest level to (212, 114, 64) at the highest; 41 distinct colours. Correlation with flame area 0.81 at lag 0 and -1 frame, falling on both sides: in sync. Largest step 4.6 % per frame. |
| Slow burn | Per-minute mean of entry 7 luminance 119.3-126.3 (about +/-3 %), pattern repeats every 21.8 min. Too small to see. |
| Flame entries vs level | Luminance ratio high/low: entry 8 x1.12, 9 x1.15, 10 x1.08, 11 x1.14 (core 255,214,144 to 255,249,230). |
| Candles | 32 images each, each used 3.1-3.5 % of the time. Median hold 2 frames, 14.2-14.7 changes/s. Flame centroid moves +/-0.4 px, tip 4 rows, area 27-42 px. The three candles are independent (coincident changes 8.3 %, as expected by chance). Halo pixels never change. |
| Tree LEDs | 14 + 14 lit single pixels; fade period 1,024 frames (20.5 s), one step every 2 frames, largest step 2.6 luminance units; peak (255, 236, 190). Switches touch at most 28 px, in 0.39 % of frames. |
| Outdoor light | Entry 14 luminance 16.5-22.5, entry 15 83.5-106.7, period about 21 min, smooth. |
| Snow | No window image ever repeats (277,591 distinct of 277,593; the 2 repeats are the substituted frames). Flake pixels 20-129 per frame; per-minute mean 42-101 (x2.4 density variation). Displacement over 0.2 s: haze/far 1-3 px down (5-15 px/s), middle about 6 px (30 px/s), near 11-12 px (55-60 px/s); sideways within +/-2 px (wind below 10 px/s), mean drift changes sign between epochs. |
| Tone | Raw frame: mean luminance 44.5 of 255, 53 % of pixels below 32, 5.6 % true black. Export: mean 40.0, 55 % below 32. Room mean RGB (71, 42, 21), R/B 3.3. Thirds: left 36, middle 62, right 36. |

## Grades per part

### Fire: 4 / 10

- **Shape 3.** Flat cream-white interiors without internal structure, a thin orange outline, round droplets that
  detach and hang (`05-fire-zoom-frame-50000.png`: three ovals above the flames; `06-`: at the largest fire, frame
  162, a white ring with a hole). Real flames are translucent, brightest near the fuel, tapering to orange and
  dark red tips, with streaky vertical structure.
- **Motion 5.** A new frame every 1/50 s and a plausible rise speed, but the shapes do not persist: in
  `03-fire-strip-frames-50000-step2.png` a broad two-tongue flame becomes a thin wisp in 0.44 s. Real tongues keep
  their identity for 0.2-0.5 s while stretching.
- **Colour temperature 6.** The ramp (dark red, orange, amber, yellow-white) is right. The core is too white
  and too large for a log fire; a wood fire of this size is mostly orange-yellow.
- **Looping 4.** See the measurements: a 0.64 s pulse and 7.68 s exact repeats. A viewer who watches the fire for
  a minute can learn the cycle.
- **Flame-to-log contact 4.** Flames sit on the log silhouettes as stickers. The logs do not brighten under
  the flames; 1,060 of 3,630 pixels in the log zone never leave the three darkest entries. The left flames start
  in front of the long log, not from its top edge.
- **Embers 6.** The ember bed is the best part: speckled, 2.3 % of its pixels change per frame, hot count 36-232.
  It is a uniform flat wedge with no hotter and cooler zones and no ash.
- **Light it casts 2.** None inside the firebox: the back wall is one flat dark tone (`07-fire-time-average`),
  and the lighter textured strip at x 277-300 (the part of the opening outside the fire texture) is static and
  exists only on the right.
- In progress: the dark-brown band behind the flames (frame 50104 against 50190,
  `23-firebox-dark-brown-patch-frames-50190-50104.png`): a hard-edged rectangle from x 112 to 276.

### Firelight on room surfaces: 3 / 10

- Entry 7 covers the mantel's lower edge and top highlights, the hearth lip, a blob on the rug, the right
  chair's edge and a star on the tree (`02-firelight-entry7-map-frame-50000.png`). Everything else is static.
- Lowest against highest fire (`01-low-vs-high-fire-frames-11015-94.png`): the fire changes from a few orange
  wisps to a white mass, and the room looks the same. Room mean luminance 45.2 against 46.1.
- Falloff with distance in the still is good (bright centre, dark corners, 62 against 36). The falloff of the
  *flicker* is wrong: it is all or nothing by pixel, so the rug blob pulses while the rug around it stays fixed.
- Shadows: there are no cast shadows that would move with the fire (chair legs, tree pot, mantel underside),
  and the candles cast no shadow or pool on the mantel.
- Timing is correct: in sync within one frame.

### Candles, flames and halos: 3 / 10 (in progress: cylindrical shading, flicker bounding box)

- Bodies are flat rectangles of one colour with no top rim, wick, melted pool or translucent glow under the
  flame (`12-candles-mantel-zoom-frame-50000.png`).
- The flame is a rectangle: an orange block with a yellow column on its right side
  (`10-candle-right-all-distinct-images.png`). The 32 images differ little, and the right candle leans right in
  all of them.
- Motion: a uniform random walk over 8 sway x 4 height positions (`candles` in `native/upic/effects.s`: sway
  moves with probability 1/4 and height with 1/8 per frame, no pull to the centre). A candle in still air
  stands almost still, drifts slowly and jitters only in a draught. Here every state is equally likely.
- Flame colour is coupled to the hearth level (entry 11 luminance 218-249). The candle flames get whiter when
  the hearth flares.
- Halos are static two-tone blotches with hard, ragged edges, and they do not respond to the flame.

### Mantel: 7 / 10; stone and hearth: 6 / 10

- The mantel has convincing grain, a knot and a lit lower edge. It lacks the candles' light pools and contact
  shadows, and its front face has the same brightness along its length.
- The stone jambs and the hearth front are textured but low in contrast. The inner faces of the jambs (facing
  the fire) are not brighter than their front faces. The single entry-7 pixels at (179, 105) and (302, 183)
  flicker alone in dark stone.

### Back wall: 4 / 10

- Above the mantel the wall is two flat browns with hard-edged vertical tongue shapes
  (`18-wall-beams-zoom-frame-50000.png`). They read as stains or as painted flames, not as a soft glow on planks.
  This is the strongest banding in the picture.
- The upper corners and beams are fine.

### Tree: 6.5 / 10; LEDs: 4 / 10 (LEDs in progress)

- Form, layered boughs, black gaps, straw stars and baubles with flame-coloured glints are good
  (`13-tree-led-bright-50400-vs-dim-50920.png`). The bauble glints are the only place where an object visibly
  reflects the fire.
- The tree is lit evenly from the front. The boughs facing the fire (right side) are not warmer or brighter
  than the left side, so the tree does not sit in the room's light.
- Needle texture is blocks of one green with black; acceptable at this resolution.
- LEDs are single pixels with a 20.5 s fade; unlit LEDs stay visible as amber specks. Lit LEDs at (61, 174),
  (64, 160), (74, 160) and (75, 154) are at or below the lowest branches and read as stray dots. Static entry-7
  pixels at (60, 181), (74, 193) and (70, 203), next to the pot, flicker with the fire.

### Chairs and throw: 7 / 10

- Good volume, a believable throw with fringe, and a warm rim on the right chair's fire-facing edge
  (`15-`, `16-`). The left chair is fully static, which is correct for its distance.
- The right chair's seat is as bright as its fire-facing arm; a little more shadow on the far side would help.

### Rug and floor: 5 / 10

- The warm pool is in the right place and its colour is right. It is a flat single-colour blob with a stepped
  border (`17-rug-hearth-zoom-frame-50000.png`), and it is the only part of the floor that flickers.
- No texture change between rug and floor boards in the lit area, no sheen on the boards, no shadow of the
  hearth lip.

### Window and snowy night: static picture 5 / 10, snow motion 7.5 / 10

- Snow motion is the most realistic animation: four depth layers with clear parallax (5 to 60 px/s), near flakes
  2 x 2 px, no repetition, density varying x2.4 over minutes, slight sway
  (`14-window-frame-20000-and-1s-flake-trails.png`). Wind is weak: trails are nearly vertical in both sampled
  epochs. One or two gusts with visible slant per song would add life.
- The static picture is weaker. The moon's halo and the snow field are a regular dot lattice of entry 15 on
  entry 14. In the CRT export it reads as a cloud of frozen snowflakes around the moon
  (`21-crt-export-window-t1000s.png`), which competes with the moving flakes. The moon is a flat disc.
- Night blue against the warm room is consistent and is the only cool area. The glass shows no reflection of
  the fire or the candles, which a dark window in a lit room always has.

### Lamps: no separate grade

The only lamps in the capture are the tree LEDs (graded above). There is no room lamp, which matches the
direction that the fire and candles are the only light sources.

### Dithering noise and temporal shimmer: 9 / 10 temporal, 6 / 10 spatial

- Temporal: perfect outside the animated areas. Inside the firebox the back wall band is the only shimmer
  (in progress).
- Spatial: little dithering is used. Most tone transitions are hard borders between flat entries, which is why
  the picture looks posterized, not noisy.

### Banding: 4 / 10

Back wall, candle halos, rug pool, firebox band, moon. See the parts above.

### Colour cast: 6 / 10

One amber hue for all room materials (palette hues 19-29 degrees for entries 1, 2, 4, 6, 7). This is plausible
for a room lit only by fire, and the wax and the needles separate. Stone and wood are hard to tell apart by
colour.

### Black levels: 6 / 10

53 % of the picture is below luminance 32 and the firebox interior is crushed. The corners may be this dark; the
firebox may not. The export does not lift or crush further (mean 40.0 against 44.5 raw).

### Composition: 7.5 / 10

Balanced: fire in the centre, tree left, window right, chairs framing. The three candles are evenly spaced and
identical, which looks arranged.

## Prioritized fix list

Feasibility refers to the engine as documented: 16 entries with fixed roles, entries 7-15 sent every frame,
a fire texture of 83 byte columns, 1,024 frames in 128-frame segments, and about 300 system-clock cycles of
vertical-blank headroom.

| # | Change | Where | Expected result | Risk | Feasible |
| --- | --- | --- | --- | --- | --- |
| 1 | Make the room mid tones follow the fire level: entries 4 and 6 get a per-level gain of about 0.94-1.06 (a third of entry 7's swing), from the same 64-level table. | `palette_tables` in `art/upic_build.py` (add two columns to `fire`), `palette_compose` in `native/upic/effects.s` (copy two more entries per frame). | 15.6 % of the picture breathes softly instead of 3.3 % sharply. Room luminance swing of about 4 %. | Wax and candle-lit wall pulse slightly with the hearth; the unlit LED colour is derived from entry 4 and must use its mid-level value. About 20 more cycles per frame. | Yes |
| 2 | Widen and smooth entry 7: `GLOW_SPAN` from (0.74, 1.22) to about (0.60, 1.30), and low-pass the level used for entry 7 over 3 frames at build time (store a second, smoothed level per fire frame). | `GLOW_SPAN`, level computation near line 791 of `art/upic_build.py`. | The lit edges swing x1.5 instead of x1.17, without single-frame steps. | Clipping of the red channel at the top: check `hue_safe`. Segment joins need the smoothing to be periodic per segment. | Yes |
| 3 | Give entry 7 a dithered falloff: in the near-fire region dither 7 against 4 and 6 over 15-20 px around the rug pool, the hearth lip, the jamb inner faces and the mantel underside, with a fixed blue-noise threshold. | Region rules and dither in `art/upic_build.py` / `art/upic_scene.py`. | The pool on the rug gets a soft edge and the flicker fades with distance. | Isolated entry-7 pixels flicker: run the despeckle rule of item 6 afterwards. | Yes |
| 4 | Light the firebox: bake a static radial warm gradient on the back wall and the side faces, centred on the flame base (entries 1, 2 and a sparse 4), drawn with a frame-invariant threshold pattern so no pixel switches between frames. Extend it to x 277-300 and mirror the lit side face on the left. | `HearthFire` in `art/upic_fire.py` (`self.base`, `WALL_STEADY`), still for the strip outside the texture. | The firebox reads as a lit cavity; the flames no longer float on black. | The on/off brown band came from a level-dependent wall. Keep the wall independent of the level. Fire frame size must not grow (identical pixels in every frame cost nothing). | Yes |
| 5 | Redraw the flame shading: restrict entry 11 to the lowest third of each tongue (cap its area at about 150 px), let tongues taper through entries 10, 9, 8 with dithered tips, stretch the turbulence vertically (noise scale (12, 11, 5) to about (12, 22, 4)), and remove detached blobs larger than 12 px or living longer than 4 frames. Anchor every flame base on a log top edge. | `HearthFire.__init__` and the render step in `art/upic_fire.py`; `FLAME_POINTS` in `art/upic_build.py`. | Translucent, pointed, streaky tongues instead of white blobs. | Largest visual change of the list; needs a new review pass and a new palette fit. More dither raises the changed-column data per frame: check the REU size and the per-frame copy time. | Yes |
| 6 | Remove single entry-7 pixels: (179, 105), (302, 183), (60, 181), (74, 193), (70, 203). Extend `despeckle` to entry 7 in the near-fire region (a pixel of entry 7 with no entry-7 neighbour becomes the most common neighbour). | `despeckle` call in `art/upic_build.py`; add the count to `leaks.py`. | No flickering stray dots. | None. | Yes |
| 7 | Remove the 32-frame pulse: find the term with a 32-frame period (an advection of `PERIOD_Y` = 128 rows at 4 rows per frame would produce it) and use speeds that do not divide the period, different per noise layer. Add a check: no spectral line of the emission above 5x the local background. | `art/upic_fire.py`; test next to the fire tests. | No regular 0.64 s beat in the flames and the firelight. | Segment end states must still match the keyframes. | Yes |
| 8 | Avoid short cycles: keep the last two segment numbers and, where two successors exist, do not choose the one that was played two or three segments ago. | `fire_choose` in `native/upic/effects.s` (a few bytes and cycles); `fire_sequence` in the model. | Exact repeats at 5.1 and 7.7 s become rare; the shortest loop is 4 segments (10 s) or longer. | Changes the random sequence, so the model and the capture check must be updated together. With 8 segments the fire still repeats within 15-20 s; more variety needs more frames (REU space). | Yes, partly |
| 9 | Candle motion as a mean-reverting walk: move sway towards the centre (3 or 4) with probability 3/4 when it is more than one step away; change sway on 1 frame in 8 and height on 1 in 16; a rare gust (about every 20-40 s) allows the outer positions for 1-2 s. | `candles` in `native/upic/effects.s` (about 10 instructions), same rule in the model. | Flames stand still most of the time and stir now and then. | Small. Timing change in the vertical blank is a few cycles. | Yes |
| 10 | Redraw the candle flame images as a teardrop: 3 px wide bright core (entry 11) at the base, entry 10 body, 1 px entry 9 tip, dark wick pixel, 2 rows of entry 6/7 glow at the top of the wax. Give each candle a different height and lean. | `candle_frames`, `CANDLE_FLAME` in `art/upic_build.py`. | Candle flames with a recognisable shape; the candles stop looking identical. | Overlaps the work in progress on the wax shading. | Yes |
| 11 | Redraw the candle halos and the wall above the mantel as soft gradients: blur the source luminance of the wall region (sigma 6-8 px) before quantisation and dither entries 1 and 2 with blue noise over the whole transition; add a short pool of entry 6 on the mantel under each candle and a 1-row contact shadow. | Wall region in `source_grade` / dither settings in `art/upic_build.py`. | The stain shapes disappear; the candles light the wall and the mantel. | More dither on the wall is visible on the CRT export as grain: check at 4K. Static pixels only, no engine cost. | Yes |
| 12 | Window still: replace the dot lattice around the moon and on the snow field by flat areas and short gradients, using the static entry 3 as the middle tone between entries 14 and 15; give the moon a 1-2 px soft rim. | `blue_hour_window` in `art/upic_build.py`. | Only the falling snow shows dots. | Haze flakes are drawn in entry 3 and vanish on entry-3 areas: keep entry 3 off the sky above the firs. Entry 3 does not follow the outdoor drift (the drift is small). | Yes |
| 13 | Tree side light: weight the needles' warm tips by the firelight map so the right-hand boughs carry more entry 4 and the left side more entry 1; keep LEDs inside the foliage mask eroded by 2 px and remove the four lowest positions listed above. | `source_grade`, `pick_lamps` / `place_leds` in `art/upic_build.py`. | The tree stands in the fire's light; no LED outside the foliage. | Overlaps the LED work in progress. | Yes |
| 14 | Lit logs: top edges of the front logs in entry 8/9 where a flame is above them (within the fire frames), glowing cracks that follow the fire level. | `HearthFire` in `art/upic_fire.py`. | Flames and logs connect. | More changed pixels per frame (copy time, REU size). | Yes, within the copy budget |
| 15 | Slow burn amplitude: `BURN_SPAN` from 12 to about 20, and scale entries 4 and 6 (item 1) with it. | `art/upic_build.py`. | The room is visibly dimmer in the low phases, over minutes. | The flame images do not shrink with the burn level, only their colours; a large span makes a big flame look dim. | Yes, limited |
| 16 | Snow gusts: allow a stronger mean wind target (about 2x) for 3-6 s once or twice per song. | `sn_wind` in `native/upic/effects.s`, `art/snow_model.py`. | Slanted snowfall now and then. | The model and the 6502 code must stay identical (existing test). Cost per frame unchanged. | Yes |
| 17 | Decouple the candle flame colour from the hearth level. | Needs palette entries of its own for the candles. | Candle flames stop pulsing with the hearth. | All 16 entries are in use. A partial measure is to draw the candle flames mostly with entries 9 and 10 and at most 2-3 px of entry 11, whose swing is largest. | No (only the partial measure) |
| 18 | Moving cast shadows and a fire reflection in the window glass. | Would need per-frame pixel changes outside the fire texture or further palette entries. | Shadows that move with the flames. | Not within the copy budget or the palette. A static warm reflection of 6-10 dark px (entries 1, 2) low in the glass is possible. | No (static reflection only) |

Suggested order: 6, 9, 2, 1, 3 (small, low risk, large effect on the room); then 4 and 5 together with 7 and 8
(one rebuild of the fire texture); then 10-13; then 14-16.
