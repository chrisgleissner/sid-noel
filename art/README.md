# VIC-II artwork conversion

[Prompts and source provenance](source/PROMPTS.md) · [Cycle 2 comparison](out/contact2.png) · [Cycle 1 archive](out/contact.png)

With Pillow and NumPy in the project virtual environment, run
`.venv/bin/python art/convert.py art/source/candidate-c.jpg art/out/best`
to reproduce the selected multicolour bitmap. Use `--mode all --dither all`
to compare both bitmap modes with flat and ordered output. The converter infers
the scene regions from the Candidate A and C filenames. Use `--mask a` or
`--mask c` with renamed sources and `--mask none` for hue-based assignment alone.

The converter center-crops the JPEG to 8:5 and downsamples to 320×200.
Multicolour averages adjacent horizontal pixels to work at 160×200. Each pixel
gets a colour ramp based on hue, saturation and the scene masks. Grade curves
place the source's OKLab lightness along that ramp. The converter fits each
multicolour cell to global black and three local colours from the Ultimate's
`default.vpl`, with extra weight for bright warm accents. A 4×4 Bayer pattern
mixes adjacent ramp colours in lit areas where both colours fit the cell.

| File | Bytes | Format |
| --- | ---: | --- |
| `bitmap.bin` | 8000 | Screen order, eight raster bytes per cell, leftmost pixel in the high bits |
| `screen.bin` | 1000 | Multicolour codes `01`/ `10` in high/low nibbles. Hires `1`/ `0` in high/low nibbles |
| `color.bin` | 1000 | Multicolour code `11` in the low nibble. All zero in hires |
| `background.bin` | 1 | VIC-II `$D021` value and multicolour code `00` |
| `preview.png` | — | 640×400 nearest-neighbour rendering with the Ultimate default palette |
| `preview-pepto.png` | — | Secondary 640×400 rendering of the same indices with Pepto PAL |

The cycle 2 comparison puts Candidates A and C side by side. The middle row
replays the cycle 1 multicolour diffusion binaries with the Ultimate palette
so both conversion rows use the same display colours. The cycle 1 archive
shows the original Pepto previews.
