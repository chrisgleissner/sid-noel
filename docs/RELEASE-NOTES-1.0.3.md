# Release 1.0.3

## Summary

Release 1.0.3 changes the picture and the animation of 1.0.2. The music, the cycle length (45 min 39 s), the
program's file names, the keys and the requirements are the same; `sidnoel.cfg` is unchanged.

- **Calm, living candles.** Each flame sways gently on its own and stands nearly still in calm air. When the wind
  outside draws air through the window, the flames lean towards it, flicker faster and get shorter, the nearest
  first. The wax glows orange in the firelight and brightens and dims with the fire, like the rug.
- **A warmer room.** The room is brighter and the lit surfaces are orange again instead of beige.
- **The window.** The moon is a round disc high in the sky, the snow under it is dark with moonlit glints instead of
  a bright patch, and a stray dot of moonlight on a fir top is gone.
- **A calmer fire.** The flames rise at a steady pace instead of speeding up and slowing down every few seconds.

Package: `christmas-after-dark.zip`, SHA-256 0067567e73ff5a026d07e3fcb45e4d343219db3db923233e21aa51bca2e7ed22
(REU image build id 6d3223fd, as in 1.0.2: the music data is unchanged).

## Changes in detail



- Window, fir: a lone 2 x 2 dot of moonlight on the fir top nearest the moon is gone (fix A). Detached black
  specks of up to 4 pixels in the window sky become sky.
- Window, moon: the moon is the rasterised ideal disc, round on the display (9 x 9 pixels, mirror-symmetric), on
  plain sky instead of a 15 x 12 pixel blob (fix B). It sits high in the sky, on the golden section of the
  window's width, above the line of the mantel (the user chose the highest of three heights).
- Window, snow: the ground under the moon no longer reads as a bright lake (fix B2). It is dark snow with a sparse
  sprinkle of moonlit glints, denser towards the horizon, and fir shadows that radiate from the point on the
  horizon below the moon.
- Candles: each candle changes its image on most frames instead of 2.6-6.8 % of them, and the three flames lean
  together towards the window in windy spells (fix C). Only the snow's slow mean wind moves them; its gusts and
  eddies do not, so the link to the weather is not a fixed reply to each gust. All three can be redrawn in one
  frame, at most 180 REU bytes.
- Fire: calmer motion (F0). The rise speed changes smoothly within each 2.56 s segment (by at most 0.5 rows per
  frame), and the turbulence keeps the same strength throughout each segment instead of swelling in the middle,
  so the flicker no longer speeds up and slows down every few seconds.
- Candles after the review of the scene-fix video: each flame sways slowly and gently on its own (one sway in
  about 5 s, the three a third of a turn apart) and stands still otherwise; it flickers faster and harder, leans
  towards the window and gets shorter only when the wind outside draws air through the window frame. One lean
  step moves the tip 0.5 px (0.3 px before), from -2.5 to +2.9 px. A first version flickered on every frame even in
  still air, which the user found too hectic ("as though the candles are standing in extremely turbulent air");
  on the C64U the candle images now change on 11-16 % of frames (that version: 99.5 %). The candle bodies are
  flame orange on the lit side and the firelight colour across the body, so they brighten and dim with the fire
  like the rug (on the C64U: body brightness standard deviation 4.1, scene-fix video 1.1, 1.0.1 2.4), with a larger
  warm glow on the wall round each flame.
- Colour after the same review: the room is lit more brightly (its dark share had grown to 40 % against 25 % in
  1.0.1) and the lit tones are orange again instead of beige (entry 6 at a middle fire level (183, 101, 33); 1.0.1
  (155, 79, 34), scene-fix video (184, 117, 69)). Room lightness on the C64U: OKLab L 0.328 (1.0.1: 0.327,
  scene-fix video: 0.318).

## Verification

- Host: the test suite passes except the two `tests/test_render.py` cases that also fail on 1.0.2 (the music render
  traces no context for window 0). `tests/test_frame_budget.py` runs the candle code in py65 against
  `art/candle_model.py` frame for frame.
- C64U, 13 December 2026, RAM-only settings restored afterwards. Probe of 120 s: 0 gaps, 0 bad frames,
  `effects_peak` 2,067 (limit 2,365); the candle model predicted all three candle images on 5,500 of 5,500 frames.
  Full recording of 5,538 s: 277,576 frames compared, 0 alignment mismatches, `effects_peak` 2,191, `work_peak`
  2,699, no late music interrupts and no overruns.
- The recording showed 4 one-frame picture glitches (the whole picture shifted by a few pixels for one frame:
  frames 158234, 164159, 191754, 233485) and lost 10 frames on the network. In the video each was replaced by a
  repeat of the previous frame. Their cause is not established; release 1.0.2 had two similar glitches.
- Video: `capture/out/upic/candles4/export-crt/christmas-after-dark-6x.mp4` (4:33:54, 823,752 frames, SHA-256
  07ceedf7e52fa61bb1eed6927fcd2f5f92964fd7c543df0daa92ac2e8dca09a5); all export checks passed, including
  audio/video sync.
