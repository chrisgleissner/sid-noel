# Brief: art cycle 3, gradients and depth (Codex)

Repository `/home/chris/dev/c64/sid-noel`; work only in `art/` and the "Visual" section of `docs/STATE.md`. No hardware.
Read `art/out/contact2.png` first.

## Review of cycle 2 (Claude)

Colours are now right (warm fire, brown wood, blue window). Remaining problems, most important first:

1. Posterised and flat: large uniform brown areas, hard bands, no light falloff. The painting's depth comes
   from the fire's light fading into the room; the conversion has lost it.
2. The fire has too few tonal steps; it reads as a flat sticker, not glowing flames.
3. Tree green is too saturated and cartoon-like; light green should be rare (highlights only).
4. Candles and their glow on the wall/mantel are weak; the glow halos are lost.

## Changes

- Restore tonal gradients everywhere: map lightness onto the ramp with ordered dithering (4x4 Bayer on
  fat pixels, optionally with a 50% checker as the only mid step) between adjacent ramp colours,
  across the whole image, not only locally. Shadows may fade black <-> brown <-> dark grey with dither.
  Calm ordered patterns are preferable to diffusion grain.
- Light falloff: the fire is the light source; brightness of wood/stone should fall off smoothly from the
  hearth. Preserve the source luminance structure (after gentle grading) instead of quantising first.
- Fire: use the full warm ramp (red, orange, light red, yellow, white core) with dithered transitions;
  keep the flame silhouettes of the source.
- Tree: mostly dark grey/green with dither, light green only on a few highlights; lights stay yellow/orange.
- Candle glow: soft dithered halos (orange/light red/brown) on the wall behind the candles.
- Check the result numerically too: compare blurred luminance (Gaussian ~2 px at 320x200) of the
  preview against the graded source; report the mean absolute error for cycle 2 and cycle 3.

Output `art/out/best/` (native files + preview, overwrite) and `art/out/contact3.png`: for A and C,
source / cycle 2 / cycle 3. Update STATE.md "Visual" (max 10 lines). Do not commit.
Final message: 15 lines.
