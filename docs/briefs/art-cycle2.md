# Brief: art cycle 2, C64-aware colour mapping (Codex)

Repository `/home/chris/dev/c64/sid-noel`. Work only in `art/` and the "Visual" section of `docs/STATE.md`.
Read `art/convert.py`, `art/out/contact.png` and `docs/STATE.md` first. No hardware.

## Findings from cycle 1 (Claude review of contact.png)

- The fire converts to light green and yellow-green, the walls and floor to olive. The scene reads as sickly
  green instead of warm amber. Cause: plain nearest-colour (perceptual distance) mapping with the muted Pepto
  palette picks light green for saturated yellow-orange and brown/olive for wood.
- Dither noise is spread over all dark areas; the image looks grainy rather than painted.
- Source paintings A and C are both good. A is the most beautiful; C has simpler shapes. Keep both in play.

## Changes

1. Palette: the target is the Ultimate's own default palette (`default.vpl`, the C64U setting
   "Palette Definition"), from `1541ultimate/software/u64/u64_config.cc`:
   `000000 F7F7F7 8D2F34 6AD4CD 9835A4 4CB442 2C29B1 EFEF5D 984E20 5B3800 D1676D 4A4A4A 7B7B7B 9FEF93 6D6AEF B2B2B2`.
   Use it for matching and for all previews (keep Pepto only as a secondary preview).
2. Colour ramps instead of free nearest-colour. Define luminance ramps and only mix (dither) between
   **adjacent colours of one ramp**:
   - warm/fire: 0 black, 9 brown, 2 red, 8 orange, 10 light red, 7 yellow, 1 white
   - wood/stone: 0 black, 9 brown, 11 dark grey, 8 orange, 12 grey
   - tree: 0 black, 11 dark grey, 5 green, 13 light green (sparingly)
   - window/night: 0 black, 6 blue, 14 light blue, 3 cyan, 15 light grey, 1 white
   Assign each pixel a ramp by hue/saturation of the source (with region overrides from a small
   hand-made mask, see 3), then map its lightness onto the ramp. Grade the source first (curves) so
   the important planes land on ramp colours rather than between them.
3. Region masks: a simple per-region rule table (rectangles/polygons in 320x200 coordinates) that
   forces a ramp: fire and embers = warm; window glass = window; tree = tree; everything else wood
   unless the source hue says otherwise. Keep it small and readable.
4. Dithering: only where a gradient needs it (fire glow on the hearth, window light, mantel light).
   Use ordered 2x2/4x4 patterns between two adjacent ramp colours; flat colour elsewhere. Large dark
   areas should be flat black/brown/dark grey, not noisy. Stable and deterministic.
5. Cell constraint (multicolour: background + 3 per 4x8 cell): choose background black. When a cell
   needs more colours than allowed, prefer keeping the brightest warm accents (flame, candle, tree light).
6. Output for the best result: native files as before plus `art/out/best/preview.png` (Ultimate palette,
   640x400) and `art/out/contact2.png` with A and C side by side: source, cycle-1 best, cycle-2 result.

## Acceptance (self-check before you finish)

Look at your previews. Fire must read as yellow/orange/red with a white-hot core, not green. Wood must
read brown/orange, not olive. The window must read as cool blue night. Dark areas must not be grainy.
Write 10 lines max in STATE.md "Visual": which candidate, why, remaining weaknesses.

## Final message

Files and a 15-line summary.
