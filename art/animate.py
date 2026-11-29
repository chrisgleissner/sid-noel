#!/usr/bin/env python3
"""Grade Candidate C and pack native animation assets around an existing score."""

import argparse
from dataclasses import dataclass
from pathlib import Path
from zlib import crc32

import numpy as np
from convert import (
    BAYER,
    CANDLE_CENTERS,
    HALO,
    PALETTE_LUMA,
    RAMPS,
    REGIONS,
    TIMBER,
    TREE,
    WINDOW,
    WOOD,
    display_luma,
    fit_cells,
    grade,
    region_mask,
)
from optimise import fit, oklab
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ART_BASE = 0x10000
FIRE_BASE = 0x20000
MUSIC_BASE = 0x820000
FRAME_BYTES = 512
GLASS = ((262, 24), (319, 10), (319, 108), (301, 109), (297, 121), (262, 118))
# Trace the bough envelopes in Candidate C. The filtered source selects
# the highlights within these outlines and supplies the shape of the bank.
PINES = (
    ((312, 35), (315, 47), (318, 50), (315, 50), (319, 55), (319, 102),
     (291, 108), (301, 97), (293, 100), (306, 85), (296, 89), (289, 88),
     (301, 74), (297, 75), (307, 62), (302, 63), (310, 52), (306, 52)),
    ((271, 73), (274, 82), (280, 87), (275, 86), (281, 92), (277, 91),
     (284, 99), (280, 98), (288, 107), (261, 111), (267, 103), (261, 105),
     (267, 96), (261, 99), (268, 89), (264, 91), (270, 82)),
)
Y, X = np.mgrid[:200, :160]


# Keep runs two scanlines high and stagger the pairs at a fixed screen phase.
ORDERED = BAYER[(Y // 2) % 4, X % 4]
TREE_LIGHTS = ((46, 10), (40, 33), (53, 38), (42, 43), (56, 49),
               (40, 54), (50, 58), (31, 59), (37, 67), (54, 73),
               (61, 70), (42, 80), (52, 81), (59, 92), (67, 88),
               (23, 95), (38, 95), (62, 103), (71, 106), (24, 106),
               (30, 111), (38, 114), (49, 112), (60, 118), (67, 119))
LIGHT_COLORS = (7, 7, 1, 7, 8, 7, 2, 7, 8, 7, 1, 7, 8,
                2, 7, 1, 7, 7, 8, 7, 2, 7, 8, 1, 7)
ASH_GREEN = (0, 9, 5, 13)
STONE = len(RAMPS)
WAX = STONE + 1
SCENE_RAMPS = ((0, 9, 8, 12, 15, 1), RAMPS[1], ASH_GREEN, RAMPS[WINDOW],
               RAMPS[HALO], (0, 9, 8, 10, 7, 1), (0, 11, 8, 12), (8, 15, 1))


def neighborhood(values, radius):
    padded_values = np.pad(values, ((radius, radius), (radius, radius))
                           + ((0, 0),) * (values.ndim - 2), mode="edge")
    height, width = values.shape[:2]
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            yield dy, dx, padded_values[radius+dy:radius+dy+height,
                                        radius+dx:radius+dx+width]


def bilateral(rgb, radius=5):
    """Smooth paint texture while keeping the mantel and silhouette edges."""
    rgb = rgb.astype(np.float32)
    total = np.zeros_like(rgb)
    scale = np.zeros(rgb.shape[:2], dtype=np.float32)
    for dy, dx, neighbor in neighborhood(rgb, radius):
        color = ((rgb - neighbor) ** 2).mean(axis=-1)
        weight = np.exp(-(dx*dx + dy*dy) / 20 - color / (2 * 16**2))
        total += neighbor * weight[..., None]
        scale += weight
    return total / scale[..., None]


def gradient_mask(target):
    low = target.copy()
    high = target.copy()
    for _, _, neighbor in neighborhood(target, 3):
        np.minimum(low, neighbor, out=low)
        np.maximum(high, neighbor, out=high)
    return (high - low >= .016) & (high - low <= .23)


def ramp_colors(ramp_ids, target, threshold):
    desired = np.empty_like(ramp_ids)
    for index, ramp in enumerate(SCENE_RAMPS):
        ramp = np.asarray(ramp)
        position = np.interp(target, PALETTE_LUMA[ramp], np.arange(len(ramp)))
        lower = np.floor(position).astype(int)
        chosen = lower + (position - lower > threshold)
        desired[ramp_ids == index] = ramp[chosen[ramp_ids == index]]
    return desired


def pixels(grid):
    return grid.reshape(25, 40, 8, 4).transpose(0, 2, 1, 3).reshape(200, 160)


def cleanup(palettes, slots):
    """Remove singleton colors where the surrounding color fits the cell."""
    local = palettes[(Y // 8) * 40 + X // 4]
    indices = np.take_along_axis(local, pixels(slots)[..., None], axis=-1)[..., 0]
    for _ in range(2):
        neighbors = [value for dy, dx, value in neighborhood(indices, 1)
                     if abs(dy) + abs(dx) == 1]
        votes = np.stack(neighbors)
        result = indices.copy()
        for color in neighbors:
            replace = ((votes != indices).all(axis=0) & ((votes == color).sum(axis=0) >= 3)
                       & (local == color[..., None]).any(axis=-1))
            result[replace] = color[replace]
        indices = result
    return cells((local == indices[..., None]).argmax(axis=-1).astype("u1"))


def cells(grid):
    return grid.reshape(25, 8, 40, 4).transpose(0, 2, 1, 3).reshape(1000, 8, 4)


def pack(slots):
    return (slots * np.array([64, 16, 4, 1])).sum(axis=-1).astype(np.uint8)


@dataclass
class Scene:
    painting: np.ndarray
    luma: np.ndarray
    threshold: np.ndarray
    palettes: np.ndarray
    slots: np.ndarray
    snow: np.ndarray
    weather: np.ndarray
    reference: np.ndarray
    weight: np.ndarray
    grain: np.ndarray
    needles: np.ndarray
    glass_cells: np.ndarray


def sample(path):
    with Image.open(path) as image:
        large = ImageOps.fit(image.convert("RGB"), (640, 400), Image.Resampling.LANCZOS)
    small = large.resize((320, 200), Image.Resampling.LANCZOS)
    glass = region_mask(GLASS)
    rgb = np.asarray(small).copy()
    # Median rejects the painted snow on the glass. Bilateral smoothing retains
    # the broad boughs, the snowbank, and the transition at the chair.
    filtered = np.asarray(small.filter(ImageFilter.MedianFilter(5)))
    rgb[glass] = filtered[glass]
    rgb = bilateral(rgb)
    original_rgb = rgb.copy()
    original_luma = display_luma(rgb)
    yy, xx = np.mgrid[:200, :320]
    for cx, cy in CANDLE_CENTERS["c"]:
        flame = ((xx - cx) / 5)**2 + ((yy - (cy - 4)) / 7)**2 < 1
        halo = np.exp(-.5 * (((xx - cx) / 9)**2 + ((yy - (cy - 3)) / 8)**2))
        rgb[flame] = (rgb[flame] * .12
                      + np.array((70, 35, 9)) * halo[flame, None] * .88)

    ramps, target = grade(Image.fromarray(rgb.astype("u1")), "c")
    pairs = target.reshape(200, 160, 2)
    ramps = np.take_along_axis(ramps.reshape(200, 160, 2),
                               pairs.argmax(axis=-1, keepdims=True), axis=-1)[..., 0]
    target = pairs.mean(axis=-1)
    source_luma = original_luma.reshape(200, 160, 2).mean(axis=-1)
    # Expose for the fire. Preserve the painted falloff around the hearth
    # and candles while compressing the remote wood and upholstered shadows.
    hearth = glow(160, 132, 55, 49)
    candlelight = sum(glow(cx, cy - 4, 12, 12) for cx, cy in CANDLE_CENTERS["c"])
    moonlight = glow(309, 89, 18, 47)
    chair_light = glow(36, 137, 24, 23) + glow(290, 140, 24, 23)
    exposure = np.clip(.88 + .12*hearth + .16*candlelight + .12*moonlight
                       + .13*chair_light, 0, 1.15)
    outside_fire = ~((X >= 49) & (X < 111) & (Y >= 77) & (Y < 140))
    target[outside_fire] *= exposure[outside_fire]
    target[outside_fire] *= np.clip(.86 + 1.4*source_luma[outside_fire], .86, 1)
    target[outside_fire] += (.035*candlelight + .026*hearth)[outside_fire]
    tree_bounds = region_mask(REGIONS["c"][0][1]).reshape(200, 160, 2).any(axis=-1)
    red, green, _ = rgb.reshape(200, 160, 2, 3).mean(axis=2).transpose(2, 0, 1)
    needles = tree_bounds & (green > .70 * red) & (green > 17)
    ramps[tree_bounds & ~needles & (ramps == TREE)] = WOOD
    target[tree_bounds & ~needles] = np.minimum(target[tree_bounds & ~needles],
                                                source_luma[tree_bounds & ~needles])
    ramps[needles] = TREE
    target[needles] = np.interp(green[needles], (17, 31, 49, 95), (.09, .25, .42, .57))
    stone_shape = ((X >= 36) & (X < 49)) | ((X >= 111) & (X < 123))
    stone = (stone_shape & (Y >= 75) & (Y < 140)) | (
        (X >= 36) & (X < 128) & (Y >= 140) & (Y < 160))
    inner_edge = glow(99, 114, 8, 21) + glow(221, 114, 8, 21) + glow(161, 141, 52, 5)
    ramps[stone] = np.where(inner_edge[stone] > .26, WOOD, STONE)
    target[stone] = source_luma[stone] * (.56 + .45 * inner_edge[stone])
    for cx, cy in CANDLE_CENTERS["c"]:
        halo_field = (abs(X * 2 + 1 - cx) < 20) & (Y < 55) & (Y > cy - 20)
        ramps[halo_field] = HALO
    # Quantise flat regions uniformly. Keep a single ordered phase for
    # continuous falloff and the animated patches that cross it.
    floor_light = glow(161, 174, 54, 21)
    lit_floor = (Y >= 160) & (floor_light > .30)
    ramps[lit_floor] = TIMBER
    target[lit_floor] = np.minimum(target[lit_floor], .405)
    in_gradient = gradient_mask(target) & (target > .042)
    # In the ceiling shadows, use a calmer duty cycle and keep the heaviest
    # falloff around the flames, candles and the window.
    ceiling_shadow = (Y < 55) * (1 - candlelight.clip(0, 1))
    room_threshold = np.minimum(ORDERED + .15*ceiling_shadow, .99)
    threshold = np.where(in_gradient, room_threshold, .5)
    desired = ramp_colors(ramps, target, threshold)

    wax = np.zeros_like(target, dtype=bool)
    for cx, cy in CANDLE_CENTERS["c"]:
        body = (abs(X * 2 + 1 - cx) <= 5) & (Y >= cy + 1) & (Y < 55)
        # Taper the top into a small bright rim and keep a warm shadow side.
        body &= (Y > cy + 1) | (abs(X * 2 + 1 - cx) < 4)
        cream = np.where(X * 2 + 1 < cx + 3, 15, 8)
        cream[(Y == cy + 1) & (abs(X * 2 + 1 - cx) < 4)] = 1
        desired[body] = cream[body]
        ramps[body] = WAX
        target[body] = .82
        wax |= body
    palettes, slots = fit_cells(ramps, target, desired, 4, 0, SCENE_RAMPS)
    slots = cleanup(palettes, slots)

    glass = glass.reshape(200, 160, 2).all(axis=-1)
    coverage = cells(glass).mean(axis=(1, 2))
    window_cells = coverage > 0
    full_glass = coverage >= .85
    sky_luma = source_luma
    # Grade the landscape with a smooth sky field and darker pine silhouettes.
    # Blue on pine boughs and light blue on the snow both come from the source.
    sky_floor = (.223 - .0015 * (X*2 - 265) + .00065 * np.maximum(Y - 54, 0)).clip(.176, .26)
    pine = np.logical_or.reduce([region_mask(outline) for outline in PINES])
    pine = pine.reshape(200, 160, 2).any(axis=-1)
    pine_boughs = pine & (sky_luma > sky_floor + .025)
    bank = (Y > 99) & (sky_luma > .305)
    sky_fade = np.clip((Y - 82 + 44*(sky_luma - sky_floor)) / 58, 0, .37)
    landscape = np.where(pine, 0, 1)
    landscape[(~pine & (sky_fade > ORDERED)) | pine_boughs | bank] = 2
    background_slots = slots[window_cells]
    background_colors = palettes[np.flatnonzero(window_cells)[:, None, None], background_slots]
    # Edge cells reserve one wall color and two landscape colors. Procedural
    # flakes only use the fully interior cells that have a dedicated snow slot.
    glass_rows = cells(glass)
    for cell in np.flatnonzero(window_cells & ~full_glass):
        local_glass = glass_rows[cell]
        local_slots = slots[cell]
        counts = np.bincount(palettes[cell, local_slots[~local_glass]], minlength=16)
        counts[0] = 0
        wall = counts.argmax() if counts.any() else 9
        palettes[cell] = (0, 6, 14, wall)
    palettes[full_glass] = (0, 6, 14, 15)
    bank_cells = full_glass & (cells(bank).mean(axis=(1, 2)) >= .66)
    palettes[bank_cells] = (0, 6, 15, 1)
    local_glass = glass_rows[window_cells]
    slots[window_cells] = np.where(local_glass, cells(landscape)[window_cells],
                                   np.where(background_colors == 0, 0, 3))
    snow = (glass & pixels(np.broadcast_to(full_glass[:, None, None], (1000, 8, 4))))[:128, 128:]
    # Drift only upper cells, leaving the snowbank and chair edge fixed.
    slots = cleanup(palettes, slots)
    upper_glass = full_glass & ((np.arange(1000) // 40) < 12)
    weather = upper_glass & (cells(landscape == 2).sum(axis=(1, 2)) > 3)
    reference, weight, grain = perceptual_target(
        rgb, original_rgb, target, needles, wax, stone, inner_edge, glass, pine, bank, sky_fade)
    return Scene(np.asarray(large), target, threshold, palettes, slots, snow, weather,
                 reference, weight, grain, needles, window_cells)


def perceptual_target(rgb, original, luma, needles, wax, stone, inner_edge, glass, pine, bank, sky_fade):
    """Continuous colour reference with the cycle 3 exposure and local accents."""
    def full(field):
        return np.repeat(field, 2, axis=1)

    y, x = np.mgrid[:200, :320]
    source_light = display_luma(rgb)
    light = full(luma) + .55 * (source_light - full(source_light.reshape(200, 160, 2).mean(axis=2)))
    light = light.clip(0, 1)
    chroma = (rgb - source_light[..., None]*255) * .75
    # Lower the toe of the exposure curve. Remote surfaces stay dark while
    # the fire and candle falloff retains its colour and range.
    toe = np.interp(light, (0, .045, .100, .19, .26, 1), (0, .002, .031, .18, .255, 1))
    graded = (toe[..., None]*255 + chroma * np.minimum(1, light/.20)[..., None])
    shade = full(stone)
    gray = (.42*toe + .48*light)[..., None]*255 + full(inner_edge)[..., None]*np.array((29, 14, 2))
    graded[shade] = gray[shade] + chroma[shade] * .28

    green = full(needles)
    branch = np.interp(original[..., 1], (17, 27, 42, 76), (.27, .62, .89, 1))
    graded[green] = branch[green, None] * np.array((69, 178, 53))
    for cx, cy in CANDLE_CENTERS["c"]:
        body = full(wax) & (abs(x - cx) < 8)
        light_side = np.clip(1 - abs(x - (cx - 1))/10 - .022*(y-cy), .35, 1)
        cream = np.array((183, 155, 79)) + light_side[..., None] * np.array((62, 85, 107))
        graded[body] = cream[body]

    # Keep the same pines, bank and blue dusk. Use a continuous sky gradient
    # as the reference for the retained animation-compatible window art.
    sky = np.array((44, 41, 177)) + full(sky_fade)[..., None]*np.array((65, 65, 62))
    sky[full(pine)] = sky[full(pine)] * .35 + original[full(pine)] * .55
    sky[full(bank)] = sky[full(bank)] * .33 + np.array((108, 114, 130))
    graded[full(glass)] = sky[full(glass)]
    weight = .42 + 1.05 * np.minimum(light/.25, 1)
    weight += full(2.8*needles + 2.2*wax + 1.5*glass)
    weight += full(1.40*glow(160, 113, 52, 29)
                   + .95*glow(37, 139, 22, 21) + .95*glow(289, 141, 22, 21)
                   + .7*sum(glow(cx, cy, 9, 11) for cx, cy in CANDLE_CENTERS["c"]))
    # Use less raw colour fidelity on lit gradients, where small mixtures
    # can improve the display fit. Prefer quiet blocks in deep shadows.
    grain = .24 * weight * np.interp(light, (0, .07, .16, .27, .65), (.57, .46, .29, .15, .11))
    grain[green] *= .63
    return oklab(graded.clip(0, 255)), weight.astype("f4"), grain.astype("f4")


def optimise_scene(scene):
    palettes, slots = scene.palettes, scene.slots
    _, _, fire = fire_field(scene.painting)
    fixed = np.zeros(1000, dtype=bool)
    fixed[fire // 8] = True
    required = np.zeros(1000, dtype=int)
    tree = cells(scene.needles).sum(axis=(1, 2)) >= 12
    required[tree & ~fixed] = 1 << 5
    for (x, y), color in zip(TREE_LIGHTS, LIGHT_COLORS):
        cell = y // 8 * 40 + x // 8
        required[cell] |= (1 << 5) | (1 << color)
    # Make the cycle 3 seed legal before comparing it with fitted palettes.
    missing = required & ~np.bitwise_or.reduce(1 << palettes.astype(int), axis=1)
    for cell in np.flatnonzero(missing):
        kept = [int(c) for c in palettes[cell, 1:] if required[cell] & (1 << int(c))]
        reserved = [c for c in range(1, 16) if missing[cell] & (1 << c)]
        free = [int(c) for c in palettes[cell, 1:] if c and c not in kept]
        palettes[cell, 1:] = (kept + reserved + free + [9, 11])[:3]
    # The window code writes specific slot numbers for snow and swaps the
    # upper screen nibbles for moonlight. Keep the glass art and slot order.
    chosen = np.flatnonzero(~scene.glass_cells)
    fit(scene.reference, scene.weight, scene.grain, palettes, slots, required,
        selected=chosen, fixed=fixed)


def padded(data, length):
    if len(data) > length:
        raise ValueError(f"{len(data)} bytes exceed section capacity {length}")
    return data.ljust(length, b"\0")


def package(source, original, output, snow_only, cycle=4):
    image = original.read_bytes()
    header = bytearray(image[:256])
    if len(header) != 256 or header[:9] != b"SIDNOEL1\x01":
        raise ValueError("expected a SIDNOEL1 v1 image")
    offset, length = (int.from_bytes(header[i:i + 3], "little") for i in (12, 15))
    stream = image[offset:offset + length]
    if offset < 256 or offset % 256 or len(stream) != length or not length:
        raise ValueError("score is truncated")
    music = 0x100000 if snow_only else MUSIC_BASE
    if length > 6 * 1024**2 or music + length > 16 * 1024**2:
        raise ValueError("score exceeds the animation package budget of 6 MiB")

    scene = sample(source)
    palettes, slots = scene.palettes, scene.slots
    if cycle == 4 and not snow_only:
        optimise_scene(scene)
    scatter = np.zeros(FRAME_BYTES, dtype="<u2") + 0xa7ff
    effects = b"\0"
    candles = b""
    fire = b""
    if not snow_only:
        scatter, effects, candles, fire = render(scene, cycle)
    bitmap = pack(slots).tobytes()
    screen = ((palettes[:, 1] << 4) | palettes[:, 2]).tobytes()
    color = palettes[:, 3].tobytes()
    tables = (bytes(scatter.astype("u1")) + bytes((scatter >> 8).astype("u1"))
              + scene.snow.astype("u1").tobytes() + effects)
    metadata = padded(bitmap, 0x2000) + padded(screen, 0x400) + padded(color, 0x400)
    metadata = padded(metadata + padded(tables, 0x3600), 0x6000)
    graphics = padded(metadata + padded(candles, 0x1400), 0x7800)
    if not snow_only:
        graphics += sprite_shapes()
    graphics = padded(graphics, FIRE_BASE - ART_BASE) + fire

    for start, value in ((12, music), (18, ART_BASE), (21, len(graphics))):
        header[start:start + 3] = value.to_bytes(3, "little")
    header[29:37] = (b"ANM1" if snow_only else f"ANM{cycle}".encode()) + crc32(graphics).to_bytes(4, "little")
    with output.open("wb") as release:
        release.write(padded(header, ART_BASE))
        release.write(padded(graphics, music - ART_BASE))
        release.write(stream)


def sprite_shapes():
    """Encode VIC-II sprite patterns at $5c00 in pointer order."""
    body = (
        "000100000000", "000100000000", "000210000000", "000210000000",
        "000220000000", "000220000000", "000220000000", "000220000000",
        "000200000000",
    )
    core = (
        "000000000000000000000000", "000000000000000000000000",
        "000000000000000000000000", "000000010000000000000000",
        "000000010000000000000000", "000000110000000000000000",
        "000000110000000000000000", "000000010000000000000000",
    )
    soft_snow = ("100000000000000000000000",)
    bright_snow = ("111000000000000000000000", "110000000000000000000000")
    spark = ("010000000000000000000000", "010000000000000000000000")
    patterns = ((core, 2), (body, 4), (soft_snow, 2), (bright_snow, 2), (spark, 2))
    return b"".join(padded(b"".join(int(row, base).to_bytes(3, "big") for row in rows), 64)
                    for rows, base in patterns)


def strongest(weights, count):
    return np.sort(np.argsort(cells(weights).max(axis=-1).ravel())[-count:])


def byte_coordinates(offsets):
    cell, row = np.divmod(offsets, 8)
    y = (cell // 40 * 8 + row)[:, None]
    x = (cell % 40 * 4)[:, None] + np.arange(4)
    return y, x


class Patch:
    """Fixed per-pixel thresholds in the palettes of a set of bitmap rows."""

    def __init__(self, offsets, target, threshold, palettes):
        self.y, self.x = byte_coordinates(offsets)
        self.base = target[self.y, self.x]
        luma = PALETTE_LUMA[palettes[offsets // 8]]
        self.order = luma.argsort(axis=-1)
        luma = np.take_along_axis(luma, self.order, axis=-1)
        threshold = threshold[self.y, self.x, None]
        self.boundaries = luma[:, None, :-1] + np.diff(luma)[:, None, :] * threshold

    def anchor(self, slots, light, margin):
        """Center dissolve thresholds on the fitted base while keeping their phase."""
        base = pixels(slots)[self.y, self.x]
        rank = (self.order[:, None] == base[..., None]).argmax(axis=-1)
        lower = np.arange(3) < rank[..., None]
        self.boundaries = np.where(lower, np.minimum(self.boundaries, light[..., None] - margin),
                                   np.maximum(self.boundaries, light[..., None] + margin))
        # Leave space between thresholds so fades can visit intermediate slots.
        for i in range(1, 3):
            self.boundaries[..., i] = np.where(
                lower[..., i], self.boundaries[..., i], np.maximum(
                    self.boundaries[..., i], self.boundaries[..., i-1] + .035))
        for i in (1, 0):
            self.boundaries[..., i] = np.where(
                lower[..., i], np.minimum(self.boundaries[..., i], self.boundaries[..., i+1] - .035),
                self.boundaries[..., i])

    def quantize(self, light, previous=None, deadband=0):
        boundaries = self.boundaries
        if previous is not None:
            boundaries = boundaries + np.where(
                np.arange(3) < previous[..., None], -deadband, deadband)
        rank = (light[..., None] > boundaries).sum(axis=-1)
        slots = np.take_along_axis(self.order, rank, axis=-1)
        return pack(slots), rank


def bilinear(image, y, x):
    y = y.clip(0, image.shape[0] - 1.01)
    x = x.clip(0, image.shape[1] - 1.01)
    iy, ix = y.astype(int), x.astype(int)
    fy, fx = y - iy, x - ix
    top = image[iy, ix] * (1 - fx) + image[iy, ix + 1] * fx
    bottom = image[iy + 1, ix] * (1 - fx) + image[iy + 1, ix + 1] * fx
    return top * (1 - fy) + bottom * fy


def glow(cx, cy, sx, sy):
    return np.exp(-.5 * (((X * 2 + 1 - cx) / sx)**2 + ((Y - cy) / sy)**2))


def fire_field(large):
    # The high-resolution layer is measured in the 640x400 source crop. The
    # heat/warmth mask excludes the dark logs, stones, walls and mantel.
    rgb = large[152:280, 192:448].astype(np.float32)
    light = display_luma(rgb).astype(np.float32)
    light = light ** 1.14 + .10 * light * (1 - light)
    warmth = (rgb[..., 0] - rgb[..., 2]).clip(0, 160) / 160
    flame = np.clip((light - .14) / .45, 0, 1) * (.55 + .45 * warmth)
    flame *= np.clip((rgb[..., 0] - 72) / 70, 0, 1)
    # Let flame movement reach a short distance into the unlit gaps.
    envelope = np.asarray(Image.fromarray((255 * flame).astype("u1")).filter(
        ImageFilter.GaussianBlur(5))) / 255
    mask = (flame * .47 + envelope * .53).reshape(64, 2, 64, 4).mean(axis=(1, 3))
    score = np.zeros_like(X, dtype=float)
    score[76:140, 48:112] = mask
    return light, mask, strongest(score, 344)


def source_fire(large, target, threshold, palettes, slots, cycle):
    light, mask, fire_offsets = fire_field(large)

    illumination = (
        .76 * glow(160, 169, 48, 11) + .54 * glow(160, 185, 58, 12)
        + .69 * glow(160, 72, 45, 5) + .47 * glow(160, 142, 48, 5)
        + .42 * glow(43, 145, 9, 19) + .45 * glow(281, 148, 10, 19)
        + .37 * glow(98, 113, 7, 21) + .34 * glow(222, 113, 7, 21)
    )
    illumination[76:140, 48:112] = 0
    illumination[:63] = 0
    # Dissolve at fixed thresholds distributed over independent surfaces.
    cell_index = (Y // 8) * 40 + X // 4
    local = np.sort(PALETTE_LUMA[palettes[cell_index]], axis=-1)
    thresholds = local[..., :-1] + np.diff(local) * threshold[..., None]
    closest = np.min(abs(thresholds - target[..., None]), axis=-1)
    room_weight = illumination * np.exp(-closest / .045)
    center = (X >= 30) & (X < 130)
    surfaces = (
        (center & (Y >= 63) & (Y < 76), 30),
        (center & (Y >= 140) & (Y < 160), 28),
        (center & (Y >= 160) & (Y < 176), 42),
        (center & (Y >= 176), 36),
        ((X < 30) & (Y >= 124) & (Y < 175), 16),
        ((X >= 130) & (Y >= 124) & (Y < 175), 16),
    )
    room_offsets = np.concatenate([strongest(room_weight * surface, count)
                                   for surface, count in surfaces])
    room = Patch(room_offsets, target, threshold, palettes)
    room_light = illumination[room.y, room.x]
    if cycle == 4:
        room.anchor(slots, room.base + .06 * room_light, .025)
    levels = np.array([room.quantize(room.base + level * room_light)[0]
                       for level in np.linspace(-.12, .24, 33)])
    scene = Patch(fire_offsets, target, threshold, palettes)
    offsets = np.r_[fire_offsets, room_offsets]
    bitmap = pack(slots).ravel()
    bitmap[room_offsets] = levels[16]
    slots[:] = ((bitmap.reshape(1000, 8, 1) >> np.array([6, 4, 2, 0])) & 3)
    return offsets, scene, light, mask, levels


def fire_texture(scene, light, mask, levels):
    # Eight seam states, one directed clip per pair. A smooth endpoint
    # envelope makes both sides of every allowed random join agree exactly.
    rng = np.random.default_rng(6510)
    y = (scene.y[..., None] - 76) * 2 + np.repeat(np.arange(2), 4)
    x = (scene.x[..., None] - 48) * 4 + np.tile(np.arange(4), 2)
    y = np.broadcast_to(y, x.shape)
    source_light = light[y, x]
    visible = mask[scene.y - 76, scene.x - 48]
    height = (128 - y).clip(0, 128)
    taper = np.clip((height - 20) / 24, 0, 1) * np.clip((125 - height) / 32, 0, 1)
    rise = np.clip((128 - y) / 88, .25, 1)
    nodes = rng.uniform(-1, 1, (8, 4))
    footage = np.empty((8, 8, 256, FRAME_BYTES), dtype="u1")
    for start in range(8):
        for end in range(8):
            phase = rng.uniform(0, 2*np.pi, 4)
            previous = None
            reflected = 16.
            for frame in range(256):
                t = frame / 255
                blend = t*t*(3 - 2*t)
                state = nodes[start] * (1 - blend) + nodes[end] * blend
                fade = min(1, frame / 18, (255 - frame) / 18)
                fade = fade*fade*(3 - 2*fade)
                # Two upward-travelling fields at different scales curl the
                # source plumes. The higher tips have more lateral sway.
                billow = np.sin(x*.041 + y*.072 + frame*.116 + phase[0])
                curl = np.sin(x*.092 - y*.110 - frame*.176 + phase[1])
                shear = np.sin(x*.055 + y*.034 + state[1]*2)
                dx = rise * (state[0]*7 + state[1]*5*shear + fade*(9*billow + 5*curl))
                dy = rise * (state[2]*9 + fade*(9*curl + 5*billow))
                moved = (bilinear(light, y + dy, x + dx) - source_light).mean(axis=-1)
                pulse = .36*np.sin(frame*.041 + phase[2]) + .14*np.sin(frame*.108 + phase[3])
                heat = (state[3]*.52 + fade*pulse)
                # Advect narrow hot tongues upwards. The side lobes move
                # apart as the plumes rise and cool into the dark gaps.
                tongues = np.maximum(0, np.cos(.137*x + .066*height
                                               + .094*frame + phase[2] + curl*.64))
                split = np.maximum(0, np.cos(.24*x - .097*height
                                             + .143*frame + phase[3]))
                rising = np.maximum(0, np.sin(height*.089 - frame*.19 + phase[0]))
                hot = (taper * rising * (tongues**5 + .42*split**5)).mean(axis=-1)
                brightness = scene.base + visible * (
                    1.87*moved + .175*heat + fade*(.26*hot - .045))
                deadband = .016 * min(1, frame / 12, (255 - frame) / 12)
                pixels, previous = scene.quantize(brightness, previous, deadband)
                reflected += .095 * (16 + 16*heat - reflected)
                level = round(fade * reflected + (1-fade)*(16 + 16*state[3]*.52))
                footage[start, end, frame] = np.r_[pixels, levels[level]]
    # The rendered bytes include both fire and room light. Check every
    # legal junction, including branches that reuse the same node.
    for seam in range(8):
        if not np.all(footage[:, seam, -1] == footage[seam, 0, 0]) or not np.all(
                footage[seam, :, 0] == footage[seam, 0, 0]):
            raise ValueError(f"visible byte change at fire branch {seam}")
    return footage.tobytes()


def bitmap_effect(offsets, target, threshold, palettes, transform, steps=32, slots=None):
    patch = Patch(offsets, target, threshold, palettes)
    if slots is not None:
        patch.anchor(slots, patch.base, .020)
    frames = []
    for frame in range(steps):
        frames.append(patch.quantize(transform(patch, frame, steps))[0])
    values = np.asarray(frames, dtype="u1").T
    live = np.ptp(values, axis=1) != 0
    return 0x6000 + offsets[live], values[live]


def periodic_noise(rng, knots, samples):
    values = rng.uniform(-1, 1, knots)
    positions = np.arange(samples) * knots / samples
    index = positions.astype(int)
    fade = .5 - .5*np.cos(np.pi * (positions - index))
    return values[index] * (1 - fade) + values[(index+1) % knots] * fade


def small_effects(target, threshold, palettes, slots, window, fire_addresses, cycle):
    channels = []
    rng = np.random.default_rng(803)
    for i, (cx, cy) in enumerate(CANDLE_CENTERS["c"]):
        halo = glow(cx, cy - 4, 9, 7)
        halo[(Y >= cy - 1) & (abs(X * 2 + 1 - cx) < 8)] = 0
        offsets = strongest(halo, 22)
        power = periodic_noise(rng, 11, 64)

        def candle(patch, frame, _steps, power=power, halo=halo):
            strength = power[frame] * .064
            return patch.base + strength * halo[patch.y, patch.x]

        addresses, frames = bitmap_effect(offsets, target, threshold, palettes, candle, 64,
                                         slots if cycle == 4 else None)
        channels.append((337 + i*73, addresses, frames))

    occupied = set()
    owned_cells = set()
    lamp_centers = {cy // 8 * 320 + cx // 8 * 8 + cy % 8 for cx, cy in TREE_LIGHTS}
    for i, ((cx, cy), color) in enumerate(zip(TREE_LIGHTS, LIGHT_COLORS)):
        # One warm palette slot per lamp cell; keep its darkest needles and
        # provide a warmer intermediate color for the immediate glow.
        x = cx // 2
        cell = cy // 8 * 40 + x // 4
        if cycle == 3 and cell not in owned_cells:
            old = palettes[cell, slots[cell]]
            palette = np.array((0, 9, 5, color), dtype="u1")
            nearest = abs(PALETTE_LUMA[old, None] - PALETTE_LUMA[palette[:3]])
            slots[cell] = nearest.argmin(axis=-1)
            slots[cell][old == 5] = 2
            palettes[cell] = palette
            owned_cells.add(cell)

        light_slot = (palettes[cell] == color).argmax() if cycle == 4 else 3
        shadow_slot = (palettes[cell] == 9).argmax() if cycle == 4 else 1
        rows = [cy % 8]
        if i == 0:
            rows = [row for row in range(cy % 8 - 2, cy % 8 + 3) if 0 <= row < 8]
        if cycle == 4 and i != 0:
            adjacent = cy % 8 + (1 if cy % 8 < 7 else -1)
            if cell * 8 + adjacent not in lamp_centers:
                rows.append(adjacent)
        offsets = np.array([cell * 8 + row for row in rows
                            if cell * 8 + row not in occupied], dtype=int)
        occupied.update(offsets)
        phases = np.arange(32) * (2*np.pi / 32)
        frame_rows = []
        for offset in offsets:
            row = offset % 8
            base = slots[cell, row].copy()
            lamp = np.broadcast_to(base, (32, 4)).copy()
            pulse = np.sin(phases) + .30 * np.sin(phases*2 + i)
            center = x % 4
            lamp[:, center] = np.where(pulse > -.70, light_slot, shadow_slot)
            if row != cy % 8:
                lamp[:, center] = np.where(pulse > .25, light_slot if abs(row-cy%8) == 1 else shadow_slot,
                                                base[center])
            if row == cy % 8:
                for side in (center - 1, center + 1):
                    if 0 <= side < 4:
                        lamp[:, side] = np.where(pulse > (.18 if i == 0 else .53),
                                                       light_slot if i == 0 or cycle == 4 else shadow_slot, base[side])
            frame_rows.append(pack(lamp))
            slots[cell, row] = lamp[0]
        channels.append((167 + 2*i + 17*(i % 7), 0x6000 + offsets,
                         np.array(frame_rows, dtype="u1").reshape(-1, 32)))

    seen = set(fire_addresses)
    for _, addresses, _ in channels:
        if seen.intersection(addresses):
            raise ValueError("overlapping animation patches")
        seen.update(addresses)
    descriptors = bytearray()
    animation = bytearray()
    candles = bytearray()
    for i, (step, addresses, frames) in enumerate(channels):
        if frames.shape[1] == 64:
            start = 0x4800 + len(candles)
            destination = candles
            count = len(addresses) | 0x80
        else:
            start = 0x9400 + 1 + 7*len(channels) + len(animation)
            destination = animation
            count = len(addresses)
        descriptors += start.to_bytes(2, "little") + bytes((count,))
        descriptors += step.to_bytes(2, "little") + ((i*11719) & 65535).to_bytes(2, "little")
        for address, frame in zip(addresses, frames):
            destination += int(address).to_bytes(2, "little") + frame.tobytes()
    # Use a separate threshold table for the slow moonlight dissolve. The
    # thresholds stay at fixed coordinates while the colour varies over minutes.
    glass_cells = np.flatnonzero(window)
    threshold = np.random.default_rng(312).integers(4, 28, glass_cells.size)
    weather = bytearray((len(glass_cells),))
    weather += bytes(np.round(31 * (.5 - .5*np.cos(np.arange(32)*2*np.pi/32))).astype("u1"))
    for cell, level in zip(glass_cells, threshold):
        weather += int(0x4400 + cell).to_bytes(2, "little") + bytes((level,))
    return padded(bytes((len(channels),)) + descriptors + animation, 0x2000) + weather, candles


def render(scene, cycle):
    palettes, slots = scene.palettes, scene.slots
    offsets, fire, light, mask, levels = source_fire(
        scene.painting, scene.luma, scene.threshold, palettes, slots, cycle)
    effects, candles = small_effects(scene.luma, scene.threshold, palettes, slots, scene.weather,
                                     set(0x6000 + offsets), cycle)
    return (0x6000 + offsets).astype("<u2"), effects, candles, fire_texture(fire, light, mask, levels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="existing SIDNOEL1 music image")
    parser.add_argument("output", type=Path, help="new REU image with animation")
    parser.add_argument("--source", type=Path, default=ROOT / "art/source/candidate-c.png")
    parser.add_argument("--snow-only", action="store_true", help="package the raster/snow hardware probe")
    parser.add_argument("--cycle", type=int, choices=(3, 4), default=4)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("specify a different output path to preserve the input score")
    package(args.source, args.input, args.output, args.snow_only, args.cycle)


if __name__ == "__main__":
    main()
