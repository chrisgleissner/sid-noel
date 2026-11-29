# Brief: source artwork and native conversion experiments (Codex, image generation)

Repository: `/home/chris/dev/c64/sid-noel` (read `docs/STATE.md`). Work only in `art/` and the "Visual"
section of `docs/STATE.md`.

## Part 1: source artwork

Use your image generation tool to create original artwork. Produce **three** distinct candidates,
then save each as lossless PNG in `art/source/` (`candidate-a.png` ...) plus a JPEG export
(quality 95) of each (the production is "JPEG-derived": the JPEG is the documented source; the PNG is
the lossless master). Record the exact prompts in `art/source/PROMPTS.md`.

Scene (one stationary view, seated eye level, landscape 3:2 or wider, at least 1536 px wide):

- An inviting, beautifully furnished winter retreat at night. The **fireplace is the visual centre and
  principal focal point**: stone or brick surround, a wooden mantel, a real wood fire with glowing
  embers. A tasteful Christmas tree to one side (warm small lights, few restrained ornaments), a
  window to the other side showing a cool blue snowy night with falling snow.
- Warm amber and golden firelight, natural wood, deep greens, a few candles on the mantel, restrained
  decoration, cool blue light from the window. Convincing depth and soft shadows. It should feel like a
  living painting: no people, no animals, no text, no logos, no glitter, no kitsch, no cartoon style.

Design constraints for a Commodore 64 conversion (important; put them in the prompt in your own words):

- The final image is 160x200 "fat" pixels (multicolour bitmap) or 320x200, 16 fixed C64 colours, max
  4 colours per 4x8 pixel cell. So: large, clearly separated shapes; strong value structure; few
  fine details; no busy textures or tiny high-contrast patterns; dark surroundings around the bright
  fire; gradients that can be expressed with dithering between neighbouring C64 colours (black,
  dark grey, brown, orange, light red, yellow, white for warm light; blue, light blue, cyan for
  the window; green, dark grey for the tree).
- Keep the fire, candles, tree lights and window clearly separated regions (they will be animated).
- Leave the composition readable at 320x200 when downscaled: check by downscaling yourself.

## Part 2: conversion experiments

Write `art/convert.py` (Python 3, PIL + numpy only) that converts a source image to:

1. C64 multicolour bitmap (160x200, background colour global, 3 colours per 4x8 cell),
2. C64 hires bitmap (320x200, 2 colours per 8x8 cell),

with per-cell colour selection by error minimisation in a perceptual space (e.g. CIELAB or OKLab),
using a measured C64 palette (Pepto/Colodore; cite which). Try: no dithering, ordered (Bayer 4x4 on
fat pixels), and a cell-aware error diffusion with reduced strength. Stable (deterministic) output.
Write native data files (`bitmap.bin` 8000 bytes, `screen.bin` 1000, `color.bin` 1000, background
colour) and a preview PNG rendered with the same palette at 2x pixel aspect where appropriate
(320x200 -> 640x400 nearest, multicolour pixels doubled horizontally).

Produce `art/out/contact.png`: for each candidate, source downscaled + the best two conversions.
Pick the best candidate and conversion with a short written rationale in `docs/STATE.md`
("Visual" section, max 15 lines), and list the regions (pixel boxes in 320x200 coordinates) of
fire, embers, candles, tree lights and window glass.

Do not touch the hardware in this task. Keep it simple: one script, no framework.

## Final message

Files, the chosen candidate and conversion, regions, and weaknesses you see. Under 40 lines.
