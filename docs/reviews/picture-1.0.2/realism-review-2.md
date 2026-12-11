# Realism review, round 2 (fireplace scene after picture round 2)

Independent visual review, 2026-12-11. Material: the C64U capture of the round-2 build,
`capture/out/upic/final-20261211-103/probe/frames/` (9,022 frames at 50 Hz, 180 s, with `palettes.npy`). Every
frame was read for the measurements. The CRT views use `crt_sim.py` at the export settings (scanline 0.2,
blur 0.25, bloom 0.4). Coordinates are capture-frame pixels (384 x 272). Evidence images are in `realism2/`.
Round-1 grades are from `realism-review.md`; the scale is the same (10 = could pass for graded film footage at
this resolution, 5 = clearly a drawn picture with some convincing parts).

Limits of the material: 180 s cover 70 fire segments, one LED cycle 17 times and no snow gust; the slow burn
(7-22 min) cannot be judged. `probe-export.mp4` is 79.8 s long according to `ffprobe`, not 180 s; one frame
of it (t = 40 s) was compared with the capture and agrees with frame 1919 within the video compression, so the
PNG frames were used for everything else.

## Summary

**Overall: 6 / 10** (round 1: 5).

What improved:

- **The room breathes with the fire.** Room luminance (linear, without firebox and window) now swings x1.18
  between the lowest and highest fire of the capture (5th-95th percentile x1.12); round 1 had 1.9 %. 22 % of
  the room pixels take part (entries 4, 6, 7). Entry 7 follows the flame emission with correlation 0.92 at
  lag 0, no single-frame steps above 4.4 %. (`01-`, `12-`)
- **Flames are tongues, not blobs.** Tapered shapes with the white core low: entry 11 median 139 px, maximum
  411 (round 1: 314 / 996). Above the logs the flame is 21 % entry 8, 35 % entry 9, 36 % entry 10, 8 % entry 11.
  The 32-frame pulse is gone (autocorrelation at lag 32: -0.22; round 1: +0.27). (`02-`, `03-`)
- **Wall, rug, window.** The tongue-shaped stains above the mantel are gone, the rug pool has a soft edge,
  there are no lone entry-7 pixels (0 of 2,877), the moon's dot lattice is gone (4 isolated entry-15 pixels).
- **Candle flames** are teardrops with a wick, differ per candle, and rest near the centre: the 8 most used of
  the 32 images take 79-82 % of the time (round 1: all equal). (`13-`)
- **Tree** is lit from the fire side (right/left luminance x1.39 over the needles) and the LEDs sit inside the
  needles. The LEDs are accepted by the user as they are; this review proposes no change to them.
- The picture is still temporally clean: outside the fire, the candle flames, the window and the 112 LED
  pixels no pixel changed in 9,022 frames. Telemetry at the end of the capture: 0 late interrupts, 0 skipped
  fire or snow frames, 0 overruns.

Top remaining issues:

1. **Candle wax is flat** (confirmed). Each body is one 10-11 px wide band of entry 6 with a 2-3 px band of
   entry 4 on one side and 0-1 px on the other; all rows from top to bottom are the same. There is no lit top,
   no rim, no darker foot. (`05-`)
2. **Candle halos are dotted rings** (confirmed). The glow is a one-pixel dither of entry 4 (luminance 78) on
   entry 2 (43) over a 12 px wide zone. The two tones are too far apart to merge: 164 single pixels in the wall
   and halo area are more than 35 luminance units above all eight neighbours. A second dither pattern does not
   help (experiment, `11-`). (`04-`)
3. **The fire repeats sooner and longer than before.** 39 % of all segment showings repeat the segment shown
   12.8 s earlier; exact repeats run for up to 23 s at a distance of 12.8 s and up to 36 s at a distance of
   28.2 s. Half of all showings return within 15.4 s. (`12-`)
4. **The firebox is still a black hole.** 94 % of the back wall above the logs is entry 1; the added glow is a
   low dark-brown dome directly behind the logs; side faces and the strip at x 277-300 are unchanged, and the
   fire texture ends in a visible vertical seam at x = 277. (`10-`)
5. **Flames are still flat four-band shapes that do not persist.** Above the logs the flame mask keeps only
   35 % overlap after 4 frames (80 ms). A row of small equal flames stands on the left log like gas jets, and
   thin detached slivers still appear above the tips.

## Measurements from the 50 Hz capture

| Quantity | Round 1 | Round 2 (this capture) |
| --- | --- | --- |
| Static picture stability | 0 changed pixels outside the animated areas | the same; entries 0-3 and 5 constant |
| Room luminance swing (linear, min to max / 5-95 %) | x1.02 | x1.18 / x1.12 |
| Entry 7 (sRGB luminance) | 41 colours, x1.17 | 47 colours, 107.8-133.5, x1.24 (linear x1.61) |
| Entries 4 and 6 (linear) | constant | x1.15 and x1.09, correlation with entry 7 0.98 at lag 0 |
| Entry 7 against flame emission | 0.81 at lag 0 and -1 | 0.92 at lag 0 and -1 (0.86 at +1, 0.85 at -2): in sync |
| Level clipping | - | entry 7 is at its maximum in 5.2 % of the frames (runs up to 10 frames), entry 4 in 9.9 %: the level reaches 63 in this burn phase and the room light flat-tops |
| Flame emission (min to max / 5-95 %) | x2.8 / x1.78 | x2.9 / x1.97 |
| Entry 11 per frame (median / max) | 314 / 996 px | 139 / 411 px |
| Entries 10+11 (5-95 %) | 473-1,212 px | 420-1,104 px |
| Distinct fire images | 1,020 | 1,020 (8 segments of 128 frames, 4 keyframes) |
| Frames identical to the frame N earlier | 256: 10.8 %, 384: 19.3 %, 640: 14.7 %, 768: 14.3 %, 1024: 13.9 % | 256: 0.2 %, 384: 0.2 %, 640: 36.1 %, 768: 18.7 %, 1024: 19.2 %, 1408: 38.8 %, 2048: 28.7 % |
| Longest exact repeat | - | 23.1 s at a distance of 640 frames; 35.9 s at 1,408 frames |
| Distance to the previous showing of the same segment | - | 5 segments (12.8 s) 39 %, 6 (15.4 s) 19 %, 8 (20.5 s) 18 %, 11 (28.2 s) 10 %, longer 14 % |
| Distinct runs of four segments | 197 of 2,168 | 32 of 67; the run 0-1-2-3-4 plays three times in a row between 23 and 58 s |
| Periodic lines in the flame area | 32 frames: 10.9 % of variance; 64: 5.1 % | 64 frames (0.78 Hz): 7.3 % in the bin, 11.7 % with neighbours; 21.3 frames (2.34 Hz): 5.1 % / 13.3 %, 10x the local background; 42.7 frames: 4.3 %; 32 frames: 1.3 % |
| Common profile of all segments | - | the mean flame area by position in the segment explains 29.6 % of the variance (12.5 % expected for 8 unrelated segments); mean correlation between different segments' profiles 0.23 |
| Flame shape persistence (overlap of the mask of entries 9-11 above the logs) | - | 0.70 after 1 frame, 0.52 after 2, 0.35 after 4, 0.23 after 8 |
| Detached flame parts of 6 px or more | droplets and rings | 0.23 per frame |
| Firebox back wall above the logs | flat dark | 93.7 % entry 1, 2.1 % entry 2; strip x 277-300: 87.5 % entry 1 |
| Candles: image changes per second | 14.2-14.7 | 5.7-7.3; median hold 3-5 frames, longest 75-107 frames |
| Candles: rest | all 32 images 3.1-3.5 % each | top 1 / 4 / 8 images: 10-12 % / 41-46 % / 79-82 % of the time |
| Candles: draughts | none | 2 s windows with more than 10 changes/s: 8-19 % of the time; no 2 s window without a change |
| Candles: size of a change | - | median 5-7 px, at most 17 px; centroid range 0.6-0.8 px, tip range 4 rows |
| Candle flame colours | entry 11 up to 7 px | entry 8: 40-42 %, 9: 29-32 %, 10: 24-26 %, 11: 3-4 % (at most 1 px) |
| Candles coupled to each other | no | no (coincident changes 1.95 %, 1.66 % expected) |
| Tree LEDs | 28 single pixels, period 20.5 s | 56 positions of 2 x 1 px, 14 + 14 lit; each entry repeats after 512 frames (10.2 s) with two glows per period; largest step 5.6 luminance units; positions switch only while the entry is dark (luminance at most 25.8), in 0.78 % of frames |
| Snow | no repeats, wind below 10 px/s | 9,022 distinct window images; 60-125 flake pixels (median 97), rising from 85 to 105 over the capture; mean sideways drift -8 to +11 px/s, changing sign about every 10-20 s; no gust in 180 s |
| Window still | dot lattice round the moon | 4 isolated entry-15 pixels; 362 checkerboard pixels (snow field and moon rim) |
| Tone (full frame, 16 border rows included) | mean 44.5, 53 % below 32 | mean 40.7, 55 % below 32; thirds 34 / 54 / 34 |
| Timing | master: longest frame 2,461 of 2,770 | `report.json` end telemetry: `work_peak` 2,621, `late_irq` 0, `fire_skipped` 0, `snow_skipped` 0, `overruns` 0 |

The timing line matters for the fix list: if `work_peak` is in the same unit as the 2,770-cycle budget, this
build's longest frame leaves 149 cycles, less than the 1.0.2 master's 309. The README's estimate that round 2
copies about 400 bytes less than the master does not show in the peak. No round-3 change may add REU bytes to
the longest frame.

## Grades per part

| Part | Round 1 | Round 2 |
| --- | --- | --- |
| Fire | 4 | 5.5 |
| Firelight on room surfaces | 3 | 6 |
| Candles, flames and halos | 3 | 4.5 |
| Mantel | 7 | 7.5 |
| Stone and hearth | 6 | 6 |
| Back wall | 4 | 5.5 |
| Tree | 6.5 | 7 |
| Tree LEDs | 4 | 6 (accepted by the user; no change proposed) |
| Chairs and throw | 7 | 7 |
| Rug and floor | 5 | 6.5 |
| Window still | 5 | 5.5 |
| Snow motion | 7.5 | 7.5 |
| Temporal stability | 9 | 9 |
| Spatial dither | 6 | 6 |
| Banding | 4 | 5.5 |
| Colour cast | 6 | 6 |
| Black levels | 6 | 6 |
| Composition | 7.5 | 7.5 |

### Fire: 5.5 (round 1: 4)

- **Shape 5 (3).** Tongues taper and the white core stays low (`03-`). They are still flat areas of four
  colours with hard borders, the left log carries a row of small equal flames, and thin slivers hang above the
  tips (`02-`, first two frames). Flame bases are not anchored on the log edges (open from round 2).
- **Motion 5 (5).** A new image every frame, but a tongue loses its identity within 80 ms (overlap 0.35 after
  4 frames): in `02-` two thin wisps become four broad tongues in 0.24 s.
- **Colour 7 (6).** Mostly orange and amber, white only in the core.
- **Looping 4 (4).** The 0.64 s beat is gone. In its place: lines at 64 and 21.3 frames, a profile that all
  segments share, and exact repeats that are longer than in round 1. Causes:
  - The graph has 4 keyframes with 2 successors each. `seg_avoid` forbids the segments played two and three
    segments ago, which forces the choice at about half of the segment ends. The sequence therefore falls into
    the 5-segment loop 0-1-2-3-4 (12.8 s) and an 11-segment loop (28.2 s) and stays there for several rounds.
    The fire has 20.5 s of material in total.
  - The noise fields are periodic over 128 rows and rise at 5 and 7 rows per frame, so the same noise passes a
    point every 25.6 and 18.3 frames (mean 21.3). `_wobble` uses the same function of the position in the
    segment for every segment, so all segments speed up and slow down together.
- **Flame-to-log contact 5 (4).** Log tops are lit under the flames.
- **Embers 6 (6).** Unchanged.
- **Light inside the firebox 3 (2).** See issue 4. The dome reads as a mound of ash behind the logs, not as a
  lit wall.

### Firelight on room surfaces: 6 (round 1: 3)

- Visible in `01-`: mantel edge, hearth lip, rug and the right chair are clearly brighter at high fire.
- The swing is the same at every distance: entries 4 and 6 also colour the left chair, the candle wax and the
  candle halos, which therefore pulse with the hearth (x1.15 and x1.09 linear). It is small enough not to read
  as an error.
- No moving shadows (not possible in the engine; unchanged).

### Candles: 4.5 (round 1: 3)

- **Flame shape 6.** A recognisable teardrop, different per candle. It is small (7 x 10 px) and 40 % of it is
  entry 8, so it reads orange-red; a candle flame is pale yellow with the brightest part in the middle and a
  dark base. The bright core sits at the bottom, as in a hearth flame.
- **Motion 6.** Rest near the centre and occasional stirring are there. The flame is never still: 5.7-7.3
  image changes per second and no 2 s window without one.
- **Wax 3.** Issue 1. `shade_wax` computes the ramp position as `WAX_EDGE * side ** 4`; the fourth power keeps
  the ramp at the lightest tone over about 80 % of the width. The glow band and the rim only lower a ramp
  position that is already 0 in the centre, so they do not show. The body's entry-4 edge band is the same tone
  as the halo next to it, so the left outline dissolves into the wall.
- **Halos 3.** Issue 2. Share of entry 4 by distance from the flame: 71-82 % at 6-9 px, 38-72 % at 9-12 px,
  18-51 % at 12-15 px, 9-35 % at 15-18 px, 0-23 % at 18-21 px. The numbers describe a smooth falloff; the
  eye sees dots because every step of it is a pixel of luminance 78 on 43. The middle and right halos also end
  in a visible arc at about 20 px.

### Mantel 7.5 (7), stone and hearth 6 (6)

Candle pools and contact shadows are present on the mantel top. The jamb faces towards the fire are still not
brighter than the front faces.

### Back wall 5.5 (round 1: 4)

The stains are gone. The wall is now 52 % entry 2, 22 % entry 1, 16 % entry 4 in a fine dither: 7.5 % of its
pixels have no neighbour of the same colour. On the CRT view it reads as rough plaster with the halo rings on
top.

### Tree 7 (6.5), LEDs 6 (4)

The tree has depth and side light. The LEDs are 2 x 1 px dashes; entry 12 is cream for 27 % of the time,
orange to red for 58 % and dark for 15 %, entry 13 is amber to orange (`07-`). They are visible on the CRT
view without competing with the fire. User verdict: keep size, colour and period.

### Chairs and throw 7 (7), rug and floor 6.5 (5)

The rug pool is soft and breathes. No texture difference between rug and boards in the lit area (unchanged).

### Window: still 5.5 (5), snow motion 7.5 (7.5)

- The dot lattice is gone. The moon is now a flat disc with a 1-2 px checkerboard fringe that reads as a
  ragged edge, and the snow field is a 362 px checkerboard plateau with a hard outline that reads as mesh
  (`08-`).
- Snow: unchanged quality. Drift changes direction every 10-20 s, trails are nearly vertical. No gust occurred
  in this capture (expected about once per song).

### Dither, banding, tone

- Temporal 9: unchanged. Inside the firebox a median of 136 pixels per frame change among the dark entries 0-2
  (log tops lit by the flames); not visible as shimmer in the sampled frames.
- Spatial 6: more dither than in round 1, which removed banding on the wall and the rug (banding 5.5, was 4)
  and added grain at the halos.
- Black levels 6: unchanged; the firebox interior is still crushed.

## Fix list for round 3

Constraints used: the resident block has about 22 bytes left; zero page `$53-$E9` holds the candle walk (151
of 157 bytes); the fire frame header's 8 bytes are all in use (level, next page, two successors, room level);
the longest frame must not get longer (see the timing note). REU: graphics 4,272,128 bytes, music stream
1,635,416 bytes from `$430000`, sampler bank at `$C00000`, so about 6.5 MB are free below the bank. Items 1-4
and 6-8 change only the still or the stored images and cost no frame time.

| # | Change | Where | Expected result | Risk and feasibility |
| --- | --- | --- | --- | --- |
| 1 | **Wax as a cylinder with a lit top.** Ramp position `WAX_EDGE * side ** 2` instead of `** 4`, so a 16 px body gets about 2 / 4 4 4 / 6 x 6 / 4 4 4 / 2 2 with the lit stripe turned to the hearth. Make the vertical form explicit instead of scaling a ramp that is 0 in the centre: the top 4 rows are entry 6 over the full width except the edge column (light through the wax); from row 5 down add 0.5 ramp steps, rising to 1.0 at the foot, so the entry-6 stripe narrows and the lowest 3 rows are entries 4 and 2. Top: one row of entry 6 with the corners cut by 2 px, below it entry 4 on the outer 2 px of each side (the lip). Outermost column on both sides entry 2, so the outline holds against the halo. Keep solid bands (no quarter-step dither). | `shade_wax`, `wax_bands`, `WAX_*` in `art/upic_build.py`; `tests/test_candle_wax.py` (assert at least 3 columns of entry 4 on each side at mid height, a lighter top band and a darker foot) | A body that reads as round and lit from above: 5 bands across instead of 2, 3 zones from top to bottom. | Static pixels only. The body rows inside the 12 x 19 patch must stay identical in all 32 images (existing assertion). Yes. |
| 2 | **Halos as a small solid aura and a broad dim pool.** Draw the halo after the wall dither, not through it: (a) solid entry 4 in an ellipse of about 5 x 6 px round the flame; (b) one 2 px ring of entry 4 / entry 2 checkerboard; (c) flat entry 2 out to about 22 px; (d) the fall from entry 2 to entry 1 spread over 25 px or more with the existing threshold, merged between neighbouring candles so no arc closes round a single candle. No entry-4 pixel on the wall beyond 9 px from a flame. | `soft_wall`, `HALO_RADIUS`, `HALO_LIGHT` in `art/upic_build.py`; add "isolated entry-4 pixels on the wall above the mantel" to `leaks.py` (now 164 bright isolated pixels, target below 10) | No dotted ring. A clean bright aura at the flame, a dim pool on the wall with dots only between entries 2 and 1 (20 luminance units apart instead of 35). | Static. The aura has one visible step; the experiment in `11-` (third row) shows the character. A soft gradient is not reachable with the present palette: it needs a tone near luminance 58 between entries 2 and 4, and every entry is in use (entry 3 draws the haze flakes). Blue-noise and ordered 4 x 4 dither of the same glow were both tried and both stay dotted (`11-`, rows 1 and 2). Yes, with that limit. |
| 3 | **Candle flame colours.** Body in entry 10, a 1 px rim of entry 9, entry 8 only for 2-3 px at the tip, the 1-2 px of entry 11 in the middle of the flame instead of at the base, one dark pixel between wick and flame. Add 2-3 px of entry 9 or 10 on the wax top under the wick (molten pool), the same in all images. | `draw_flame`, `candle_frames` in `art/upic_build.py` | Pale yellow candle flames, distinct from the orange hearth; the wax top looks lit. | Entry 10 moves least with the hearth level (x1.07), so the coupling to the hearth does not grow. Patch size and frame count unchanged: no engine cost. Yes. |
| 4 | **Calmer candles.** Outside a draught change sway on 1 frame in 32 and height on 1 in 32 (now 1 in 8 and 1 in 16); keep the pull to the centre and the draught as they are. | Mask constants in `native/upic/candles.s`; the model and `tests` together | About 2-3 image changes per second and pauses of 1-2 s; draughts stand out. | Constants only, no extra bytes in `$53-$E9`, no frame time. The model, the capture check and the py65 comparison must change with it. Yes. |
| 5 | **More fire material and a graph without short loops.** `KEYS = 8`, `N_FRAMES = 2048` (16 segments, 41 s of material), successors k+1 and k+4 instead of k+1 and k+2 (`segment_ends`). Simulated with `seg_avoid` unchanged: a segment returns within 6 segments in 9 % of the cases (now 50 %), within 8 in 29 % (now 74 %), median distance 12 segments or 31 s (now 6 or 15 s), shortest loop 5 segments. | `art/upic_fire.py` (`KEYS`, `N_FRAMES`, `segment_ends`, `successors`), `art/upic_build.py` (`segment_jumps`, tables), capture check | Repeats become rare enough not to be learned within a song. | Engine code unchanged: the header keeps two successors. REU: 2,048 frames x 4,096 bytes = 8.39 MB, with the stream about 10.1 MB, below `$C00000`; `scene.reu` keeps its size. The build's assertions (frames do not cross a 512 KiB boundary, segment start pages differ in the high byte, music ends below `$C00000`) still hold by construction but must pass. Build time for the fire doubles. Yes. |
| 6 | **Remove the shared segment profile and the 21.3-frame line.** Give each segment its own wobble: amplitude, sign and number of half waves (1-3) from a seeded table per segment, still 0 at both segment ends. If memory at build time allows, `PERIOD_Y` 128 -> 256 with rise speeds that keep `v * SEGMENT = 0 mod PERIOD_Y` (4 and 6), which moves the pass period to 64 and 42.7 frames where the per-segment wobble spreads it. Test: no line of the flame area above 5x the local background; the position-in-segment mean explains less than 1.5x the chance share of the variance. | `_wobble`, `FLAME_SPEEDS`, `PERIOD_Y` in `art/upic_fire.py`; fire texture tests | No regular beat at 0.4-1.3 s; segments no longer swell together. | Build only. Do it in the same rebuild as item 5. Yes. |
| 7 | **Light the firebox cavity.** Raise the wall glow so entry 2 reaches about half the height in the centre (vertical sigma 20 -> about 35 rows, brighter at the base), drawn with the fixed threshold as now. Paint the side faces in the still: entries 2 and 4 near the ember level, falling to entry 1 upward, on the strip x 277-300 and mirrored on the left; continue the log ends across x = 277 so the seam disappears. | `WALL_GLOW` and `lit` in `art/upic_fire.py`; firebox strip in `art/upic_scene.py` / `art/upic_build.py` | The flames burn in a lit cavity; no vertical seam. | The wall must stay the same in every frame (the round-1 brown patch came from a level-dependent wall). Wall pixels that do not change add no bytes to a frame, but the build should print the largest frame and keep it at or below the present maximum. Yes. |
| 8 | **Flame persistence and shape.** Longer time scale of the turbulence (`FLAME_NOISE` time 12 -> about 18) so a tongue keeps its shape for 0.15-0.2 s (target overlap 0.5 after 4 frames); vary the size of the small flames on the left log (three height classes) and drop one or two of them; remove detached parts smaller than 12 px instead of dimming them; anchor the bases on the log top edges. | `FLAME_NOISE`, `DETACHED_DIM`, base and `fuel` in `art/upic_fire.py` | Tongues that stretch and lean instead of being replaced; no gas-jet row. | Changed bytes per frame should fall (slower change), but confirm the largest frame. No dither on the flame edges: it would add bytes to the longest frame. Yes. |
| 9 | **Level headroom.** Scale the per-frame levels so that level plus burn offset stays below 63 at the top of the burn table (or reduce `BURN_SPAN` from 20 to about 14). | `smooth_levels`, `BURN_SPAN` in `art/upic_build.py` | The room light no longer flat-tops in bright burn phases (now 5-10 % of the frames). | Lower flicker amplitude if the levels are compressed; prefer the smaller burn span. Yes. |
| 10 | **Window still.** Moon: solid disc with a plain 1 px edge, no checkerboard fringe. Snow field: flat entry 15 with an irregular hand-drawn upper edge and flat entry 14 shadows, no checkerboard. | `flat_window` in `art/upic_build.py` | Only falling snow shows single pixels; no mesh. | The capture check expects flakes over entries 0, 14 and 15 only, which this keeps. Yes. |
| 11 | **Confirm the frame time.** Read `work_peak` and the skip counters on a full-length C64U run of the round-3 build and compare with the master's 2,461. | Capture telemetry | A known margin before further per-frame work is added. | Needs hardware time. |

Not proposed: any change to the tree LEDs (user verdict); a different breathing gain by distance (needs more
palette entries); moving shadows and window reflections (as in round 1).

Suggested order: 1, 2, 3, 4 (the candles, one rebuild of the still and the candle images); then 5, 6, 7, 8
together (one rebuild of the fire texture) with 9; then 10; 11 on the next hardware run.

## Evidence images (`realism2/`)

- `01-low-vs-high-fire-frames-8677-985.png`: lowest and highest flame emission of the capture, full frame.
- `02-fire-strip-frames-4000-step2.png`: 12 fire images, every second frame, two rows 0.24 s apart.
- `03-fire-smallest-median-largest-frames-8677-7041-985.png`: firebox at 4x.
- `04-candles-wall-pixel-and-crt-frame-4000.png`: candles and wall, pixels (top) and CRT view (bottom).
- `05-candle-bodies-12x-frame-4000.png`: the three candles at 12x.
- `06-crt-model-frame-7041.png`: full frame, CRT view.
- `07-tree-led-bright-438-dim-228-crt.png`: tree at the brightest and dimmest LED phase, and the CRT view.
- `08-window-frame-4000-still-1s-trails-crt.png`: window frame, its still, 1 s of flake trails, CRT view.
- `09-rug-hearth-floor-frame-4000.png`, `10-firebox-mantel-jambs-frame-4000.png`: zooms.
- `11-halo-experiment-current-ordered-compact.png`: the halo as captured, the same glow with an ordered 4 x 4
  dither, and a compact aura (pixels left, CRT view right). The compact row is a rough sketch of item 2.
- `12-fire-level-room-light-segments-spectrum.png`: emission and room light over 12 s, the segment sequence of
  the capture, the spectrum of the flame area.
- `13-candle-left-32-images-by-frequency.png`: all 32 images of the left candle, most used first.
