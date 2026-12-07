# Picture regrade 1.0.2: matched comparison with 1.0.1

## Summary

1.0.1 looked orange because of how the 16-colour palette was allocated and where each entry could be used, not
because of one global setting. The source painting is warm, but it has grey stone, greige chairs, ivory candles
and a green throw. The 1.0.1 conversion lost those material colours. The causes, in order of effect:

1. **Flame entries in the room.** The "near" region (120 px around the fire, which includes the mantel, hearth,
   floor and parts of both chairs) could use flame entries 8-9 (orange, OKLab chroma 0.18). 4,024 room pixels
   used them. The candle region could use all flame entries, so the candle wax was drawn 97 % with entries 8-10.
   In 1.0.1 the wax was flame-coloured.
2. **No firelight entry.** Entry 7, which TECHNICAL.md lists as the firelight on the room, had been overwritten
   with the near-white flame core. Lit surfaces near the fire therefore had to use flame orange.
3. **Every room entry on one orange hue line.** k-means over a warmly lit painting gave entries 1, 2, 4 and 6
   with hues of 48-73 degrees and chroma rising with lightness, up to (155, 79, 34). There was no light neutral,
   so the chairs, wax, rug and stone highlights became orange. The refinement turned the needle green into a
   saturated yellow-green (23, 43, 1).
4. **Flame palette fitted to the painted flames.** The flame entries ended at amber (253, 176, 32), with a jump
   to the cream core. The fire-level gains clipped entry 8 (blue 0 at level 63).
5. **A global chroma gain of 1.15** on every palette the engine sends.

The CRT export did not cause the orange (see below).

What changed (`art/upic_build.py`, `art/upic_scene.py`):

- **Relighting source grade.** The grade divides out the painting's single warm light. It then lights each pixel
  with a mix of firelight and a neutral, slightly cool ambient light, weighted by the pixel's distance from the
  fire opening (inverse square, half at 60 px, shaded above the mantel). Each pixel keeps its luminance. On top of
  that, candle wax is set to ivory, stone away from the fire is greyed, and the needles move to an evergreen hue
  with a little local contrast. Inside the firebox the grade does not change lightness, so the fire simulation
  produces the same frames. The fire levels are identical to 1.0.1 (the comparison script asserts this).
- **One palette entry per material role.** 1, 2 and 4 are shadow, dark and mid tones of wood and stone (k-means
  over the dark room). 5 is the needle green, fitted on the lit needles. 6 is a light neutral fitted on the
  chairs and wax. 7 is the firelight, fitted on the bright warm surfaces near the fire. The refinement no longer
  moves 5 and 6, and the palette is now fitted to a simulated fire frame in the firebox, not the painted flames.
- **Usage rules.** Flame entries 8-11 are used only in the fire, the candle flames and the bauble glints. The
  firelight entry 7 is used only near the fire. The green is used only on the foliage, the throw and the cushion.
  The firebox uses neither the green nor the light neutral.
- **Flames on the simulation's own ramp.** The flame entries are points on `upic_fire.flame_colour`: dark red,
  orange, amber and a yellow-white core. The fire level moves these points along the ramp, from 0.86x at level
  0 to 1.10x at level 63, so low fire is redder and high fire whiter, and no channel clips. Entry 7 scales its
  brightness with the fire level (0.74x to 1.22x linear) without changing hue.
- **Dither.** The static room uses a lower pair contrast (0.6 instead of 0.9), so candle halos and light falloff
  no longer break into flat patches. The flame sets keep 0.9.
- **Grade chroma** is 1.0 instead of 1.15. The mid-tone lift of 0.06 from 1.0.1 is kept, and mean room lightness
  is unchanged (OKLab L 0.303 in both versions).

## Per-material numbers (mid fire: frame 524, level 29, LED phase 200, outdoor step 0)

OKLab mean lightness L, mean chroma C, mean hue h, and the share of strongly orange pixels (hue 25-80 degrees,
C > 0.10). All values come from `numbers.json`, which also holds the other four states.

| Material | L 1.0.1 → 1.0.2 | C 1.0.1 → 1.0.2 | h 1.0.1 → 1.0.2 | strong orange 1.0.1 → 1.0.2 |
| --- | --- | --- | --- | --- |
| Tree needles | 0.269 → 0.266 | 0.061 → 0.029 | 117 → 118 | 2.0 % → 0.4 % |
| Stone columns | 0.225 → 0.223 | 0.023 → 0.019 | 60 → 64 | 0.9 % → 0 % |
| Hearth | 0.284 → 0.286 | 0.043 → 0.032 | 51 → 57 | 13.6 % → 4.5 % |
| Mantel | 0.423 → 0.420 | 0.091 → 0.065 | 49 → 52 | 42.1 % → 1.2 % |
| Wall | 0.237 → 0.237 | 0.026 → 0.025 | 57 → 58 | 0 % → 0 % |
| Floor and rug | 0.404 → 0.405 | 0.086 → 0.057 | 48 → 52 | 38.2 % → 6.9 % |
| Chairs | 0.308 → 0.311 | 0.051 → 0.039 | 50 → 56 | 17.8 % → 0 % |
| Candle wax | 0.661 → 0.644 | 0.177 → 0.088 | 48 → 59 | 100 % → 61.5 % (the mask includes the candlelit tops) |
| Window | 0.223 → 0.222 | 0.059 → 0.051 | -90 → -90 | 0 % → 0 % |
| Whole room | 0.303 → 0.303 | 0.051 → 0.037 | | 15.9 % → 2.5 % |

The room's 10th lightness percentile rose from 0.190 to 0.201, so shadows are lighter. The 90th percentile
fell from 0.513 to 0.402, because the bright orange patches are gone.

## Images

Each image shows 1.0.1 on the left and 1.0.2 on the right, at the same fire frame, fire level, LED phase and
outdoor step. They are rendered from the committed scene products (`art/out/upic/`) exactly as the engine
composes a frame: the still, the fire frame, then palette entries 7-11, 12-13 and 14-15 from the tables.

- `low-fire.png`: frame 831, level 0 (a low frame with the slow burn at its lowest).
- `mid-fire.png`: frame 524, level 29.
- `high-fire.png`: frame 692, level 63 (a high frame with the slow burn at its highest).
- `dusk-window.png`, `night-window.png`: outdoor steps 0 and 128 at mid fire.
- `zoom-fireplace.png`, `zoom-tree.png`, `zoom-window-night.png`: 3x crops.
- `crt-model-mid-fire.png`: the CRT model at the export settings, at the filter's own 4x size.

What I inspected visually:

- 1.0.2: candles are ivory and distinct from their flames. The mantel is brown wood with grain, lit more
  strongly on its underside and front. The chairs are greige, and the right chair takes a cool tone from the
  window. The throw and the cushion are green again. The rug shows a soft tan firelight pool that falls off
  towards the front edge, where cool grey takes over. The stone is dark grey-brown. The tree is a dark evergreen
  with lighter needle tips, gold baubles, straw stars and visible LEDs. The flames have yellow-white cores, amber
  bodies and orange embers at mid and high fire, and are dimmer and redder at low fire.
- Dusk and night windows: the change is small. Without the 1.15 chroma gain the window is slightly less
  saturated, and the drift towards night is unchanged.

## CRT export

`crt_sim.py` (in this folder) models the c64stream 1.2.1 shader (`crt_effect.effect`): wide scanlines,
the 9-tap blur, and bloom with its (1.2, 1.0, 0.8) weighting and c / (1 + 0.3c) tone map. The model gives 69 %
mean luminance for the preset values (0.6 / 0.5). That agrees with the 66 % measured on the 1.0.0 recording.

At the 1.0.1 export settings (scanline strength 0.2, blur 0.25, bloom 0.4, wide scanlines), on the 1.0.2 mid-fire
frame, the model shows:

- Mean luminance: 99.5 % of the native picture.
- Lightness changes: shadows -0.005, mid tones -0.015, highlights +0.023, tree -0.011.
- Colour shift: OKLab a/b shifts below 0.003 everywhere except highlights, which lose a little red (a -0.016)
  through the tone map. The bloom adds no warm cast.
- Clipping: 0.93 % of pixels, against 0.92 % in the native frame (the flame entries with R = 255).

The settings stay as they are, and no luminance compensation is applied. Lower scanline strengths reduce the
mid-tone loss but raise highlight clipping through the bloom: 1.22 % of pixels at strength 0.15 and 1.46 % at
0.12. Nothing in the native palette compensates for the export.

## Open items

- The CRT figures come from a model of the shader, not from an OBS recording. Check them with
  `capture/crt_render.py` on the next capture.
- The upper back wall of the firebox now falls between entries 1 and 2 and dithers. Per fire frame, 6.6 % of its
  pixels change, against 5.6 % in 1.0.1. The whole firebox changes 10.8 % per frame, against 11.1 %. Check this
  on hardware for visible shimmer.
- The candle halos on the wall come from the painting and are still slightly blotchy.
- The hardware capture and the user's verdict are still to come. All numbers here come from the host rendering
  of the committed products.
