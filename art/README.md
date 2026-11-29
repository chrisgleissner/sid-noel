# VIC-II artwork conversion

[Prompts and source provenance](source/PROMPTS.md) · [Cycle 3 comparison](out/contact3.png) · [Cycle 2 comparison](out/contact2.png) · [Cycle 1 archive](out/contact.png)

With Pillow and NumPy in the project virtual environment, run
`.venv/bin/python art/convert.py art/source/candidate-c.jpg art/out/best`
to reproduce the selected multicolour bitmap. Use `--mode all --dither all`
to compare both bitmap modes with flat and ordered output. The converter infers
the scene regions from the Candidate A and C filenames. Use `--mask a` or
`--mask c` with renamed sources and `--mask none` for hue-based assignment alone.

The converter center-crops the JPEG to 8:5 and downsamples to 320×200.
It grades the continuous source luma, with a gentle shadow curve and local
adjustments for candle halos, flame highlights and tree lighting. Hue,
saturation and scene masks determine the ramps. Multicolour averages
horizontal pairs of graded samples to work at 160×200. A 4×4 Bayer pattern
mixes adjacent colours by their display luma across the frame. The cell fit
uses global black and three local colours from the Ultimate's `default.vpl`.
It gives bright warm accents extra weight when choosing among competing colours.

| File | Bytes | Format |
| --- | ---: | --- |
| `bitmap.bin` | 8000 | Screen order, eight raster bytes per cell, leftmost pixel in the high bits |
| `screen.bin` | 1000 | Multicolour codes `01`/ `10` in high/low nibbles. Hires `1`/ `0` in high/low nibbles |
| `color.bin` | 1000 | Multicolour code `11` in the low nibble. All zero in hires |
| `background.bin` | 1 | VIC-II `$D021` value and multicolour code `00` |
| `preview.png` | — | 640×400 nearest-neighbour rendering with the Ultimate default palette |
| `preview-pepto.png` | — | Secondary 640×400 rendering of the same indices with Pepto PAL |

The cycle 3 comparison lays out the source, cycle 2 and cycle 3 for Candidates
A and C. For each candidate, both cycles are measured against the same cycle 3
graded source. The normalized Rec. 709 display luma and the graded target are
blurred at 320×200 with a Gaussian of σ = 2 display pixels before taking mean
absolute error.

| Candidate | Cycle 2 MAE | Cycle 3 MAE |
| --- | ---: | ---: |
| A | 0.056691 | 0.007694 |
| C | 0.053168 | 0.007780 |

The cycle 2 comparison also puts Candidates A and C side by side. Its middle row
replays the cycle 1 multicolour diffusion binaries with the Ultimate palette
so both conversion rows use the same display colours. The cycle 1 archive
shows the original Pepto previews.

## Native animation package

```sh
.venv/bin/python art/animate.py build/ref.reu build/animation.reu
native/build.sh build/animation.reu
```

The packager uses NumPy, Pillow and SciPy with the lossless Candidate C master.
Cycle 4 starts from the cycle 3 exposure and fits each free VIC-II bitmap cell
against a 4× nearest-neighbour display model with a Gaussian blur (σ = 0.9
VIC display pixels). It ranks legal palettes, starts pixel searches from solid
and high-pass noise seeds, and scores the blurred result in OKLab. The fit
weighs the tree, candles, fire, window and chair faces. A texture cost
favours connected shading on low-contrast surfaces. Fire and window cells
retain the palettes required by their animation, and lamp cells reserve
their warm colours and green needles.

The packager preserves the supplied score bytes. It writes the bitmap and
effect tables at REU `$010000`, the fire clips at `$020000`, and the music
stream at `$820000`. `ANM4` uses the cycle 3 layout and particle scheduler.
Pass `--cycle 3` to rebuild `ANM3`. Copy the three files named `sidnoel` in
`build/` into the release directory on USB or SD. Use a 16 MiB REU and the
platform's turbo register mode.

[Native REU layout](../docs/STATE.md#animated-release-layout) ·
[Animation cycle 4 captures and metrics](../docs/STATE.md#animation-cycle-4)
