#!/usr/bin/env python3
"""Convert a painting to VIC-II bitmap data and 640×400 palette previews."""

import argparse
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps


# Ultimate default.vpl (1541ultimate/software/u64/u64_config.cc).
ULTIMATE = np.frombuffer(bytes.fromhex(
    "000000 f7f7f7 8d2f34 6ad4cd 9835a4 4cb442 2c29b1 efef5d "
    "984e20 5b3800 d1676d 4a4a4a 7b7b7b 9fef93 6d6aef b2b2b2"
), dtype=np.uint8).reshape(16, 3)
# Philip Timmermann's Pepto PAL palette, as distributed with VICE.
PEPTO = np.frombuffer(bytes.fromhex(
    "000000 ffffff 68372b 70a4b2 6f3d86 588d43 352879 b8c76f "
    "6f4f25 433900 9a6759 444444 6c6c6c 9ad284 6c5eb5 959595"
), dtype=np.uint8).reshape(16, 3)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6],
                   [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16

WOOD, WARM, TREE, WINDOW = range(4)
RAMPS = (
    (0, 9, 11, 8, 12),
    (0, 9, 2, 8, 10, 7, 1),
    (0, 11, 5, 13),
    (0, 6, 14, 3, 15, 1),
)
# Source OKLab lightness -> ramp position. Plateaus hold large planes at a
# single colour. Use ramp order even where hardware colours are close in lightness.
GRADES = (
    ((0, .19, .27, .35, .39, .45, .52, .62, .77, .9),
     (0, 0, 1, 1, 1.2, 2, 3, 3, 4, 4)),
    ((0, .22, .31, .37, .46, .55, .71, .78, .84, .875, .93),
     (0, 0, 1, 1, 2, 3, 3, 4, 5, 5, 6)),
    ((0, .18, .23, .25, .32, .61, .76, .94),
     (0, 0, 1, 1, 2, 2, 2.4, 3)),
    ((0, .20, .31, .39, .50, .65, .76, .88, .99),
     (0, 0, 1, 1, 2, 3, 3, 4, 5)),
)
WOOD_WARM_GRADE = ((0, .19, .26, .43, .45, .48, .69, .82, 1),
                   (0, 0, 1, 1, 2, 3, 3, 4, 4))

# Display coordinates after cropping. Rectangles are right/bottom exclusive.
# Each rule is (ramp or None, allow dither, rectangle or polygon).
REGIONS = {
    "a": (
        (TREE, False, ((0, 71), (34, 22), (55, 39), (53, 67),
                       (73, 124), (65, 143), (42, 167), (0, 162))),
        (WINDOW, True, (255, 25, 309, 101)),
        (None, True, (87, 10, 231, 42)),
        (WARM, False, (101, 77, 204, 139)),
        (WARM, False, (98, 18, 114, 44)),
        (WARM, False, (151, 18, 168, 44)),
        (WARM, False, (205, 18, 222, 44)),
        (None, True, (77, 139, 231, 169)),
    ),
    "c": (
        (TREE, False, ((0, 81), (39, 6), (55, 23), (61, 51),
                       (77, 110), (84, 132), (59, 142), (52, 129),
                       (25, 119), (13, 108), (0, 106))),
        (WINDOW, True, ((261, 24), (319, 9), (319, 108), (301, 108),
                        (298, 122), (261, 119))),
        (None, True, (90, 24, 230, 56)),
        (WARM, False, (100, 78, 220, 140)),
        (WARM, False, (104, 30, 121, 55)),
        (WARM, False, (151, 29, 170, 55)),
        (WARM, False, (201, 30, 217, 55)),
        (None, True, (83, 145, 228, 177)),
    ),
}
MODES = ("multicolor", "hires")
DITHERS = ("none", "ordered")


def load_source(path):
    """Read the source and center-crop to the 8:5 display frame."""
    with Image.open(path) as source:
        return ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"),
                            (320, 200), Image.Resampling.LANCZOS)


def lightness(rgb):
    """Return OKLab lightness for 8-bit sRGB."""
    rgb = rgb / 255
    linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    lms = linear @ np.array([
        [.4122214708, .5363325363, .0514459929],
        [.2119034982, .6806995451, .1073969566],
        [.0883024619, .2817188376, .6299787005],
    ]).T
    return np.cbrt(lms) @ np.array([.2104542553, .7936177850, -.0040720468])


ULTIMATE_LIGHTNESS = lightness(ULTIMATE)


def grade(image, regions, dither):
    """Assign a ramp and grade each pixel, with scene masks drawn at display size."""
    rgb = np.asarray(image, dtype=np.float32)
    light = lightness(rgb)
    red, green, blue = rgb.transpose(2, 0, 1)
    saturation = np.ptp(rgb, axis=2) / np.maximum(rgb.max(axis=2), 1)
    warm_hue = (red > green) & (green >= blue) & (red - blue > 16)
    tree_lights = warm_hue & (light > .48) & (saturation > .3)
    ramp_ids = np.full(light.shape, WOOD, dtype=np.uint8)
    ramp_ids[warm_hue & (light > .77) & (saturation > .68)] = WARM
    ramp_ids[(green > red) & (green > blue) & (saturation > .35)] = TREE
    ramp_ids[(blue > red + 14) & (blue >= green) & (saturation > .25)] = WINDOW

    gradient = np.zeros(light.shape, dtype=bool)
    lights = np.zeros(light.shape, dtype=bool)
    for ramp, allow_dither, shape in regions:
        mask = Image.new("1", (320, 200))
        draw = ImageDraw.Draw(mask)
        if len(shape) == 4 and isinstance(shape[0], int):
            left, top, right, bottom = shape
            draw.rectangle((left, top, right - 1, bottom - 1), fill=1)
        else:
            draw.polygon(shape, fill=1)
        inside = np.asarray(mask.resize(image.size, Image.Resampling.NEAREST))
        if ramp is not None:
            ramp_ids[inside] = ramp
        if ramp == TREE:
            ramp_ids[inside & (green < .67 * red)] = WOOD
            lights |= inside & tree_lights & (green > .56 * red)
            ramp_ids[lights] = WARM
        gradient[inside] = allow_dither

    tone = np.empty_like(light)
    for ramp, (inputs, outputs) in enumerate(GRADES):
        use = ramp_ids == ramp
        tone[use] = np.interp(light[use], inputs, outputs)
    warm_wood = (ramp_ids == WOOD) & warm_hue & (saturation > .57)
    tone[warm_wood] = np.interp(light[warm_wood], *WOOD_WARM_GRADE)
    tone[lights] = np.interp(light[lights], (.48, .62, .77, .93), (3, 4.75, 5, 6))

    # Only dither lit gradients. Treat the index on either side of the graded
    # tone as a pair, so a cell forced to drop a colour loses that mix.
    threshold = np.full(light.shape, .5)
    if dither == "ordered":
        gradient &= light >= .38
        pattern = .5 + .65 * (BAYER - .5)
        threshold[gradient] = np.tile(pattern, (50, image.width // 4))[gradient]
    return ramp_ids, tone, threshold


@lru_cache(maxsize=None)
def palette_choices(multicolor, background):
    if multicolor:
        local = [color for color in range(16) if color != background]
        return np.array([(background, *colors) for colors in combinations(local, 3)])
    return np.array(list(combinations(range(16), 2)))


def fit_cells(ramp_ids, tone, threshold, cell_width, background):
    """Choose legal palettes and keep ordered mixes on adjacent ramp colours."""
    def as_cells(pixels):
        return pixels.reshape(25, 8, 40, cell_width, -1).transpose(0, 2, 1, 3, 4).reshape(
            1000, 8 * cell_width, -1)

    # Map hardware indices back to order within each ramp. Unrelated hues
    # receive a high cost and will lose to any available colour from the ramp.
    positions = np.full((len(RAMPS), 16), np.nan)
    for index, ramp in enumerate(RAMPS):
        positions[index, list(ramp)] = np.arange(len(ramp))
    positions = positions[ramp_ids]
    target_light = np.empty_like(tone)
    for index, ramp in enumerate(RAMPS):
        use = ramp_ids == index
        target_light[use] = np.interp(tone[use], np.arange(len(ramp)),
                                      ULTIMATE_LIGHTNESS[list(ramp)])
    # Retain the ramp steps as the primary cost, with the Ultimate's measured
    # palette lightness adding a penalty for dropping across wide gaps.
    distances = (positions - tone[..., None]) ** 2
    distances += 4 * (ULTIMATE_LIGHTNESS - target_light[..., None]) ** 2
    distances = np.where(np.isnan(distances), 64 + tone[..., None] ** 2, distances)

    # Warm highlights get a higher weight during fitting. In crowded cells
    # one candle or tree light can survive among many pixels of wall/branches.
    accent = (ramp_ids == WARM) & (tone >= 4.5)
    weights = np.where(accent, 4 + 4 * (tone - 4.5), 1)
    costs = as_cells(distances * weights[..., None])
    choices = palette_choices(cell_width == 4, background)
    palettes = np.empty((1000, choices.shape[1]), dtype=np.uint8)
    for start in range(0, len(palettes), 32):
        batch = costs[start:start + 32]
        errors = batch[:, :, choices[:, 0]]
        for slot in range(1, choices.shape[1]):
            np.minimum(errors, batch[:, :, choices[:, slot]], out=errors)
        palettes[start:start + len(batch)] = choices[errors.sum(axis=1).argmin(axis=1)]

    indices = palettes[:, None, :]
    available = np.take_along_axis(as_cells(positions), indices, axis=-1)
    target = as_cells(tone)
    lower, upper = np.floor(target), np.ceil(target)
    pair = (available == lower).any(axis=-1) & (available == upper).any(axis=-1)
    ordered = np.where(target - lower > as_cells(threshold), upper, lower)
    slots = np.take_along_axis(as_cells(distances), indices, axis=-1).argmin(axis=-1)
    slots[pair] = (available == ordered).argmax(axis=-1)[pair]
    return palettes, slots.reshape(1000, 8, cell_width)


def render_preview(indices, palette=ULTIMATE):
    return Image.fromarray(palette[indices]).resize((640, 400), Image.Resampling.NEAREST)


def convert(source, mode, dither, background, output, regions=()):
    multicolor = mode == "multicolor"
    cell_width = 4 if multicolor else 8
    image = source.resize((160, 200), Image.Resampling.BOX) if multicolor else source
    ramp_ids, tone, threshold = grade(image, regions, dither)
    palettes, slots = fit_cells(ramp_ids, tone, threshold, cell_width, background)

    # One byte per raster row within each cell, then cells in screen order.
    # Multicolor codes: 00=$D021, 01=screen high, 10=screen low, 11=color RAM.
    # Hires codes: 0=screen low, 1=screen high. Color RAM is unused.
    bits_per_pixel = 2 if multicolor else 1
    shifts = np.arange(8 - bits_per_pixel, -1, -bits_per_pixel)
    bitmap = (slots << shifts).sum(axis=-1).astype(np.uint8)
    low_slot = 2 if multicolor else 0
    screen = ((palettes[:, 1] << 4) | palettes[:, low_slot]).astype(np.uint8)
    color = palettes[:, 3].astype(np.uint8) if multicolor else np.zeros(1000, dtype=np.uint8)

    output.mkdir(parents=True, exist_ok=True)
    (output / "bitmap.bin").write_bytes(bitmap.tobytes())
    (output / "screen.bin").write_bytes(screen.tobytes())
    (output / "color.bin").write_bytes(color.tobytes())
    (output / "background.bin").write_bytes(bytes([background]))

    indices = palettes[np.arange(1000)[:, None, None], slots]
    indices = indices.reshape(25, 40, 8, cell_width).transpose(0, 2, 1, 3).reshape(200, image.width)
    render_preview(indices).save(output / "preview.png")
    render_preview(indices, PEPTO).save(output / "preview-pepto.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mode", choices=(*MODES, "all"), default="multicolor")
    parser.add_argument("--dither", choices=(*DITHERS, "all"), default="ordered")
    parser.add_argument("--background", type=int, choices=range(16), default=0,
                        help="Global VIC-II background palette index (default: black)")
    parser.add_argument("--mask", choices=(*REGIONS, "none"),
                        help="Scene masks (default: inferred from candidate-a/c filename)")
    args = parser.parse_args()

    source = load_source(args.source)
    mask = args.mask or args.source.stem.removeprefix("candidate-")
    regions = REGIONS.get(mask, ())
    modes = MODES if args.mode == "all" else (args.mode,)
    dithers = DITHERS if args.dither == "all" else (args.dither,)
    for mode in modes:
        for dither in dithers:
            output = args.output
            if args.mode == "all" or args.dither == "all":
                output /= f"{mode}-{dither}"
            convert(source, mode, dither, args.background, output, regions)


if __name__ == "__main__":
    main()
