# Picture regrade 1.0.2: matched comparison with 1.0.1

## Summary

The user's verdict for 1.0.2 is that the scene must be warm and that the fireplace is its only light source.
1.0.1 was too orange; the first 1.0.2 iteration went too far towards neutral and cool tones. This second
iteration keeps the whole room in warm firelight. Brightness falls off with distance from the fire, but the hue
of the light stays warm, and shadows are deep warm darks. The window is the only cool element and does not
light the room. Materials stay distinguishable under the warm light: ivory wax, flame, stone, wood, fabric and
evergreen needles.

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

- **Source grade as a relighting.** The painting's single saturated orange light is divided out. Each pixel is
  then lit again by the fire, with each pixel's luminance kept:
  - near the opening, amber firelight `FIRE_LIGHT` (1.0, 0.68, 0.40);
  - further away, the same warm light as a camera with a slightly warm white balance records it, `ROOM_LIGHT`
    (1.0, 0.78, 0.56).

  The mix is weighted by distance from the fire opening: inverse square, half at 60 px, and shaded above the
  mantel. Lit surfaces get local lightness contrast in proportion to their firelight. The grade also sets warm
  ivory wax (chroma x0.6), warm grey stone (x0.7 away from the fire), and evergreen needles (hue towards 143
  degrees, chroma x1.3, local contrast). Inside the firebox the grade leaves lightness unchanged, so the fire
  frames are the same as in 1.0.1 (the comparison script asserts that the fire levels are identical).
- **One palette entry per material role:**
  - 1, 2 and 4: shadow, dark and mid tones of wood and stone (k-means);
  - 5: the needle green, fitted on the upper 35 % of the needles' lightness;
  - 6: the light colour of the fabrics and the wax;
  - 7: the firelight, fitted on the brightest warm surfaces near the fire, with chroma x1.25 for an amber-gold
    reflected light.

  The refinement does not move entries 5 and 6. The palette is fitted to a simulated fire frame in the firebox,
  not to the painted flames.
- **Usage rules:**
  - Flame entries 8-11: only the fire, the candle flames and the bauble glints.
  - Firelight entry 7: only near the fire. It is no longer allowed in the firebox, so the flames do not turn
    peach.
  - Needle green: only the needles. The throw and the cushion no longer share it; they are drawn from the warm
    room tones.
  - The needles mix with black, the deep warm dark and the mid brown only, so they do not turn sage grey or
    murky.
  - The fixed cool grey (3) is now used only by the snow haze, not in the room.
- **Flames on the simulation's own ramp.** The flame entries are points 0.24, 0.50, 0.90 and 1.22 on
  `upic_fire.flame_colour`: orange-red embers, orange, amber and a yellow-white core. The fire level moves these
  points along the ramp, from 0.86x at level 0 to 1.10x at level 63. Low fire is redder and dimmer, high fire
  whiter, and no channel clips. Entry 7 scales its brightness with the fire level (0.74x to 1.22x linear)
  without changing hue.
- **Dither and chroma.** The static room uses a pair contrast of 0.75; the flame sets keep 0.9, so their dither
  does not change as the fire level moves. The grade's chroma gain is 1.0 instead of 1.15, and the 1.0.1
  mid-tone lift of 0.06 is kept.

## Numbers

All values are in `numbers.json`. Per-material numbers at mid fire (frame 524, level 29) are OKLab mean
lightness L and mean chroma C. "Strong orange" is the share of pixels with hue 25-80 degrees and C > 0.10.

| Material | L 1.0.1 → 1.0.2 | C 1.0.1 → 1.0.2 | strong orange 1.0.1 → 1.0.2 |
| --- | --- | --- | --- |
| Tree box | 0.269 → 0.272 | 0.061 → 0.041 | 2.0 % → 0.3 % |
| Stone columns | 0.225 → 0.220 | 0.023 → 0.026 | 0.9 % → 0 % |
| Hearth | 0.284 → 0.290 | 0.043 → 0.039 | 13.6 % → 6.4 % |
| Mantel | 0.423 → 0.430 | 0.091 → 0.071 | 42.1 % → 2.0 % |
| Wall | 0.237 → 0.240 | 0.026 → 0.031 | 0 % → 0 % |
| Floor and rug | 0.404 → 0.409 | 0.086 → 0.066 | 38.2 % → 6.3 % |
| Chairs | 0.308 → 0.313 | 0.051 → 0.047 | 17.8 % → 0 % |
| Candle wax (incl. candlelit tops) | 0.661 → 0.655 | 0.177 → 0.107 | 100 % → 58 % |
| Window | 0.223 → 0.221 | 0.059 → 0.051 | 0 % → 0 % |
| Whole room | 0.303 → 0.305 | 0.051 → 0.044 | 15.9 % → 2.6 % |

The room's 10th lightness percentile rose from 0.190 to 0.217. The 90th percentile is about the same (0.513 to
0.503).

Tree box, floor in front of the hearth (x 110-280, y 200-224) and flames (firebox pixels with L > 0.55), per
state. Values are L / C:

| State | Tree 1.0.1 → 1.0.2 | Floor near hearth | Flames |
| --- | --- | --- | --- |
| low fire (frame 831, level 0) | 0.268/0.061 → 0.272/0.042 | 0.402/0.089 → 0.411/0.062 | 0.753/0.154 → 0.724/0.155 |
| mid fire (frame 524, level 29) | 0.269/0.061 → 0.272/0.041 | 0.412/0.091 → 0.417/0.064 | 0.750/0.161 → 0.762/0.146 |
| high fire (frame 692, level 63) | 0.268/0.061 → 0.272/0.041 | 0.420/0.094 → 0.424/0.066 | 0.800/0.147 → 0.825/0.121 |
| dusk window (step 0) | 0.267/0.061 → 0.271/0.042 | as mid fire | as mid fire |
| night window (step 128) | 0.268/0.061 → 0.272/0.042 | as mid fire | as mid fire |

The tree box includes the wall between the branches. The lower mean chroma comes from 1.0.1's saturated
yellow-green entry being replaced by a natural evergreen (30 % of the tree box is now that entry).

## Images

Each image shows 1.0.1 on the left and 1.0.2 on the right, at the same fire frame, fire level, LED phase and
outdoor step. They are rendered from the committed products in `art/out/upic/` as the engine composes a frame:
the still, the fire frame, then palette entries 7-11, 12-13 and 14-15 from the tables.

- `low-fire.png`, `mid-fire.png`, `high-fire.png`: fire levels 0, 29 and 63.
- `dusk-window.png`, `night-window.png`: outdoor steps 0 and 128 at mid fire.
- `zoom-fireplace.png`, `zoom-tree.png`, `zoom-window-night.png`: 3x crops.
- `crt-model-mid-fire.png`: the CRT model at the export settings, at the filter's 4x size.

What I inspected visually (low, mid and high fire, and both window states):

- The whole room is warm, and brightness falls off from the fire. The rug carries an amber-gold pool of light
  that fades towards the front, with no hotspot. The mantel is warm brown wood with grain.
- The candles are warm ivory and distinct from their flames. The chairs are warm greige fabric, and the stone is
  warm grey.
- The tree is a warm-lit evergreen with lighter tips, darker shade, gold baubles, straw stars and visible LEDs.
  It is not brown or grey.
- The flames have yellow-white cores, amber bodies and orange embers. At low fire they are dimmer and redder.
- The window is the only cool area. Without the 1.15 chroma gain it is slightly less saturated, and the drift
  towards night is unchanged.

## CRT export

`crt_sim.py` (in this folder) models the c64stream 1.2.1 shader (`crt_effect.effect`): wide scanlines, the
9-tap blur, and bloom with its (1.2, 1.0, 0.8) weighting and c / (1 + 0.3c) tone map. The model gives 69 % mean
luminance for the preset values (0.6 / 0.5). That agrees with the 66 % measured on the 1.0.0 recording.

At the export settings (scanline strength 0.2, blur 0.25, bloom 0.4, wide scanlines), on the 1.0.2 mid-fire
frame, the model shows:

- Mean luminance: 99.4 % of the native picture.
- Lightness changes: shadows -0.006, mid tones -0.016, highlights +0.017, tree -0.009.
- Colour shift: OKLab a/b shifts below 0.004 except in highlights (a -0.011, from the tone map). There is no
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
- A few single mid-brown dither speckles remain in dark lit areas (the basket under the tree).
- The firebox's upper back wall dithers between two dark tones. Check it on hardware for shimmer.
- The candle halos come from the painting and are still slightly blotchy.
