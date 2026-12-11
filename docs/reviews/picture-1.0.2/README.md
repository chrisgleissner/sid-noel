# Picture regrade 1.0.2: matched comparison with 1.0.1

## Summary

The user's verdict for 1.0.2 is that the scene must be warm and that the fireplace is its only light source.
1.0.1 was too orange. Iteration 2 of 1.0.2 was still too neutral (beige-grey room, floor and chairs). Iteration
3, which is committed here, takes 1.0.1's overall warmth as the reference and removes only its specific faults:

- Lit surfaces have about 1.0.1's hue and 90-110 % of its chroma.
- The floor in front of the hearth is an amber-gold pool with no orange band.
- Walls and shadows are deep warm browns.

The 1.0.2 fixes stay:

- ivory candle wax distinct from the flame;
- flames on the simulation's ramp, with yellow-white cores;
- flame entries confined to the fire;
- the evergreen tree;
- the throw separated from the needle green.

The window is the only cool element.

Iteration 5 (this commit) changes only the tree's tones (see "Iteration 5" below). Iteration 4 changed only the
tree and the left chair, after the user's verdict on iteration 3: the
tree had become spindly and had lost its dark areas, and the left chair showed spurious bright dots. Every other
material is within 0.002 L and 0.001 C of iteration 3 (see "Iteration 4" below).

### Iteration 5: graded tree tones

The coordinator's review of iteration 4 found that the tree read as a two-tone cut-out: 61 % of the foliage
pixels were black and 31 % one flat, fairly light green (57, 81, 26), with no intermediate dark greens. The tree
LEDs were hard to see against that green.

Changes:

- The needle green (entry 5) is fitted on the needles' 40-80 % lightness band instead of the upper 35 %. It is now
  a dark green, (37, 53, 18), close to 1.0.1's role for this entry.
- The tree's lightness contrast in the grade (`TREE_DEPTH`) is 1.3 instead of 0.6, so lit boughs rise above the
  needle green and mix with the warm mid tone (4), and the deepest gaps fall below it.
- The tree region allows the warm dark (1) again, besides black, the warm mid tone and the needle green. The
  foliage mask still covers the whole tree silhouette, so the shade is green mixed with the warm dark, not the
  wall.

Foliage pixels by entry (iteration 4 → iteration 5): black 61 % → 17 %, warm dark 5 % → 46 %, needle green
31 % → 33 %, warm mid tone 1 % → 2 %. The tree now goes from black in the deepest gaps, through a dark olive green
(entries 1 and 5 mixed), to the needle green and warm-lit tips. The LEDs are visible against the darker green.

No palette entry was freed for a second green. Entry 3 looks unused in the still, but the engine draws the dim
snowflakes with it (`haze_c = 3` in `native/upic/effects.s`). Every other entry has a material, fire, LED or
window role. The cheapest candidate would be the dark brown (2), which would remove a tone from the walls and the
chairs. That trade was not made.

The other materials stay within 0.004 L and C of iteration 3 (wall 0.243 / 0.038, chairs 0.314 / 0.055, floor
0.406 / 0.079, whole room 0.304 / 0.053). Tree at mid fire: L 0.256, C 0.043, hue 100 degrees. The furniture
check gives 27 bright isolated pixels (left chair 9, all of them the fabric's dither of entry 2 on 1 or of 1 on 0).
`tree-versions.png` adds iteration 5.

### Iteration 4: tree depth and left-chair dots

**Tree, cause.** The foliage mask (region 4, which may use needle green) was built from green-hued source pixels
dilated by 3 px. The dark shade between the boughs has almost no hue, so it fell outside the mask, into the far
room region, and was drawn in the wall's dark brown (entry 1). Inside the mask entry 1 was also allowed. The
needles therefore kept only their lit green sprigs on a brown background, which reads as a thin tree. 4,000 of
the 6,400 tree pixels used entry 1.

**Tree, change.** The foliage mask is now the tree's whole silhouette: the green-hued pixels (chroma > 0.008,
L > 0.06), opened, closed by 2 px and hole-filled, keeping components of at least 40 px. Region 4 now allows
black, the warm mid tone (4) and the needle green (5) only, so the shade between the boughs is needle green
dithered with black and the tips facing the fire take the warm mid tone. The palette refinement still fits the
darks with the dark brown allowed in the tree, as in iteration 3. Without that, the darks moved darker
(entry 1 from (33, 22, 11) to (28, 18, 11)) and the firebox's upper back wall started to dither between entries 1
and 2 from frame to frame, which grew the fire frames from 4,632 to 6,544 bytes and the graphics by 1.9 MB.

**Left chair, cause.** Three sources, found by rendering every fire level and every 4th LED phase:

- two tree LEDs on the chair back (rows 140-160; the LED exclusion rectangle started at row 160);
- the firelight entry 7 and flame entries left on the chair edge facing the fire (part of the near-fire region),
  which flicker with the fire level;
- single pixels of the light colour 6 and the mid tone 4 dithered into the dark fabric and the throw.

**Left chair, change.** The LED exclusion `LEFT_CHAIR` starts at row 140. The left chair rectangle is in the far
room region, which has no firelight entry. A despeckle pass (`despeckle` in `art/upic_build.py`) replaces a
single static pixel that is more than 0.10 OKLab L lighter than all eight neighbours by the most common
neighbouring colour, in the far room, the chair and the needles. It runs before the LEDs are placed.

**Check.** `leaks.py` now also counts bright isolated pixels on the furniture (both chairs, the throw and the
cushion, without the foliage and the window glass): pixels more than 0.08 L above all eight neighbours in any of
the 64 fire levels x 128 LED phases. Iteration 3 → iteration 4: 54 → 19 on all furniture, and on the left chair
(x < 60) 25 → 6. The 6 that remain are entry 2 on entry 1 (0.09 L apart), the fabric's own dither texture, not
bright dots. The two remaining non-texture pixels (entries 4 and 6) are on the fire-lit right chair.

**Tree numbers** (foliage mask, mid fire): mean hue 103 → 120 degrees (1.0.1: 117), mean L 0.274 → 0.262,
C 0.046 → 0.047. `tree-versions.png` shows the tree at 1.0.0, 1.0.1, iteration 2, iteration 3 and iteration 4
side by side; `left-chair-versions.png` shows the left chair the same way (mid fire, level 29, LED phase 200).

### Root causes of the 1.0.1 orange cast

None of these was a single global setting:

1. **Flame entries in the room.** The "near" region (120 px around the fire, which includes the mantel, hearth,
   floor and parts of both chairs) could use flame entries 8-9 (orange, OKLab chroma 0.18). 4,024 room pixels
   used them. The candle region could use all flame entries, so the wax was drawn 97 % with entries 8-10.
2. **No firelight entry.** Entry 7, the firelight on the room, had been overwritten with the near-white flame
   core. Lit surfaces near the fire therefore had to use flame orange.
3. **Every room entry on one orange hue line.** k-means over the warmly lit painting gave entries 1, 2, 4 and 6
   with hues of 48-73 degrees and chroma rising with lightness. There was no light material colour. The
   refinement turned the needle green into a saturated yellow-green (23, 43, 1).
4. **Flame palette fitted to the painted flames.** The flame entries ended at amber (253, 176, 32), with a jump
   to the cream core. The fire-level gains clipped entry 8.
5. **A global chroma gain of 1.15** on every palette the engine sends.

### What changed

The changes are in `art/upic_build.py` and `art/upic_scene.py`.

- **Source grade as a relighting.** The painting's light is divided out. Each pixel is then lit again by the
  fire, with each pixel's luminance kept:
  - near the opening, amber firelight `FIRE_LIGHT` (1.0, 0.66, 0.37);
  - further away, the painting's own warm light `ROOM_LIGHT` (1.0, 0.75, 0.51).

  The mix is weighted by distance from the fire opening: inverse square, half at 60 px, and shaded above the
  mantel. Room surfaces exclude the needles, the wax, the window, the fire and the green fabrics. On those
  surfaces the hue is pulled halfway towards 50 degrees and chroma is multiplied by 1.2 (`ROOM_HUE`,
  `ROOM_CHROMA`), which gives warm amber-brown at 1.0.1's hue. Lit surfaces get local lightness contrast in
  proportion to their firelight. The grade also sets warm ivory wax (chroma x0.6), warm grey stone (x0.85 away
  from the fire), and evergreen needles (hue towards 143 degrees, chroma x1.3, local contrast). Inside the
  firebox the grade leaves lightness unchanged, so the fire frames are the same as in 1.0.1 (the comparison
  script asserts that the fire levels are identical).
- **One palette entry per material role:**
  - 1, 2 and 4: shadow, dark and mid tones of wood and stone (k-means);
  - 5: the dark needle green, fitted on the needles' 40-80 % lightness band;
  - 6: the light colour of the fabrics and the wax;
  - 7: the firelight, fitted on the brightest warm surfaces near the fire, with its chroma capped at 0.13 so it
    stays amber-gold reflected light and never becomes flame orange.

  The refinement does not move entries 5, 6 and 7. The palette is fitted to a simulated fire frame in the firebox,
  not to the painted flames.
- **Usage rules:**
  - Flame entries 8-11: only the fire, the candle flames and the bauble glints.
  - Firelight entry 7: only near the fire. It is no longer allowed in the firebox, so the flames do not turn
    peach.
  - Needle green: only the needles. The throw and the left chair are excluded from the foliage, and the throw is
    drawn from the warm room tones.
  - Candle region: exactly the stored candle flame patches. In iteration 2 it was wider, so static pixels around
    the patches used flame entries. The candle bodies use the far-room tones, so the middle candle (inside the
    near-fire zone) no longer takes the flickering firelight entry.
  - The needles mix with black, the warm dark and the warm mid tone only, so they do not turn sage grey.
  - The fixed cool grey (3) is now used only by the snow haze, not in the room.
- **Flames on the simulation's own ramp.** The flame entries are points 0.24, 0.50, 0.90 and 1.22 on
  `upic_fire.flame_colour`: orange-red embers, orange, amber and a yellow-white core. The fire level moves these
  points along the ramp, from 0.86x at level 0 to 1.10x at level 63. Low fire is redder and dimmer, high fire
  whiter, and no channel clips. Entry 7 scales its brightness with the fire level (0.74x to 1.22x linear)
  without changing hue.
- **Dither and chroma.** The static room uses a pair contrast of 0.75 (0.6 left single bright speckles); the flame sets keep 0.9, so their dither
  does not change as the fire level moves. The grade's chroma gain is 1.0 instead of 1.15, and the 1.0.1
  mid-tone lift of 0.06 is kept.

## Final-export fixes (user review of the 1.0.2 export)

Four changes after the user watched the final export. The palette, the fire levels and the jump links are
unchanged; outside the candles, the firebox and the 56 LED pixels the still is byte-identical (0 pixels changed).

- **Candle wax form** (`candles-before-after.png`). The bodies were one flat ivory tone. `shade_wax`
  (`art/upic_build.py`) now draws each body as a lit cylinder on the static tones 6, 4 and 2: a centre stripe
  lit from the flame and the fire (turned towards the fire), darkening to both edges, a darker foot, a glow band
  under the flame and a lit rim. Quarter steps use one pixel in four on every row and half steps a checkerboard,
  so the scanlines show no horizontal lines.
- **Candle flicker without a visible rectangle** (`candle-flicker-before-after.png`). The flame frames used to
  warp the whole patch, halo included, so the patch outline changed from frame to frame. The frames now differ
  from the still only inside a feathered ellipse around the flame (`candle_mask`); the border ring, the wick row
  and the wax are the still's pixels in every frame (asserted in the build, tested in `tests/test_candle_wax.py`).
  The patch is 12 x 19 pixels instead of 8 x 19 (6 x 19 = 114 bytes per frame, stride 128).
- **Fire background** (`fire-background-before-after.png`). The back wall of the fire model followed the fire
  level, so its lower rows crossed from entry 1 into a dither with the brown entry 2 as the fire rose: a dotted
  brown patch that appeared and vanished. The rendered frames now use a steady wall (`HearthFire.steady_wall`,
  the upper wall's soot tone on every row); the palette fit still sees the previous wall, so the palette is
  unchanged. Brown pixels on wall positions: at most 309 per frame instead of 1222 (flame fringes and logs).
  The fire records are smaller (16 instead of 19 REU pages per frame), so the music starts at $430000.
- **Tree lights** (`tree-lights-before-after.png`). One LED step every frame instead of every second frame
  (each glow 5.1 s instead of 10.2 s; each palette entry repeats after 10.2 s instead of 20.5 s, one glow per colour,
  which is the 10.2 s period measured on the C64U), dark LEDs in the darkest warm tone (33, 21, 11) instead of the
  warm mid tone (129, 71, 34), and a level curve raised to the power 0.7 so an LED stays lit longer. Peak
  colours are unchanged; LEDs stay single pixels with smooth fades.

## Round 2: realism review (`realism-review.md`)

Items in the review's order. Before/after numbers compare the round-1 build with the round-2 build (same
cycle, `build/final102/cycle.reu`; the music stream is byte-identical, only its REU base moves with the fire
data). The palette is unchanged: the palette fit still uses the round-1 fire (`HearthFire(legacy=True)`).
Images: `round2-batch1-room-light.png`, `round2-batch2-fire.png`, `round2-before-after.png`.

| # | Status | What changed | Numbers |
| --- | --- | --- | --- |
| 6 | done | `lone_glow`: an entry-7 pixel without an entry-7 neighbour takes its neighbours' colour. | lone entry-7 pixels 32 -> 0 |
| 9 | done | `native/upic/candles.s` (the walk runs in the zero page at $53; the first build put it at $0300 over the telemetry and failed on the C64U, see TECHNICAL.md section 6): sway changes on 1 frame in 8 and is pulled to the centre with p = 3/4, height on 1 in 16; a draught (1 frame in 1,024 per candle) allows sway 0-7 for 64-127 frames. | image changes 14.5/s (capture) -> 6.1/s (simulation of the new rule), mostly near the centre |
| 2 | done | `GLOW_SPAN` (0.74, 1.22) -> (0.60, 1.30); entries 4-7 use a three-frame smoothed level (frame header byte 7, `smooth_levels`, periodic per segment). | entry-7 swing x1.17 -> x1.31 (sRGB luminance, level 0 to 63) |
| 1 | done | Entries 4 and 6 get a gain of 0.94-1.06 by smoothed level, from a 64-row table at $01fc00 (`ROOM_TABLE`; entries 4-7, 12 bytes per frame). Entries 8-11 come from the old table. | room luminance swing (linear, level 0 to 63) x1.09 -> x1.20; 5-95 % of levels x1.06 -> x1.15; breathing area 4.4 % -> 23.9 % of the room |
| 3 | done | `soften_glow`: the entry-7 area is blurred (2.5 px) and dithered again with the blue-noise threshold, against entries 6 and 4. | entry-7 pixels 3,280 -> 2,877 |
| 4 | partly | Steady back wall with a static warm gradient above the flame base (`WALL_GLOW`), the same in every frame. The side faces and the strip at x 277-300 are unchanged. | brown wall pixels per frame stay at most 309 (round 1) |
| 5 | mostly | Turbulence scale (12, 11, 5) -> (12, 22, 4); the intensity cap falls by 0.9 per tongue height, so entry 11 stays in the lower third; flame parts not joined to the base are dimmed to 0.55. Bases are not yet anchored on the log edges. | entry 11 per frame: median 313 -> 138 px, max 996 -> 411 |
| 7 | partly | Rise speeds 4 and 6 -> 5 and 7 rows per frame plus a slow speed variation per segment (`WOBBLE_ROWS` 40). | 32-frame line in the flame area 13.9x -> 2.7x the local background (share of variance 7.7 % -> below 1 %). Lines at 64 and 42.7 frames (2 and 3 per segment, from the segment structure) remain at 7.4 % and 2.9 % |
| 8 | partly | `seg_avoid` (6502) and `fire_sequence` (model): a successor played two or three segments ago is replaced by the other one. | share of frames equal to the frame 256 / 384 earlier: 12.0 % / 18.8 % -> 0 / 0; at 640 / 768 / 1024: 14.3 / 12.2 / 15.6 % -> 24.1 / 24.5 / 19.4 % (the graph has 8 segments; the shortest loop is now 4 segments, 10 s) |
| 14 | done | Front log tops are lit by the flames just above them (`LOG_TOP_LIGHT`). | fire bytes per frame 4,088 -> 4,037 |
| 10 | done | Candle flames drawn as teardrops (`draw_flame`): own height and lean per candle, a dark wick pixel, at most 3 px of entry 11. | entry 11 per candle frame: max 7 -> 2 |
| 11 | done | `soft_wall`: the wall above the mantel is blurred without the wax and flames (normalised convolution, sigma 6), a soft halo is added round each flame and the area is dithered with contrast 0.12; `candle_pools`: a pool of entry 6 beside each candle foot and a one-row contact shadow. | the tongue-shaped wall stains and the blotchy halos are gone (image) |
| 12 | done | `flat_window`: the share of entry 15 over a 1.6 px neighbourhood is drawn as flat 15 / 14 with a checkerboard only in the transition; on the snow field a medium share becomes the checkerboard. Entry 3 is not used (the capture check expects flakes only over 0, 14 and 15). | isolated entry-15 dots in the window 295 -> 4 |
| 13 | done | `tree_side_light`: needle brightness 0.78 at the far side to 1.22 at the fire side, slightly warmer to the right; LEDs only where both pixels of their byte are at least 2 px inside the needles. | tree luminance right/left x1.03 -> x1.11 |
| 15 | done | `BURN_SPAN` 12 -> 20 (generated `burn_span` in the engine tables); entries 4-6 follow the burn as well. | |
| 16 | done | Snow: 1 gust in 64 (about once per song) doubles the wind target (`sn_wind`, `Snow.step`, identical, tested). | |
| 17 | partly | Only the partial measure: candle flames use at most 3 px of entry 11. | |
| 18 | not done | Needs palette entries or per-frame pixels the engine does not have. | |

Also in round 2: the candle wax is drawn as solid vertical tone bands with at most a one-column blend (the
round-1 quarter-step dither read as grain), and the tree LEDs are 2 pixels wide (both pixels of a byte;
`led_switch` writes the whole byte).

Timing: no hardware run was made. Per frame the engine now copies 4,037 fire bytes (round 1: 4,088; the 1.0.2
master: 4,620), 342 candle bytes (master: 228) and 24 palette bytes in two transfers instead of 15 in one,
about 400 REU bytes less than the master, whose longest frame used 2,461 of 2,770 system-clock cycles. The
added CPU work (candle walk, `seg_avoid`, a second level lookup, the gust test) is a few hundred CPU cycles at
the turbo clock, under 10 system-clock cycles. `late_irq`, `pal_late`, `fire_skipped` and the overruns must be
confirmed on the C64U.

## Round 3: realism review 2 (`realism-review-2.md`)

Image: `round3-before-after.png` (CRT model, round 2 left, round 3 right; candles magnified 4x below). The user's
verdict on round 2 (`docs/DIRECTION.md`) keeps the tree LEDs as they are: no LED change in this round. The LED
period in the docs is corrected: a glow lasts 256 frames (5.1 s), and each LED palette entry repeats after 512
frames (10.2 s, the period the review measured), one glow for each of its two colours.

| # | State | Change | Frame cost (worst frame) |
| --- | --- | --- | --- |
| 1 | done | `shade_wax`: Lambert shading across the body with the light turned towards the fire, limb darkening, a highlight stripe, a terminator with reflected light inside the shadow edge, a dark outline column, light through the wax at the top, a darker foot; a lit rim with cut corners and a lip. Only tones 6, 4 and 2, solid bands. | none (static) |
| 2 | done | `candle_halos`: a solid entry-4 aura 2 px round the flame's bright part, a 2 px ring of 4 / 2 alternating, flat entry 2 out to 16 px, then 2 -> 1 over 26 px with the blue-noise threshold, the largest of the three glows counts. The dotted halo (old `HALO_LIGHT` in `soft_wall`) is gone. | none (static) |
| 3 | done | Candle flames: body entry 10, a 1 px rim of 9, entry 8 only in the top 2 rows, 1-2 px of 11 at 40 % of the height, the wick in entry 1 with a dark base pixel, a molten pool (9, 10, 9) on the wax top. | none (same patch size and frame count) |
| 4 | done | Candle walk constants: sway step due on 1 frame in 32 (was 8), height on 1 in 128 (was 16), draughts 1 in 2,048 frames per candle (was 1,024) for 64-95 frames. py65 over 30,000 frames: 1.5-2.0 image changes per second, 47-51 % of the time in rests of 2 s or longer. | see below |
| - | done | `cd_draw` copies a candle image only when it changed, and at most one candle per frame (`cd_busy`, `cand_last`); a change that waits is drawn on the next frame. | 342 -> at most 114 bytes, 18 -> at most 6 column transfers; 90 % of frames copy no candle |
| 5 | done | 2,048 fire frames, 16 segments on 8 keyframes. Steps k+2 and k+3 instead of the proposed k+1 and k+4: in a simulation of the engine's choice (`seg_avoid` unchanged, 120,000 frames) a segment returns within 15 s in 3.0 % of its showings (k+1/k+4: 10.3 %; round 2: 26 %), median return 33 s. Exact repeats: the longest run of segments equal to an earlier run within a 3-minute window has a median of 20.5 s (round 2 measured 23 s and 36 s). With a two-way choice per 2.56 s segment, every graph of this size has runs of this length (all 21 step pairs: 15-31 s median); 5 s is not reachable without more segments or a different choice rule in the engine. | none: the build fixes the 73 rarest end rows so that the copy stays at 4,037 bytes per frame (`trim_fire_columns`) |
| 6 | done | `_wobble` per segment and layer: amplitude 0.5-1.2 x 40 rows, sign, 1-3 half waves, 0 at both ends. `PERIOD_Y` stays 128 (256 would double the build's noise fields to about 2 GB). | none |
| 7 | partly | The front-right log ends inside the firebox (x 158 instead of 164), so its charred end and ember ring show and the texture no longer ends in a log at x = 277. A taller wall glow (35 rows) was built and rejected: with one step between entries 1 and 2 it reads as a hard-edged dome. The side faces are not painted. | none |
| 8 | done | `FLAME_NOISE` time 12 -> 18; detached parts below 20 screen pixels are removed, larger ones dimmed to 0.40 (was 0.55); the small flames left and right of the centre get their own heights (`SIDE_FLAMES`). | none (trimmed as in item 5) |
| 9 | done | `BURN_SPAN` 20 -> 14. | none |
| 10 | done | `flat_window`: no checkerboard; the moon a solid disc, the snow field flat entry 15 with flat 14 shadows. | none |
| 11 | open | Needs a C64U run. | |

Frame time: `work_peak` is counted in PHI2 (system clock) cycles, the unit of the 2,770-cycle budget. Round 2's
peak was 2,621. Round 3 removes up to 228 REU bytes and 12 column transfers from the worst frame and adds none
(fire 4,037 bytes per frame as in round 2, palette transfers unchanged, the walk's extra CPU work is a few
instructions at the turbo clock), so the expected peak is about 2,380-2,390, a margin of about 380 cycles against
the master's 309. This is an estimate; the C64U probe has to confirm it.

C64U probe of round 3 (`capture/out/upic/final-20261211-103r3`, 180 s): `work_peak` 2,693, `effects_peak`
2,144, `pal_missed` 1, no late interrupts, overruns or skipped frames. `work_peak` includes the wait for the
palette reply; the one missed reply made the engine wait until the deadline at raster line `$0C`, which is
2,690-2,700 cycles after the start of the work in every build (1.0.2 master, 92 min: `work_peak` 2,699 with 22
missed replies, `effects_peak` 2,365). The frame work itself, `effects_peak`, fell from 2,288 in round 2 to
2,144 (1.0.2 master: 2,365), so no further cut was made. The 2,461 quoted above is from the earlier 4.5-hour master.

## Numbers

All values are in `numbers.json`; iteration 2's values come from its commit (402ad55).

Per-material values at mid fire (frame 524, level 29) are OKLab mean lightness L, mean chroma C and the hue
angle h of the mean colour, in degrees. "Strong orange" is the share of pixels with hue 25-80 degrees and
C > 0.10. The candle wax mask includes the candlelit tops of the candles.

| Material (mid fire) | 1.0.1 L / C / h | iteration 2 | iteration 3 |
| --- | --- | --- | --- |
| tree | 0.269 / 0.061 / 117.0 | 0.272 / 0.041 / 104.0 | 0.274 / 0.046 / 103.0 |
| stone | 0.225 / 0.023 / 60.0 | 0.220 / 0.026 / 66.0 | 0.221 / 0.031 / 61.0 |
| hearth | 0.284 / 0.043 / 51.0 | 0.290 / 0.039 / 61.0 | 0.287 / 0.047 / 54.0 |
| mantel | 0.423 / 0.091 / 49.0 | 0.430 / 0.071 / 55.0 | 0.428 / 0.089 / 48.0 |
| wall | 0.237 / 0.026 / 57.0 | 0.240 / 0.031 / 60.0 | 0.244 / 0.038 / 57.0 |
| floor | 0.404 / 0.086 / 48.0 | 0.409 / 0.066 / 56.0 | 0.404 / 0.080 / 49.0 |
| chairs | 0.308 / 0.051 / 50.0 | 0.313 / 0.047 / 57.0 | 0.314 / 0.056 / 51.0 |
| candle_wax | 0.661 / 0.177 / 48.0 | 0.655 / 0.107 / 57.0 | 0.605 / 0.100 / 56.0 |
| window | 0.223 / 0.059 / -90.0 | 0.221 / 0.051 / -90.0 | 0.221 / 0.051 / -90.0 |
| whole room | 0.303 / 0.051 / strong orange 15.9 % | 0.305 / 0.044 / strong orange 2.6 % | 0.306 / 0.054 / strong orange 4.6 % |

| State | Region | 1.0.1 L / C | iteration 2 | iteration 3 |
| --- | --- | --- | --- | --- |
| low-fire | tree | 0.268 / 0.061 | 0.272 / 0.042 | 0.273 / 0.046 |
| low-fire | floor_near_hearth | 0.402 / 0.089 | 0.411 / 0.062 | 0.391 / 0.074 |
| low-fire | flames | 0.753 / 0.154 | 0.724 / 0.155 | 0.720 / 0.155 |
| mid-fire | tree | 0.269 / 0.061 | 0.272 / 0.041 | 0.274 / 0.046 |
| mid-fire | floor_near_hearth | 0.412 / 0.091 | 0.417 / 0.064 | 0.405 / 0.078 |
| mid-fire | flames | 0.750 / 0.161 | 0.762 / 0.146 | 0.759 / 0.146 |
| high-fire | tree | 0.268 / 0.061 | 0.272 / 0.041 | 0.274 / 0.046 |
| high-fire | floor_near_hearth | 0.420 / 0.094 | 0.424 / 0.066 | 0.415 / 0.081 |
| high-fire | flames | 0.800 / 0.147 | 0.825 / 0.121 | 0.820 / 0.122 |

Floor near the hearth is x 110-280, y 200-224. Flames are firebox pixels with L > 0.55. The tree box includes
the wall between the branches.

Palette leaks in the still, counted by `leaks.py` (in this folder; run it on `art/out/upic`) (1.0.1 → iteration 2 → iteration 3):

- Needle green on the throw and left chair area (x < 60, y >= 150): 149 → 85 → 20 (iteration 4: 32). All of
  them are the tree's own lowest branches at x 56-59, y 150-163, right of the chair rectangle (x < 56).
- Needle green outside the tree box: 2 → 0 → 0.
- Flame entries outside the fire, the candle patches and the bauble glints: 4,162 → 65 → 0.
- Snow grey (3) in the room: 551 → 0 → 0.
- Firelight (7) outside the near-fire zone: 0 → 18 → 0.

## Images

Each image shows 1.0.1 on the left and 1.0.2 on the right, at the same fire frame, fire level, LED phase and
outdoor step. They are rendered from the committed products in `art/out/upic/` as the engine composes a frame:
the still, the fire frame, then palette entries 7-11, 12-13 and 14-15 from the tables.

- `low-fire.png`, `mid-fire.png`, `high-fire.png`: fire levels 0, 29 and 63.
- `dusk-window.png`, `night-window.png`: outdoor steps 0 and 128 at mid fire.
- `zoom-fireplace.png`, `zoom-tree.png`, `zoom-window-night.png`: 3x crops.
- `crt-model-mid-fire.png`: the CRT model at the export settings, at half the filter's 4x size.
- `tree-versions.png`: 1.0.0, 1.0.1, iterations 2, 3, 4 and 5. `left-chair-versions.png`: 1.0.0, 1.0.1,
  iterations 2, 3 and 4.

What I inspected visually (low, mid and high fire, both window states, and zooms of the throw and candles):

- The room is warm amber-brown throughout, and brightness falls off from the fire. The rug carries a soft
  amber-gold pool without a saturated band. The mantel is warm brown wood with grain, and the walls are deep
  warm brown.
- The three candles are the same warm ivory and distinct from their flames. The chairs are warm-lit fabric,
  the stone warm grey-brown, and the throw warm brown with no green pixels.
- The tree (iteration 5) is a dense evergreen with graded depth: black only in the deepest gaps, dark olive-green
  shade, dark green boughs and warm-lit tips. The baubles, stars and LEDs are visible.
- The left chair shows no bright or flickering dots at any fire level or LED phase.
- The flames have yellow-white cores, amber bodies and orange embers. At low fire they are dimmer and redder.
- The window is the only cool area.

## CRT export

`crt_sim.py` (in this folder) models the c64stream 1.2.1 shader (`crt_effect.effect`): wide scanlines, the
9-tap blur, and bloom with its (1.2, 1.0, 0.8) weighting and c / (1 + 0.3c) tone map. The model gives 69 % mean
luminance for the preset values (0.6 / 0.5). That agrees with the 66 % measured on the 1.0.0 recording.

At the export settings (scanline strength 0.2, blur 0.25, bloom 0.4, wide scanlines), on the 1.0.2 mid-fire
frame, the model shows:

- Mean luminance: 97.3 % of the native picture.
- Lightness changes: shadows -0.006, mid tones -0.017, highlights +0.009, tree -0.010.
- Colour shift: OKLab a/b shifts below 0.006 except in highlights (a -0.012, from the tone map). There is no
  added cast.
- Clipping: 1.0 % of pixels, the same as the native frame (flame entries with R = 255).

The settings stay as they are, with no luminance compensation. Lower scanline strengths reduce the mid-tone
loss but raise highlight clipping through the bloom: 1.2 % of pixels at strength 0.15 and 1.5 % at 0.12.
Nothing in the native palette compensates for the export.

## Build note

The scene products were rebuilt with the current `build/cycle.reu` (version 1 stream, 134,052 frames). The
working-tree score was ahead of that stream: it is uncommitted composition work with 134,748 frames. The build
therefore took its seek region starts from the previous consistent build (`seek_frames_left` of
`build/upic/scene_tables.s`). It also ignored the unrelated `build/digi-bank.json`
(`SIDNOEL_BUILD_DIR` pointed at an empty directory). Rebuild with `art/upic_build.py` once the stream is
rendered again.

## Open items

- The CRT figures come from a model of the shader, not an OBS recording. Check them with
  `capture/crt_render.py` on the next capture.
- A few single mid-brown dither speckles remain in dark lit areas near the fire (the basket under the tree);
  the despeckle pass leaves the near-fire region alone.
- The tree's intermediate tones are dithers (warm dark with needle green, needle green with the warm mid tone).
  A true mid green would need a second green entry; see "Iteration 5". Check the tree on the CRT capture.
- The firebox's upper back wall dithers between two dark tones. Check it on hardware for shimmer.
- The candle halos come from the painting and are still slightly blotchy.
