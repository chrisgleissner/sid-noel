#!/usr/bin/env python3
"""Grade Candidate C and pack native animation assets around an existing score."""

import argparse
from pathlib import Path
from zlib import crc32

import numpy as np
from PIL import Image, ImageFilter, ImageOps

from convert import (CANDLE_CENTERS, PALETTE_LUMA, RAMPS, TREE, WINDOW,
                     display_luma, fit_cells, grade, region_mask)

ROOT = Path(__file__).resolve().parents[1]
ART_BASE = 0x10000
FIRE_BASE = 0x20000
MUSIC_BASE = 0x820000
FRAME_BYTES = 512
GLASS = ((262, 24), (319, 10), (319, 108), (301, 109), (297, 121), (262, 118))
Y, X = np.mgrid[:200, :160]


def screen_thresholds():
    # High-pass a seeded tile and rank it to keep a uniform threshold histogram.
    noise = np.random.default_rng(1964).normal(size=(64, 64))
    for axis in (0, 1):
        noise -= .23 * (np.roll(noise, 1, axis) + np.roll(noise, -1, axis))
    rank = noise.ravel().argsort().argsort().reshape(noise.shape)
    return (rank[Y % 64, X % 64] + .5) / rank.size


THRESHOLD = screen_thresholds()
TREE_LIGHTS = ((39, 33), (42, 42), (54, 39), (41, 54), (31, 59), (54, 73),
               (61, 70), (42, 80), (67, 88), (60, 92), (23, 95), (38, 95),
               (38, 114), (60, 118), (67, 119))
ASH_GREEN = (0, 9, 5, 13)
SCENE_RAMPS = (*RAMPS[:TREE], ASH_GREEN, *RAMPS[TREE + 1:])


def ramp_colors(ramp_ids, target):
    desired = np.empty_like(ramp_ids)
    for index, ramp in enumerate(SCENE_RAMPS):
        ramp = np.asarray(ramp)
        position = np.interp(target, PALETTE_LUMA[ramp], np.arange(len(ramp)))
        lower = np.floor(position).astype(int)
        chosen = lower + (position - lower > THRESHOLD)
        desired[ramp_ids == index] = ramp[chosen[ramp_ids == index]]
    return desired


def cells(pixels):
    return pixels.reshape(25, 8, 40, 4).transpose(0, 2, 1, 3).reshape(1000, 8, 4)


def pack(slots):
    return (slots * np.array([64, 16, 4, 1])).sum(axis=-1).astype(np.uint8)


def sample(path):
    with Image.open(path) as image:
        # Preserve detail for the fire simulation before VIC-II sampling.
        large = ImageOps.fit(image.convert("RGB"), (640, 400), Image.Resampling.LANCZOS)
    small = large.resize((320, 200), Image.Resampling.LANCZOS)
    glass = region_mask(GLASS)
    rgb = np.asarray(small).copy()
    filtered = np.asarray(small.filter(ImageFilter.MedianFilter(5)))
    # Remove painted falling streaks in the clear sky. Leave the boughs and snowbank.
    replace = glass & (np.arange(200)[:, None] < 91) & (
        rgb[..., 2].astype(int) > filtered[..., 2].astype(int) + 12)
    rgb[replace] = filtered[replace]

    ramps, target = grade(Image.fromarray(rgb), "c")
    pairs = target.reshape(200, 160, 2)
    ramps = np.take_along_axis(ramps.reshape(200, 160, 2),
                               pairs.argmax(axis=-1, keepdims=True), axis=-1)[..., 0]
    target = pairs.mean(axis=-1)
    # Compress only the lower end. Gradually introduce brown in shadow and
    # preserve the light falloff over the rug, hearth and timber.
    shadows = (ramps != TREE) & (ramps != WINDOW)
    target[shadows] = np.interp(target[shadows], (0, .044, .11, .21, .31, 1),
                               (0, .001, .031, .156, .31, 1))
    needles = ramps == TREE
    target[needles] = np.interp(target[needles], (0, .18, .44, .73, 1),
                                (0, .28, .52, .61, .86))
    desired = ramp_colors(ramps, target)
    palettes, slots = fit_cells(ramps, target, desired, 4, 0, SCENE_RAMPS)
    # Screen slots 01/10 paint the landscape. Reserve 11 for live snow.
    glass = glass.reshape(200, 160, 2).all(axis=-1)
    window_cells = cells(glass).mean(axis=(1, 2)) >= .85
    palettes[window_cells] = (0, 6, 14, 15)
    window_luma = PALETTE_LUMA[[0, 6, 14]]
    window_target = cells(target)[window_cells]
    position = np.interp(window_target, window_luma, [0, 1, 2])
    threshold = cells(THRESHOLD)[window_cells]
    slots[window_cells] = np.floor(position) + (position % 1 > threshold)
    snow = (glass & np.repeat(np.repeat(window_cells.reshape(25, 40), 8, axis=0),
                             4, axis=1))[:128, 128:]
    return np.asarray(large), target, palettes, slots, snow, window_cells


def padded(data, length):
    if len(data) > length:
        raise ValueError(f"{len(data)} bytes exceed section capacity {length}")
    return data.ljust(length, b"\0")


def package(source, original, output, snow_only):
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

    large, target, palettes, slots, snow, window = sample(source)
    scatter = np.zeros(FRAME_BYTES, dtype="<u2") + 0xa7ff
    effects = b"\0"
    candles = b""
    fire = b""
    if not snow_only:
        scatter, effects, candles, fire = render(large, target, palettes, slots, window)
    bitmap = pack(slots).tobytes()
    screen = ((palettes[:, 1] << 4) | palettes[:, 2]).tobytes()
    color = palettes[:, 3].tobytes()
    tables = (bytes(scatter.astype("u1")) + bytes((scatter >> 8).astype("u1"))
              + snow.astype("u1").tobytes() + effects)
    metadata = padded(bitmap, 0x2000) + padded(screen, 0x400) + padded(color, 0x400)
    metadata = padded(metadata + padded(tables, 0x3600), 0x6000)
    graphics = padded(metadata + padded(candles, 0x1800), FIRE_BASE - ART_BASE) + fire

    for start, value in ((12, music), (18, ART_BASE), (21, len(graphics))):
        header[start:start + 3] = value.to_bytes(3, "little")
    header[29:37] = b"ANM1" + crc32(graphics).to_bytes(4, "little")
    with output.open("wb") as release:
        release.write(padded(header, ART_BASE))
        release.write(padded(graphics, music - ART_BASE))
        release.write(stream)


def strongest(weights, count):
    return np.sort(np.argsort(cells(weights).max(axis=-1).ravel())[-count:])


def byte_coordinates(offsets):
    cell, row = np.divmod(offsets, 8)
    y = (cell // 40 * 8 + row)[:, None]
    x = (cell % 40 * 4)[:, None] + np.arange(4)
    return y, x


class Patch:
    """Fixed per-pixel thresholds in the palettes of a set of bitmap rows."""

    def __init__(self, offsets, target, palettes):
        self.y, self.x = byte_coordinates(offsets)
        self.base = target[self.y, self.x]
        luma = PALETTE_LUMA[palettes[offsets // 8]]
        self.order = luma.argsort(axis=-1)
        luma = np.take_along_axis(luma, self.order, axis=-1)
        threshold = THRESHOLD[self.y, self.x, None]
        self.boundaries = luma[:, None, :-1] + np.diff(luma)[:, None, :] * threshold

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


def source_fire(large, target, palettes, slots):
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
    score = np.zeros_like(target)
    score[76:140, 48:112] = mask
    fire_offsets = strongest(score, 416)

    illumination = (
        .69 * glow(160, 170, 40, 13) + .31 * glow(159, 188, 58, 11)
        + .40 * glow(160, 72, 41, 9) + .32 * glow(159, 146, 42, 8)
        + .29 * glow(91, 113, 7, 22) + .27 * glow(229, 113, 7, 20)
        + .18 * glow(57, 159, 8, 22) + .14 * glow(271, 158, 9, 20)
    )
    illumination[75:141, 48:112] = 0
    # Give fixed thresholds near the resting level the most dissolve coverage.
    cell_index = (Y // 8) * 40 + X // 4
    local = np.sort(PALETTE_LUMA[palettes[cell_index]], axis=-1)
    thresholds = local[..., :-1] + np.diff(local) * THRESHOLD[..., None]
    closest = np.min(abs(thresholds - target[..., None]), axis=-1)
    room_offsets = strongest(illumination * np.exp(-closest / .024), 96)
    room = Patch(room_offsets, target, palettes)
    levels = np.array([room.quantize(room.base + level * illumination[room.y, room.x])[0]
                       for level in np.linspace(-.052, .057, 33)])
    scene = Patch(fire_offsets, target, palettes)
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
                dx = rise * (state[0]*4.5 + state[1]*3*shear + fade*(4*billow + 2*curl))
                dy = rise * (state[2]*5 + fade*(3.3*curl + 2*billow))
                moved = (bilinear(light, y + dy, x + dx) - source_light).mean(axis=-1)
                pulse = .36*np.sin(frame*.041 + phase[2]) + .14*np.sin(frame*.108 + phase[3])
                heat = (state[3]*.52 + fade*pulse)
                brightness = scene.base + visible * (
                    1.35*moved + .122*heat + fade*.035*billow.mean(axis=-1))
                deadband = .016 * min(1, frame / 12, (255 - frame) / 12)
                pixels, previous = scene.quantize(brightness, previous, deadband)
                reflected += .12 * (16 + 14*heat - reflected)
                level = round(fade * reflected + (1-fade)*(16 + 14*state[3]*.52))
                footage[start, end, frame] = np.r_[pixels, levels[level]]
    # The rendered bytes include both fire and room light. Check every
    # legal junction, including branches that reuse the same node.
    for seam in range(8):
        if not np.all(footage[:, seam, -1] == footage[seam, 0, 0]) or not np.all(
                footage[seam, :, 0] == footage[seam, 0, 0]):
            raise ValueError(f"visible byte change at fire branch {seam}")
    return footage.tobytes()


def bitmap_effect(offsets, target, palettes, transform, steps=32):
    patch = Patch(offsets, target, palettes)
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


def small_effects(target, palettes, window, fire_addresses):
    channels = []
    rng = np.random.default_rng(803)
    for i, (cx, cy) in enumerate(CANDLE_CENTERS["c"]):
        cy -= 2
        core = glow(cx, cy, 2.5, 4.1)
        halo = glow(cx, cy, 9, 8)
        offsets = strongest(core + halo * .19, 30)
        sway = .83 * periodic_noise(rng, 11, 64)
        lift = 1.60 * periodic_noise(rng, 9, 64)
        flicker = .61 * periodic_noise(rng, 12, 64)

        def candle(patch, frame, _steps):
            local_core = core[patch.y, patch.x]
            # Move the hot tip independently of its anchor in the candle wick.
            offset = sway[frame] * np.clip((cy + 3 - patch.y) / 8, .05, 1)
            moved = bilinear(target, patch.y + lift[frame]*local_core, patch.x + offset)
            return (patch.base + local_core * (moved - patch.base) * 1.6
                    + flicker[frame] * (.18*local_core + .073*halo[patch.y, patch.x]))

        channels.append((337 + i*73, *bitmap_effect(offsets, target, palettes, candle, 64)))

    occupied = set()
    for i, (cx, cy) in enumerate(TREE_LIGHTS):
        light = glow(cx, cy, 2.2, 2.25)
        offsets = np.array([o for o in strongest(light, 10) if o not in occupied], dtype=int)
        occupied.update(offsets)

        def glint(patch, frame, steps):
            phase = frame * (2*np.pi/steps)
            power = .085*np.sin(phase) + .032*np.sin(phase*3)
            power += .095 * max(0, np.sin(phase + .68))**12
            return patch.base + power*light[patch.y, patch.x]

        if offsets.size:
            rate = (197, 251, 307, 173, 227, 281, 191, 241, 293, 167, 211, 263, 181, 233, 277)[i]
            channels.append((rate, *bitmap_effect(offsets, target, palettes, glint)))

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


def render(large, target, palettes, slots, window):
    offsets, scene, light, mask, levels = source_fire(large, target, palettes, slots)
    effects, candles = small_effects(target, palettes, window, set(0x6000 + offsets))
    return (0x6000 + offsets).astype("<u2"), effects, candles, fire_texture(scene, light, mask, levels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="existing SIDNOEL1 music image")
    parser.add_argument("output", type=Path, help="new REU image with animation")
    parser.add_argument("--source", type=Path, default=ROOT / "art/source/candidate-c.png")
    parser.add_argument("--snow-only", action="store_true", help="package the raster/snow hardware probe")
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("specify a different output path to preserve the input score")
    package(args.source, args.input, args.output, args.snow_only)


if __name__ == "__main__":
    main()
