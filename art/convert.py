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

WOOD, WARM, TREE, WINDOW, HALO, TIMBER = range(6)
RAMPS = (
    (0, 9, 11, 8, 12, 15, 1),
    (0, 9, 2, 8, 10, 7, 1),
    (0, 11, 5, 13),
    (0, 6, 14, 3, 15, 1),
    (0, 9, 8, 10, 7, 1),
    (0, 9, 8, 12, 15, 1),
)

# Display coordinates after cropping. Rectangles are right/bottom exclusive.
REGIONS = {
    "a": (
        (TREE, ((0, 71), (34, 22), (55, 39), (53, 67),
                (73, 124), (65, 143), (42, 167), (0, 162))),
        (WINDOW, (255, 25, 309, 101)),
        (WARM, (101, 77, 204, 139)),
        (WARM, (98, 18, 114, 44)),
        (WARM, (151, 18, 168, 44)),
        (WARM, (205, 18, 222, 44)),
    ),
    "c": (
        (TREE, ((0, 81), (39, 6), (55, 23), (61, 51),
                (77, 110), (84, 132), (59, 142), (52, 129),
                (25, 119), (13, 108), (0, 106))),
        (WINDOW, ((261, 24), (319, 9), (319, 108), (301, 108),
                  (298, 122), (261, 119))),
        (WARM, (100, 78, 220, 140)),
        (WARM, (104, 30, 121, 55)),
        (WARM, (151, 29, 170, 55)),
        (WARM, (201, 30, 217, 55)),
    ),
}
CANDLE_CENTERS = {
    "a": ((105, 28), (160, 28), (215, 28)),
    "c": ((113, 39), (161, 39), (209, 40)),
}
MODES = ("multicolor", "hires")
DITHERS = ("none", "ordered")


def load_source(path):
    """Read the source and center-crop to the 8:5 display frame."""
    with Image.open(path) as source:
        return ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"),
                            (320, 200), Image.Resampling.LANCZOS)


def display_luma(rgb):
    """Return normalized Rec. 709 luma from display RGB."""
    return (rgb @ np.array([.2126, .7152, .0722])) / 255


PALETTE_LUMA = display_luma(ULTIMATE)


def region_mask(shape):
    mask = Image.new("1", (320, 200))
    draw = ImageDraw.Draw(mask)
    if isinstance(shape[0], int):
        left, top, right, bottom = shape
        draw.rectangle((left, top, right - 1, bottom - 1), fill=1)
    else:
        draw.polygon(shape, fill=1)
    return np.asarray(mask)


def grade(source, scene):
    """Keep the source falloff while lifting the candlelight and warm highlights."""
    rgb = np.asarray(source, dtype=np.float32)
    red, green, blue = rgb.transpose(2, 0, 1)
    light = display_luma(rgb)
    warm_hue = (red > green + 8) & (green > blue + 4)
    saturation = np.ptp(rgb, axis=2) / np.maximum(rgb.max(axis=2), 1)
    ramp_ids = np.full(light.shape, WOOD, dtype=np.uint8)
    ramp_ids[warm_hue & (saturation > .64)] = TIMBER
    ramp_ids[warm_hue & (light > .58)] = WARM
    ramp_ids[(green > red) & (green > blue) & (saturation > .35)] = TREE
    ramp_ids[(blue > red + 14) & (blue >= green) & (saturation > .25)] = WINDOW

    tree_lights = np.zeros_like(warm_hue)
    for ramp, shape in REGIONS.get(scene, ()):
        inside = region_mask(shape)
        if ramp == TREE:
            branches = inside & (green >= .67 * red)
            ramp_ids[branches] = TREE
            tree_lights |= branches & warm_hue & (light > .34) & (saturation > .3)
            ramp_ids[tree_lights] = WARM
        else:
            ramp_ids[inside] = ramp

    y, x = np.ogrid[:200, :320]
    halo = np.zeros_like(light)
    for center_x, center_y in CANDLE_CENTERS.get(scene, ()):
        spread = ((x - center_x) / 11) ** 2 + ((y - center_y) / 9) ** 2
        np.maximum(halo, np.exp(-.5 * spread), out=halo)
    wall = (ramp_ids == WOOD) | (ramp_ids == TIMBER)
    halo_wall = warm_hue & wall & (halo > .10)
    ramp_ids[halo_wall] = HALO

    target = light ** 1.14 + .10 * light * (1 - light)
    room = wall | (ramp_ids == WARM)
    target += (.21 - .20 * light) * halo * (1 - light) * room
    target += .11 * light ** 3 * (ramp_ids == WARM)
    target[tree_lights] += .14 * (1 - light[tree_lights])
    # Keep dim needles near the greys and reserve light green for the top end.
    branches = ramp_ids == TREE
    target[branches] = np.interp(target[branches], (0, .16, .34, .65, 1),
                                (0, .275, .49, .64, .86))
    return ramp_ids, target.clip(0, 1)


def ordered_colors(ramp_ids, target, dither):
    """Interleave adjacent colours in proportion to their display luma."""
    threshold = .5
    if dither == "ordered":
        height, width = target.shape
        threshold = np.tile(BAYER, (height // 4, width // 4))
    desired = np.empty_like(ramp_ids)
    for index, ramp in enumerate(RAMPS):
        use = ramp_ids == index
        colors = np.asarray(ramp)
        position = np.interp(target, PALETTE_LUMA[colors], np.arange(len(colors)))
        lower = np.floor(position).astype(np.intp)
        upper = lower + (position - lower > threshold)
        desired[use] = colors[upper[use]]
    return desired


@lru_cache(maxsize=None)
def palette_choices(multicolor, background):
    if multicolor:
        local = [color for color in range(16) if color != background]
        return np.array([(background, *colors) for colors in combinations(local, 3)])
    return np.array(list(combinations(range(16), 2)))


def fit_cells(ramp_ids, target, desired, cell_width, background, ramps=RAMPS):
    """Fit the ordered samples within each VIC-II cell's colour budget."""
    def as_cells(pixels):
        return pixels.reshape(25, 8, 40, cell_width, -1).transpose(0, 2, 1, 3, 4).reshape(
            1000, 8 * cell_width, -1)

    # When a cell cannot hold all intended colours, favour a close substitute
    # on the same ramp. Bright warm accents carry extra weight in shared cells.
    on_ramp = np.zeros((len(ramps), 16), dtype=bool)
    for index, ramp in enumerate(ramps):
        on_ramp[index, list(ramp)] = True
    palette = ULTIMATE.astype(float) / 255
    chroma = palette - PALETTE_LUMA[:, None]
    chroma_error = ((chroma[:, None] - chroma) ** 2).mean(axis=-1)
    luma_error = (PALETTE_LUMA[:, None] - PALETTE_LUMA) ** 2
    distances = (luma_error + .65 * chroma_error)[desired] + .06 * ~on_ramp[ramp_ids]
    accent = (ramp_ids == WARM) & (target > .55)
    weights = np.where(accent, 3, 1)
    costs = as_cells(distances * weights[..., None])
    choices = palette_choices(cell_width == 4, background)
    palettes = np.empty((1000, choices.shape[1]), dtype=np.uint8)
    for start in range(0, len(palettes), 32):
        batch = costs[start:start + 32]
        errors = batch[:, :, choices[:, 0]]
        for slot in range(1, choices.shape[1]):
            np.minimum(errors, batch[:, :, choices[:, slot]], out=errors)
        palettes[start:start + len(batch)] = choices[errors.sum(axis=1).argmin(axis=1)]

    slots = np.take_along_axis(as_cells(distances), palettes[:, None, :], axis=-1).argmin(axis=-1)
    return palettes, slots.reshape(1000, 8, cell_width)


def render_preview(indices, palette=ULTIMATE):
    return Image.fromarray(palette[indices]).resize((640, 400), Image.Resampling.NEAREST)


def convert(source, mode, dither, background, output, scene=None):
    multicolor = mode == "multicolor"
    cell_width = 4 if multicolor else 8
    ramp_ids, target = grade(source, scene)
    if multicolor:
        # Average the target of each horizontal pair. The brighter sample
        # provides its ramp so narrow flames and tree lights keep their hue.
        pairs = target.reshape(200, 160, 2)
        ramp_ids = np.take_along_axis(ramp_ids.reshape(200, 160, 2),
                                    pairs.argmax(axis=-1, keepdims=True), axis=-1)[..., 0]
        target = pairs.mean(axis=-1)
    desired = ordered_colors(ramp_ids, target, dither)
    palettes, slots = fit_cells(ramp_ids, target, desired, cell_width, background)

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
    indices = indices.reshape(25, 40, 8, cell_width).transpose(0, 2, 1, 3).reshape(200, 40 * cell_width)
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
    modes = MODES if args.mode == "all" else (args.mode,)
    dithers = DITHERS if args.dither == "all" else (args.dither,)
    for mode in modes:
        for dither in dithers:
            output = args.output
            if args.mode == "all" or args.dither == "all":
                output /= f"{mode}-{dither}"
            convert(source, mode, dither, args.background, output, mask)


if __name__ == "__main__":
    main()
