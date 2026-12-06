#!/usr/bin/env python3
"""Build the uPic fireplace scene: still, fire video texture, candles, tree lamps,
palette tables, the UPC1 REU image and the engine's generated tables.

  .venv/bin/python art/upic_build.py build/ref4.reu build/upic/scene.reu

REU layout (UPC1, see art/upic.py):
  $010000  picture (49152)            $01C000  low block -> $0C00 (base palette, 1 KiB)
  $01D000  fire palette table: 64 levels x 16 bytes (entries 7-11, 15 bytes)
  $01D400  LED palette table: 512 phases x 8 bytes (entries 12-13)
  $01E400  outdoor palette table: 256 steps x 8 bytes (entries 14-15)
  $01EC00  song skip: one 256-byte seek record per region (tools/seek_table.py), up to $01F5FF
  $01F800  song skip: the loader stores the skip code here, two pages (native/upic/skip.s)
  $01FA00  LED column/colour bytes, copied to $0900 at start (effects.s)
  $020000  fire frames, $2000 bytes each: level, jump lo, jump hi, 0, column data
  CANDLE   candle frames, 128 bytes each, candle c frame j at CANDLE + (c*32+j)*128
  music    after the graphics, 64 KiB aligned
"""

import argparse
import json
import sys
from pathlib import Path
from zlib import crc32

import numpy as np
from scipy import ndimage

import upic as pk
import upic_fire as uf
import upic_scene as sc
import snow_model

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import seek_table  # noqa: E402

FIRE_BASE = 0x020000
SEEK_BASE = 0x01EC00                # song skip records (tools/seek_table.py), after the palette tables
SKIP_STASH = 0x01F800               # two pages: the skip code, stored there by the loader (native/upic/upic.s)
REU_SIZE = 16 * 1024 ** 2


def fire_frame_bound():
    """Upper bound of one packed fire frame (6-byte header + the whole firebox), in pages."""
    fx0, fy0, fx1, fy1 = sc.FIREBOX
    cols = (((fx1 + 1) & ~1) - (fx0 & ~1)) // 2
    return (6 + cols * (fy1 - fy0) + 255) // 256


def align64k(x):
    return (x + 0xFFFF) // 0x10000 * 0x10000


def candle_bytes():
    return len(CANDLE_CENTRES) * 32 * CANDLE_STRIDE


DMA_BLOCK_PAGES = 0x80000 // 256       # the C64U REU DMA does not carry across 512 KiB


def fire_pages(n_frames, stride_pages):
    """REU page of each fire frame: packed at stride_pages, but never across a 512 KiB
    boundary (a frame that would straddle one starts at the boundary instead)."""
    pages, p = [], FIRE_BASE // 256
    for _ in range(n_frames):
        if p // DMA_BLOCK_PAGES != (p + stride_pages - 1) // DMA_BLOCK_PAGES:
            p = (p // DMA_BLOCK_PAGES + 1) * DMA_BLOCK_PAGES
        pages.append(p)
        p += stride_pages
    return pages, p


def music_capacity(n_frames, stride_pages):
    """Largest music stream that fits after n_frames fire frames of the given stride."""
    end = fire_pages(n_frames, stride_pages)[1] * 256 + candle_bytes()
    return REU_SIZE - max(0x100000, align64k(end))


def choose_frames(music_len, requested):
    """Most fire frames (a multiple of 2 segments, so the segment graph stays valid)
    that fit beside the music, using the worst-case frame size."""
    step = 2 * uf.SEGMENT
    if requested % step:
        raise SystemExit(f"--frames must be a multiple of {step}")
    bound = fire_frame_bound()
    for n in range(requested, 0, -step):
        if music_capacity(n, bound) >= music_len:
            return n
    raise SystemExit(f"music stream of {music_len} bytes does not fit in the 16 MB REU even with "
                     f"{step} fire frames (capacity {music_capacity(step, bound)} bytes)")
CANDLE_FRAMES = 32
CANDLE_STRIDE = 128
LEVELS = 64
JUMP_MASK = 1                       # at a segment end, bit 0 of the PRNG picks the successor
CANDLE_CENTRES = [(133, 45), (194, 44), (255, 47)]   # flame core x, y
CANDLE_RECT = (-4, -13, 4, 6)       # around the centre: x0, y0, x1, y1 (x even-aligned)


def lfsr32_step(state):
    """One output byte: eight Galois steps, taps $A3000000 (matches native/upic/effects.s)."""
    out = 0
    for _ in range(8):
        lsb = state & 1
        state >>= 1
        if lsb:
            state ^= 0xA3000000
        out = (out << 1 | lsb) & 0xFF
    return state, out


def fire_sequence(jumps, n_frames, count, seed=0x2F6E2B1A, start=0):
    """Replay the engine's fire frame choice for work frames 0..count-1.
    jumps[t] = (a, b) at the last frame of a segment, else None."""
    state, cur, seq = seed, start, []
    for _ in range(count):
        seq.append(cur)
        state, r = lfsr32_step(state)
        j = jumps[cur]
        if j is not None and j[0] >= 0:
            cur = j[r & 1]
        else:
            cur = (cur + 1) % n_frames
    return seq


def segment_jumps(n_frames):
    jumps = [None] * n_frames
    for seg in range(n_frames // uf.SEGMENT):
        a, b = uf.successors(seg)
        jumps[seg * uf.SEGMENT + uf.SEGMENT - 1] = (a * uf.SEGMENT, b * uf.SEGMENT)
    return jumps


def remove_painted_snow(lin, glass):
    """The painting has static snow streaks in the sky; the engine draws moving snow.
    Only small isolated bright specks on dark sky are replaced; the snowy pines stay."""
    lab = sc.oklab(lin)
    L = lab[..., 0]
    opened = ndimage.grey_opening(L, size=(3, 3))
    cand = glass & (L - opened > 0.05)
    lbl, n = ndimage.label(cand)
    sizes = ndimage.sum(cand, lbl, range(1, n + 1))
    surround = ndimage.median_filter(L, size=9)
    speck = np.zeros_like(cand)
    for k in range(n):
        if sizes[k] <= 6:
            m = lbl == k + 1
            if surround[m].mean() < 0.40:
                speck |= m
    speck = ndimage.binary_dilation(speck) & glass
    out = lin.copy()
    for c in range(3):
        ch = lin[..., c]
        fill = ndimage.median_filter(np.where(speck, 0, ch), size=7)
        out[..., c] = np.where(speck, fill, ch)
    return out


def pick_lamps(lin, masks, min_peak=0.40, min_level=0.78, bauble_clear=7.0, star_clear=8.0):
    """The fairy lights of the source picture: bright warm blobs on the tree, not the highlights of the
    round baubles or the points of the straw stars. Returns sorted [(y, x, size)], size 0-2 from the
    area of the light's glow in the source (small, medium, large)."""
    lab = sc.oklab(lin)
    L = lab[..., 0]
    bg = ndimage.uniform_filter(L, 9)
    yy, xx = np.mgrid[0:L.shape[0], 0:L.shape[1]]
    chair = (xx < LEFT_CHAIR[2]) & (yy >= LEFT_CHAIR[1])
    glow = masks["tree"] & ~chair & (L - bg > 0.08) & (lab[..., 2] > 0.03)
    labels, n = ndimage.label(glow)
    lamps = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(labels == i)
        k = int(np.argmax(L[ys, xs]))
        y, x = int(ys[k]), int(xs[k])
        if L[y, x] - bg[y, x] < min_peak or L[y, x] < min_level:
            continue
        if any(np.hypot(x - bx, y - by) < bauble_clear for bx, by in BAUBLES):
            continue
        if any(np.hypot(x - sx, y - sy) < star_clear for sx, sy in STARS):
            continue
        size = 0 if len(ys) <= 5 else (1 if len(ys) <= 8 else 2)
        lamps.append((y, x, size))
    return sorted(lamps)


LED_SPACING = 5.0          # least distance between two LEDs (pixels)
LED_COUNT = 56             # LEDs on the tree, the source's own lights included


# The LED string: two channels (palette entries 12 and 13) fade in and out in antiphase, the slowest
# "slo-glo" pattern of a two-channel controller, and each channel carries LEDs of two colours. While a
# channel is fully dark the engine switches it to its other colour (native/upic/effects.s led_switch), so
# the four colours glow in turn, two at a time: red, yellow, white, orange. One step every second frame,
# 256 steps per glow (10.2 s), 512 steps for all four colours.
LED_SRGB = [[(232, 62, 30), (255, 236, 190)],     # channel A (entry 12): red, warm white
            [(255, 196, 64), (255, 140, 20)]]     # channel B (entry 13): yellow, orange
LED_PHASES = 512
LED_ROWS = 0x30            # offset in the low block ($0c00): $0c30-$0c67, between the base palette and sm_cmd
LED_BITS_DATA = 0x2A00     # offset in the data area ($01d000): $01fa00, after the seek records and skip stash
LED_BITS_RAM = 0x0900      # where the engine keeps them (free since the lamp state table went)


def led_channel(p, ch):
    """(level 0-1, colour 0/1) of channel ch at phase p. Channel B is dark at p = 0 and 256, channel A at
    128 and 384; a channel changes colour exactly there."""
    shift = 128 if ch == 0 else 0
    level = 0.5 - 0.5 * np.cos(2 * np.pi * ((p - shift) % 256) / 256)
    return level, ((p + 256 - shift) // 256) % 2 if ch == 0 else (p // 256) % 2


def led_string(lamps):
    """Order the LEDs along a wire that zig-zags down the tree in bands, and give each its channel and
    colour in the string's repeating order red, yellow, white, orange: [(y, x, channel, colour)]."""
    band = 10
    rows = sorted(lamps, key=lambda p: (p[0] // band, p[1] if (p[0] // band) % 2 == 0 else -p[1]))
    return [(y, x, k & 1, (k >> 1) & 1) for k, (y, x) in enumerate(rows)]


def foliage_mask(lin):
    """Lit needles of the tree: in this warm picture the foliage is the part with little blue against its red
    and a fair share of green; the wall behind it has more blue. Opened once to drop single pixels."""
    rgb = sc.to_rgb8(lin).astype(float)
    r, g, b = (ndimage.uniform_filter(rgb[..., c], 3) for c in range(3))
    mask = (b < 0.27 * r) & (g > 0.6 * r) & (r > 12)
    x0, y0, x1, y1 = sc.TREE
    box = np.zeros_like(mask)
    box[y0:y1, x0:x1] = True
    return ndimage.binary_opening(mask & box)


def paint_out_lights(lin, masks, lights):
    """Remove the source's own glowing lights (core and glow) so that only the LEDs light the tree:
    each glow pixel takes the colour of the nearest pixel outside the glows."""
    lab = sc.oklab(lin)
    L = lab[..., 0]
    glow = masks["tree"] & (L - ndimage.uniform_filter(L, 9) > 0.04)
    labels, _ = ndimage.label(glow)
    remove = np.zeros_like(glow)
    for y, x, _ in lights:
        if labels[y, x]:
            remove |= labels == labels[y, x]
        remove[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = True
    remove = ndimage.binary_dilation(remove)
    _, (iy, ix) = ndimage.distance_transform_edt(remove, return_indices=True)
    return lin[iy, ix]


def place_leds(lin, masks, lights, rng):
    """Single-pixel LEDs: the source's lights, then more on the foliage, spread by dart throwing with
    LED_SPACING, clear of the baubles, the stars and the chair. Sorted [(y, x)]."""
    lab = sc.oklab(lin)
    L = lab[..., 0]
    yy, xx = np.mgrid[0:L.shape[0], 0:L.shape[1]]
    chair = (xx < LEFT_CHAIR[2]) & (yy >= LEFT_CHAIR[1])
    tree = ndimage.binary_erosion(masks["tree"], iterations=2) & ~chair
    clear = np.ones_like(tree)
    for bx, by in BAUBLES:
        clear &= np.hypot(xx - bx, yy - by) >= 7
    for sx, sy in STARS:
        clear &= np.hypot(xx - sx, yy - sy) >= 9
    foliage = tree & clear & foliage_mask(lin)
    chosen = [(y, x) for y, x, _ in lights]
    ys, xs = np.nonzero(foliage)
    for k in rng.permutation(len(ys)):
        if len(chosen) >= LED_COUNT:
            break
        y, x = int(ys[k]), int(xs[k])
        if all(np.hypot(y - cy, x - cx) >= LED_SPACING for cy, cx in chosen):
            chosen.append((y, x))
    return sorted(chosen)


LEFT_CHAIR = (0, 160, 60, 256)       # x0, y0, x1, y1: no tree lamps on the chair
CORE_SRGB = (255, 236, 178)
BAUBLES = [(57, 65), (52, 109), (49, 143)]      # round tree ornaments (centre x, y)
STARS = [(34, 85), (69, 133)]
# fire reflection on a bauble (dx, dy, palette entry), on the side facing the fire: a hot point, a yellow
# neighbour, an orange rim
BAUBLE_GLINT = [(2, -2, sc.FIRE[3]), (3, -1, sc.FIRE[2]), (1, -2, sc.FIRE[1]), (3, 0, sc.FIRE[1]), (2, -1, sc.FIRE[0])]                    # straw stars (centre x, y)
SNOW_MOOD = Path(__file__).resolve().parent / "out/upic/snow-mood.bin"   # art/snow_weather.py
OUTDOOR_SRGB = [(14, 22, 52), (78, 92, 128)]   # blue-hour sky / moonlit silver


def no_black_off_glass(idx, glass):
    """Inside the window's snow area, black must mean the firs on the glass: the engine draws mid and
    near flakes over black there so they fall in front of the firs (native/upic/effects.s plot_snow).
    Black elsewhere in that area (the frame and the sill) takes the most common other colour of its
    3x3 neighbourhood."""
    x0, y0, x1, y1 = sc.WINDOW
    idx = idx.copy()
    for y, x in zip(*np.nonzero((idx[y0:y1, x0:x1] == sc.BLACK) & ~glass[y0:y1, x0:x1])):
        y, x = y + y0, x + x0
        near = idx[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel()
        near = near[near != sc.BLACK]
        idx[y, x] = np.bincount(near).argmax()
    return idx


def warm_window_frame(lin, glass):
    """The frame is solid wood: give its cool-lit bevel (bluish pixels outside the glass)
    a warm wood tone of similar brightness, lit by the fire."""
    out = lin.copy()
    x0, y0, x1, y1 = sc.WINDOW
    ya, xa = max(0, y0 - 12), x0 - 14              # include the inner jamb and the top rail
    box = out[ya:y1 + 2, xa:x1]
    lab = sc.oklab(box)
    cool = (lab[..., 2] < -0.005) & ~glass[ya:y1 + 2, xa:x1]
    lum = box @ np.array([0.2126, 0.7152, 0.0722])
    wood = np.array([1.0, 0.55, 0.30]) / (np.array([1.0, 0.55, 0.30]) @ np.array([0.2126, 0.7152, 0.0722]))
    box[cool] = (lum[cool, None] * 0.8) * wood
    return out


def blue_hour_window(lin, glass):
    """Replace the window view with a late blue-hour scene: indigo sky with a faint band
    on the horizon, a low veiled moon with a soft halo behind fir silhouettes, silver rim
    light on the firs and their snow ledges, dim snow with long shadows towards the viewer.
    Rendered at 3x and area-averaged; returns linear RGB for the glass bounding box."""
    ys, xs = np.nonzero(glass)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    S = 3
    h, w = (y1 - y0) * S, (x1 - x0) * S
    Y, X = (np.mgrid[0:h, 0:w] + 0.5) / S
    horizon = 0.80 * (y1 - y0)
    mx, my, mr = 0.36 * (x1 - x0), horizon - 30, 4.2
    sky_top = sc.srgb_to_linear(np.array(OUTDOOR_SRGB[0]) / 255.0)
    sky_band = sky_top * 1.9
    u = np.clip(Y / horizon, 0, 1) ** 2.2
    img = sky_top * (1 - u)[..., None] + sky_band * u[..., None]
    d = np.hypot(X - mx, Y - my)
    halo = np.exp(-(d / 13.0) ** 1.3) * 0.10 + np.exp(-(d / 5.5) ** 2) * 0.12
    rng = np.random.default_rng(31)
    veil = ndimage.gaussian_filter(rng.standard_normal((h, w)), (4 * S, 12 * S))
    veil = 0.75 + 0.25 * veil / (np.abs(veil).max() + 1e-9)          # thin cloud across the moon
    img = img + (halo * veil)[..., None] * np.array([0.75, 0.85, 1.0])
    moon = np.clip((mr - d) * S * 0.5 + 0.5, 0, 1) * (0.55 + 0.45 * veil)
    img = img * (1 - moon[..., None]) + moon[..., None] * np.array([0.60, 0.65, 0.75])
    # ground: dim sky-lit snow, slightly brighter towards the moon, with long shadows
    g = Y > horizon
    ground = sky_top * 1.6 * (1 + 0.7 * np.exp(-((X - mx) / 20) ** 2))[..., None]
    img = np.where(g[..., None], ground, img)
    # firs: (x, base, height, half width)
    firs = [(4, horizon + 3, 52, 9), (19, horizon + 1, 34, 6), (31, horizon + 2, 58, 9),
            (47, horizon + 4, 74, 11), (60, horizon + 2, 46, 8)]
    tree = np.zeros((h, w), bool)
    ledge = np.zeros((h, w), float)
    for fx, fb, fh, fw in firs:
        t = (fb - Y) / fh                                            # 0 at the base, 1 at the tip
        tiers = 5
        tier = np.clip(t, 0, 0.999) * tiers
        frac = tier - np.floor(tier)
        jag = ndimage.gaussian_filter1d(rng.standard_normal(h), 1.5 * S)[:, None] * 2.2
        half = fw * (1 - t) * (0.55 + 0.45 * (1 - frac)) * (1 + 0.35 * jag)   # ragged branch tiers
        inside = (t >= -0.03) & (t <= 1) & (np.abs(X - fx) < np.maximum(half, 0.6))
        trunk = (t < 0.06) & (t > -0.05) & (np.abs(X - fx) < 0.8)
        tree |= inside | trunk
        patch = ndimage.gaussian_filter(rng.standard_normal((h, w)), S) > 0.15   # snow on some branches
        ledge = np.maximum(ledge, (inside & (frac > 0.82) & patch).astype(float))
        # long shadow towards the viewer (down the picture, away from the moon)
        sx = fx + (fx - mx) * 0.35 * (Y - fb) / 20
        shadow = (Y > fb) & (np.abs(X - sx) < fw * 0.35 * np.exp(-(Y - fb) / 18)) & g
        img = np.where(shadow[..., None], img * 0.55, img)
    # silver rim light where the tree edge faces the moon glow
    dist_out = ndimage.distance_transform_edt(tree) / S
    edge = np.clip(1 - dist_out / 0.9, 0, 1) * tree
    toward = np.clip(1 - d / 34, 0, 1) ** 1.5
    rim = edge * toward * 0.9 + ledge * tree * (0.08 + 0.35 * toward)
    silhouette = np.array([0.002, 0.003, 0.009])
    img = np.where(tree[..., None], silhouette + rim[..., None] * np.array([0.30, 0.34, 0.42]), img)
    out = img.reshape(y1 - y0, S, x1 - x0, S, 3).mean((1, 3))
    res = lin.copy()
    box = res[y0:y1, x0:x1]
    m = glass[y0:y1, x0:x1]
    box[m] = out[m]
    return res


BURN_STEPS = 128                    # fire vigour: one value per 512 engine frames (10.2 s), period 43.6 min
BURN_SPAN = 12                      # the fire level moves up to 12 of 64 steps either way


def burn_table(seed=20261204):
    """How strongly the fire burns, over minutes: it settles and revives as the logs burn, independent of the
    flame clips. A few slow cosines with random phases (periods of 7 to 22 minutes), periodic over the table,
    scaled to 0..2 BURN_SPAN; the engine adds value - BURN_SPAN to each frame's fire level."""
    rng = np.random.default_rng(seed)
    t = np.arange(BURN_STEPS) / BURN_STEPS
    v = sum(rng.uniform(0.5, 1.0) / k * np.cos(2 * np.pi * (k * t + rng.uniform())) for k in range(2, 7))
    v = (v - v.min()) / (v.max() - v.min())
    return [int(round(x * 2 * BURN_SPAN)) for x in v]


def palette_tables(base_lin):
    """Linear-light palettes: fire levels, lamp phases, outdoor drift."""
    fire = np.zeros((LEVELS, 5, 3))
    for lv in range(LEVELS):
        u = lv / (LEVELS - 1)
        g = 0.78 + 0.44 * u
        f = 0.92 + 0.12 * u
        fire[lv, 0] = np.clip(base_lin[sc.GLOW] * (0.90 + 0.10 * u), 0, 1)   # near-white core
        for k, e in enumerate(sc.FIRE):
            # entries 8-9 also light the hearth stone: they follow the fire level more strongly
            gain = 0.80 + 0.36 * u if k < 2 else (f if k < 3 else 0.97 + 0.03 * u)
            fire[lv, 1 + k] = np.clip(base_lin[e] * gain, 0, 1)
    dim = base_lin[sc.LAMP_OFF]                      # an unlit LED: the dark amber of the room
    lamps = np.zeros((LED_PHASES, 2, 3))
    for p in range(LED_PHASES):
        for ch in range(2):
            level, colour = led_channel(p, ch)
            lit = sc.srgb_to_linear(np.array(LED_SRGB[ch][colour]) / 255.0)
            lamps[p, ch] = dim + (lit - dim) * level
    # late blue hour outside: entry 14 = sky and shadowed snow, entry 15 = sky-lit snow and
    # flakes. One slow cosine over the 256 steps moves towards night and back (seamless).
    outdoor = np.zeros((256, 2, 3))
    for i in range(256):
        night = 0.5 - 0.5 * np.cos(2 * np.pi * i / 256)
        for k, srgb in enumerate(OUTDOOR_SRGB):
            c = sc.srgb_to_linear(np.array(srgb) / 255.0) * (1.0 - 0.30 * night)
            outdoor[i, k] = np.clip(c * np.array([1.0 - 0.12 * night, 1.0 - 0.05 * night, 1.0]), 0, 1)
    return fire, lamps, outdoor, dim


# Colour grade of every palette the engine sends (static, fire, LEDs, outdoor): more saturated colours and
# brighter mid-tones, with the night shadows and the bright fire colours unchanged (OKLab, gamut-mapped).
GRADE_CHROMA = 1.15        # chroma gain
GRADE_BLUE = 1.0           # extra chroma gain for blue hues (the window)
GRADE_LIFT = 0.06          # lightness lift, largest at L = 0.525, none below 0.30 or above 0.75
SPRUCE_GREEN = 2.2         # source grade: how far the lit needles move towards spruce green
DARK_NEUTRAL = 0.5         # source grade: how far the dark room's chroma moves towards neutral


def source_grade(lin):
    """Grade of the source picture before the palette is fitted, towards a natural firelit room: the
    source is lit orange throughout, so the needles of the tree move towards spruce green (more in their
    shadows) and the dark parts of the room lose half their orange cast. The fire, the candles and the
    lit wood keep their colour."""
    masks = sc.scene_masks(lin)
    lab = sc.oklab(lin)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    rgb = sc.to_rgb8(lin).astype(float)
    r, g, bl = (ndimage.uniform_filter(rgb[..., c], 3) for c in range(3))
    needles = ndimage.binary_opening((bl < 0.30 * r) & (g > 0.55 * r) & (r > 8) & masks["tree"])
    tree = ndimage.gaussian_filter(needles.astype(float), 0.8)
    a = a - SPRUCE_GREEN * tree * np.clip(0.5 - L, 0, 0.5) * 0.1
    b = b + SPRUCE_GREEN * tree * 0.004
    k = 1 - DARK_NEUTRAL * np.clip((0.45 - L) / 0.3, 0, 1) * (1 - tree)
    return np.clip(sc.oklab_to_linear(np.stack([L, a * k, b * k], -1)), 0, 1)


def grade(lin):
    """Graded linear-light colours, same shape as lin."""
    lin = np.asarray(lin, float)
    out = []
    for L, a, b in sc.oklab(lin.reshape(-1, 3)):
        if 0.30 < L < 0.75:
            L = L + GRADE_LIFT * np.sin(np.pi * (L - 0.30) / 0.45) ** 2
        k = GRADE_CHROMA * (GRADE_BLUE if b < -0.02 else 1.0)
        for _ in range(40):                          # reduce the chroma gain until the colour is in gamut
            c = sc.oklab_to_linear(np.array([L, a * k, b * k]))
            if (c >= -1e-4).all() and (c <= 1 + 1e-4).all():
                break
            k *= 0.97
        out.append(np.clip(c, 0, 1))
    return np.array(out).reshape(lin.shape)


def graded_rgb8(lin):
    return sc.to_rgb8(grade(lin))


def palette_bytes(lin):
    return graded_rgb8(np.asarray(lin)).reshape(-1).tobytes()


def candle_frames(lin, dith, region, thresh, centre, rng):
    cx, cy = centre
    x0 = (cx + CANDLE_RECT[0]) & ~1
    x1 = x0 + (CANDLE_RECT[2] - CANDLE_RECT[0])
    y0, y1 = cy + CANDLE_RECT[1], cy + CANDLE_RECT[3]
    patch = lin[y0:y1, x0:x1]
    h, w = patch.shape[:2]
    wick = cy + 5 - y0                               # flame base row inside the patch
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    frames = []
    params = []
    for j in range(CANDLE_FRAMES):
        sway = (j % 8 - 3.5) / 3.5 * 1.3            # -1.3 .. 1.3 px at the tip
        hs = 0.82 + 0.12 * (j // 8)                  # 0.82 .. 1.18
        u = np.clip((wick - yy) / 11.0, 0, 1.3)
        sx = xx - sway * u ** 2
        sy = wick - (wick - yy) / hs
        warped = np.stack([ndimage.map_coordinates(patch[..., c], [sy, sx], order=1, mode="nearest")
                           for c in range(3)], -1)
        core = np.clip((sc.oklab(patch)[..., 0] - 0.55) / 0.3, 0, 1)
        core_w = ndimage.map_coordinates(core, [sy, sx], order=1, mode="nearest")
        flame_zone = (yy <= wick + 1)[..., None]
        bright = 0.9 + 0.1 * hs
        out = np.where(flame_zone, warped * (1 + (bright - 1) * core_w[..., None]), patch)
        full = lin.copy()
        full[y0:y1, x0:x1] = np.clip(out, 0, 1)
        idx = dith.apply(full[y0:y1, x0:x1], region[y0:y1, x0:x1], dith_sets, thresh[y0:y1, x0:x1])
        frames.append(idx)
        params.append((sway, hs))
    return (x0, y0, x1, y1), frames


dith_sets = None


def pack_columns(idx):
    """(rows, cols even) indices -> column-major bytes, low nybble = even x."""
    pairs = idx[:, 0::2] | (idx[:, 1::2] << 4)
    return pairs.T.copy().tobytes()


def jump_links(feats, min_gap=120, quantile=0.15, cap=2.5):
    """Link frame i to j when frame j looks like the successor of i: the best candidate
    per frame, kept for the closest `quantile` of frames and under `cap` x the typical step."""
    n = len(feats)
    f = feats.reshape(n, -1)
    sq = (f * f).sum(1)
    d = np.sqrt(np.maximum(sq[:, None] + sq[None, :] - 2 * f @ f.T, 0))
    step = np.array([d[i, (i + 1) % n] for i in range(n)])
    typical = float(np.median(step))
    best_j = np.zeros(n, int)
    best_c = np.zeros(n)
    idx = np.arange(n)
    for i in range(n):
        nxt = d[(i + 1) % n].copy()
        gap = np.minimum(np.abs(idx - i), n - np.abs(idx - i))
        nxt[gap < min_gap] = np.inf
        best_j[i] = int(np.argmin(nxt))
        best_c[i] = nxt[best_j[i]]
    limit = min(np.quantile(best_c, quantile), cap * typical)
    jumps = np.where(best_c <= limit, best_j, -1)
    print(json.dumps(dict(typical_step=typical, best_ratio_quantiles=np.quantile(best_c / typical, [0, .1, .15, .5]).tolist(),
                          links=int((jumps >= 0).sum()))))
    return jumps, typical, d


def build(music, output, n_frames=uf.N_FRAMES, tables_path=None):
    global dith_sets
    music_len = len(pk.read_music(music)[1])
    requested = n_frames
    n_frames = choose_frames(music_len, requested)
    uf.KEYS = n_frames // (2 * uf.SEGMENT)              # keyframe states of the segment graph
    if n_frames != requested:
        print(json.dumps(dict(fire_frames_reduced=dict(requested=requested, used=n_frames, music=music_len))))
    out_dir = sc.OUT
    out_dir.mkdir(parents=True, exist_ok=True)
    s = sc.build_still(grade=source_grade)
    lin, masks, pal, region, sets, dith = (s[k] for k in ("lin", "masks", "palette", "region", "sets", "dither"))
    dith_sets = sets
    # entry 7 becomes the pale near-white flame core (it was a cream used by ~40 room pixels)
    pal = pal.copy()
    pal[sc.GLOW] = sc.srgb_to_linear(np.array(CORE_SRGB) / 255.0)
    dith.pal = np.asarray(pal, float)
    dith.lab = sc.oklab(dith.pal)
    dith.tables = {}
    pal[sc.OUTDOOR] = sc.srgb_to_linear(np.array(OUTDOOR_SRGB) / 255.0)
    dith.pal = np.asarray(pal, float)
    dith.lab = sc.oklab(dith.pal)
    dith.tables = {}
    lin = blue_hour_window(lin, masks["glass"])
    lin = warm_window_frame(lin, masks["glass"])
    # the source's lights become LEDs (below): paint their glows out of the picture first
    lights = pick_lamps(lin, masks)
    lin = paint_out_lights(lin, masks, lights)
    thresh = sc.threshold_map()
    idx = dith.apply(lin, region, sets, thresh)
    idx = no_black_off_glass(idx, masks["glass"])

    # fire
    fm = uf.HearthFire(lin, masks, n=n_frames)
    fx0, fy0, fx1, fy1 = sc.FIREBOX
    bx0 = fx0 & ~1
    bx1 = (fx1 + 1) & ~1
    fire_idx = np.zeros((n_frames, fy1 - fy0, bx1 - bx0), np.uint8)
    emission = np.zeros(n_frames)
    feats = np.zeros((n_frames, (fy1 - fy0) // 4, (bx1 - bx0) // 4))
    for t in range(n_frames):
        frame, e = fm.frame(t)
        full = lin[fy0:fy1, bx0:bx1].copy()
        full[:, fx0 - bx0:fx1 - bx0] = frame
        fire_idx[t] = dith.apply(full, region[fy0:fy1, bx0:bx1], sets, thresh[fy0:fy1, bx0:bx1])
        emission[t] = e
        lum = sc.oklab(frame)[..., 0]
        lum = np.pad(lum, ((0, 0), (fx0 - bx0, bx1 - fx1)), mode="edge")
        feats[t] = lum[: feats.shape[1] * 4, : feats.shape[2] * 4].reshape(feats.shape[1], 4, feats.shape[2], 4).mean((1, 3))
    fire_start = int(np.argmax(emission[:uf.SEGMENT - 1]))          # open on a full-flame frame
    idx[fy0:fy1, bx0:bx1] = fire_idx[fire_start]
    changed = (fire_idx != fire_idx[0]).any(0)                      # (rows, x)
    col_changed = changed[:, 0::2] | changed[:, 1::2]
    columns = []
    for k in range(col_changed.shape[1]):
        rows = np.nonzero(col_changed[:, k])[0]
        if len(rows):
            columns.append(((bx0 >> 1) + k, fy0 + int(rows[0]), int(rows[-1] - rows[0] + 1)))
    jumps = segment_jumps(n_frames)
    _, typical, dmat = jump_links(feats)
    junction_ratio = [float(dmat[t, j[k]] / typical) for t, j in enumerate(jumps) if j for k in (0, 1)]
    lo, hi = np.quantile(emission, [0.01, 0.99])
    levels = np.clip(np.round((emission - lo) / (hi - lo) * (LEVELS - 1)), 0, LEVELS - 1).astype(int)
    recs = []
    for t in range(n_frames):
        rec = bytearray(8)                  # header, completed below with REU pages
        rec[0] = levels[t]
        for col, y, n in columns:
            k = col - (bx0 >> 1)
            seg = fire_idx[t, y - fy0:y - fy0 + n, 2 * k:2 * k + 2]
            rec += bytes(seg[:, 0] | (seg[:, 1] << 4))
        recs.append(bytes(rec))
    stride_pages = (max(map(len, recs)) + 255) // 256
    assert stride_pages <= fire_frame_bound()
    pages, fire_end_page = fire_pages(n_frames, stride_pages)
    fire_blob = bytearray(fire_end_page * 256 - FIRE_BASE)
    for t, rec in enumerate(recs):
        rec = bytearray(rec)
        nxt = pages[(t + 1) % n_frames]
        rec[1:3] = nxt.to_bytes(2, "little")
        j = jumps[t]
        rec[3:7] = (pages[j[0]].to_bytes(2, "little") + pages[j[1]].to_bytes(2, "little")) if j else b"\xff" * 4
        o = pages[t] * 256 - FIRE_BASE
        assert (pages[t] * 256) // 0x80000 == (pages[t] * 256 + len(rec) - 1) // 0x80000
        fire_blob[o:o + len(rec)] = rec
    fire_bytes = sum(n for _, _, n in columns)

    # candles
    rng = np.random.default_rng(5)
    candle_rects, candle_blob, candle_all = [], bytearray(), []
    for c, centre in enumerate(CANDLE_CENTRES):
        rect, frames = candle_frames(lin, dith, region, thresh, centre, rng)
        candle_rects.append(rect)
        candle_all.append(np.stack(frames))
        x0, y0, x1, y1 = rect
        idx[y0:y1, x0:x1] = frames[12]               # neutral sway, middle height
        for fr in frames:
            data = pack_columns(fr)
            assert len(data) <= CANDLE_STRIDE
            candle_blob += pk.padded(data, CANDLE_STRIDE)

    # firelight glints on the three round baubles: a few pixels on the side facing the
    # fire, in palette entries 8-9, which follow the fire level like the hearth glow
    # each bauble mirrors the fire as a small bright point with a warm edge (entries 8-11 follow the fire)
    for bx, by in BAUBLES:
        for dx, dy, entry in BAUBLE_GLINT:
            idx[by + dy, bx + dx] = entry

    # entry 7 is the firelight on the room and follows the fire level; a stray pixel of it elsewhere
    # flickers on its own, so it takes the most common other colour of its 3x3 neighbourhood
    fx0, fy0, fx1, fy1 = sc.FIREBOX
    for y, x in zip(*np.nonzero(idx == sc.GLOW)):
        if not (fx0 <= x < fx1 and fy0 <= y < fy1):
            win = idx[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel()
            win = win[win != sc.GLOW]
            idx[y, x] = np.bincount(win).argmax()
    # the fire entries flicker with the flames: on the left chair a few of them read as flashing dots
    cx0, cy0, cx1, cy1 = LEFT_CHAIR
    for y, x in zip(*np.nonzero(np.isin(idx[cy0:cy1, cx0:cx1], sc.FIRE))):
        y, x = y + cy0, x + cx0
        win = idx[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel()
        win = win[~np.isin(win, sc.FIRE + [sc.GLOW])]
        idx[y, x] = np.bincount(win).argmax()

    # lamps
    # LEDs: single pixels on a two-channel string (led_string); at phase 0 channel A shows its first colour
    # and channel B is dark, so every LED of another colour starts in the off colour
    leds = led_string(place_leds(lin, masks, lights, np.random.default_rng(11)))
    assert len(leds) <= 56, "the LED tables hold 56 LEDs"
    for y, x, ch, colour in leds:
        idx[y, x] = sc.LAMPS[ch] if colour == led_channel(0, ch)[1] else sc.LAMP_OFF
    lamps = [(y, x) for y, x, _, _ in leds]
    lamp_pixels = list(lamps)

    # palettes
    fire_t, lamp_t, out_t, dim = palette_tables(pal)
    base = pal.copy()
    base[[sc.GLOW] + sc.FIRE] = fire_t[levels[fire_start]]
    base[sc.LAMPS] = lamp_t[0]
    base[sc.OUTDOOR] = out_t[0]
    base_rgb = palette_bytes(base)
    data = bytearray()
    for lv in range(LEVELS):
        data += pk.padded(palette_bytes(fire_t[lv]), 16)
    data = pk.padded(data, 0x400)
    for p in range(LED_PHASES):
        data += pk.padded(palette_bytes(lamp_t[p]), 8)
    for q in range(256):
        data += pk.padded(palette_bytes(out_t[q]), 8)
    candle_base = fire_end_page * 256
    graphics_tail = bytes(fire_blob) + bytes(candle_blob)
    # song skip: the music base write_image chooses, then one seek record per region behind the palettes
    music_base = max(0x100000, align64k(pk.ART_BASE + pk.FIRE_OFFSET + (len(graphics_tail) + 255) // 256 * 256))
    seek_offset = SEEK_BASE - pk.ART_BASE - pk.DATA_OFFSET
    seek_data, seek_left = seek_table.build(music, base=music_base)
    if len(data) > seek_offset or SEEK_BASE + len(seek_data) > SKIP_STASH:
        raise SystemExit(f"palette tables ({len(data)} bytes) or seek records ({len(seek_data)}) overflow")
    data = pk.padded(data, seek_offset) + seek_data
    # LED column/colour bytes behind the skip code's stash (two pages the loader fills at $01f800)
    assert pk.DATA_OFFSET + len(data) <= LED_BITS_DATA + pk.DATA_OFFSET and SKIP_STASH + 0x200 <= 0x01d000 + LED_BITS_DATA
    data = pk.padded(data, LED_BITS_DATA)
    data += bytes((x >> 1) | ((x & 1) << 6) | (colour << 7) for _, x, _, colour in leds)
    low = bytearray(pk.padded(base_rgb, 0x400))
    # the snow's tables: sine, music mood, flake ranks, draw modes (art/snow_model.py, art/snow_weather.py)
    for offset, table in snow_model.low_tables(SNOW_MOOD.read_bytes()).items():
        low[offset:offset + len(table)] = table
    burn = burn_table()
    low[0x380:0x380 + BURN_STEPS] = bytes(burn)
    # LED tables (native/upic/effects.s led_switch): the rows at $0c30 (low block); one byte per LED in the
    # data area (copied to led_bits at $0900 at start; $0cc0 is the blocking UCI command buffer): bits 0-5
    # byte column, bit 6 odd pixel (high nybble), bit 7 colour; the channel is the index parity
    for k, (y, x, ch, colour) in enumerate(leds):
        assert ch == k & 1 and x < 96
        low[LED_ROWS + k] = y
    low = bytes(low)
    info = pk.write_image(music, output, pk.pack_picture(idx), low, data=bytes(data), fire=graphics_tail,
                          music_base=music_base)

    # generated engine tables
    rows = []
    rows.append("; generated by art/upic_build.py - do not edit")
    rows.append(f"fire_frames = {n_frames}")
    rows.append(f"fire_start = {fire_start}")
    rows.append(f"fire_start_page = ${pages[fire_start]:04x}")
    rows.append(f"fire_stride_pages = {stride_pages}")
    rows.append(f"fire_columns = {len(columns)}")
    rows.append(f"candle_base_bank = ${candle_base >> 16:02x}")
    rows.append(f"candle_base_mid = ${(candle_base >> 8) & 0xFF:02x}")
    rows.append(f"glint_colour = {sc.FIRE[3]}")
    rows.append(f"jump_mask = {JUMP_MASK}")
    rows.append(f"seek_base_mid = ${(SEEK_BASE >> 8) & 0xFF:02x}")
    rows.append(f"seek_base_bank = ${SEEK_BASE >> 16:02x}")
    rows.append(f"skip_stash_mid = ${(SKIP_STASH >> 8) & 0xFF:02x}")
    rows.append(f"skip_stash_bank = ${SKIP_STASH >> 16:02x}")
    rows.append(f"seek_regions = {len(seek_left)}")
    rows.append("seek_frames_left = [" + ", ".join(str(v) for v in seek_left) + "]")
    rows.append("fire_col_page: .byte " + ",".join(f"${0x10 + c:02x}" for c, _, _ in columns))
    rows.append("fire_col_row:  .byte " + ",".join(str(y) for _, y, _ in columns))
    rows.append("fire_col_len:  .byte " + ",".join(str(n) for _, _, n in columns))
    rows.append("candle_page:   .byte " + ",".join(f"${0x10 + (r[0] >> 1):02x}" for r in candle_rects))
    rows.append("candle_row:    .byte " + ",".join(str(r[1]) for r in candle_rects))
    rows.append(f"candle_rows = {candle_rects[0][3] - candle_rects[0][1]}")
    rows.append(f"candle_cols = {(candle_rects[0][2] - candle_rects[0][0]) // 2}")
    rows.append(f"led_count = {len(leds)}")
    rows.append(f"led_off = {sc.LAMP_OFF}")
    rows.append(f"led_rows = ${0x0c00 + LED_ROWS:04x}")
    rows.append(f"led_bits = ${LED_BITS_RAM:04x}")
    rows.append(f"led_bits_reu = ${0x01d000 + LED_BITS_DATA:06x}")
    tables = "\n".join(rows) + "\n"
    if tables_path:
        Path(tables_path).write_text(tables)

    np.save(out_dir / "scene.indices.npy", idx)
    np.save(out_dir / "fire.indices.npy", fire_idx)
    np.save(out_dir / "candles.npy", np.stack(candle_all))
    meta = dict(info=info, fire_start=fire_start, fire_stride_pages=stride_pages,
                music_capacity=music_capacity(n_frames, stride_pages), fire_columns=columns, fire_bytes_per_frame=fire_bytes, levels=levels.tolist(),
                jumps=jumps, jump_links=sum(1 for j in jumps if j), typical_step=typical,
                junction_step_ratio=junction_ratio,
                candle_rects=candle_rects, lamps=lamp_pixels, lamp_bulbs=[list(p) for p in lamps], firebox=[bx0, fy0, bx1, fy1],
                base_palette=graded_rgb8(base).tolist(), palette=graded_rgb8(pal).tolist(),
                fire_palette=[graded_rgb8(fire_t[lv]).tolist() for lv in range(LEVELS)],
                lamp_palette=[graded_rgb8(lamp_t[p]).tolist() for p in range(LED_PHASES)],
                outdoor_palette=[graded_rgb8(out_t[q]).tolist() for q in range(256)],
                fire_burn=burn, fire_burn_span=BURN_SPAN,
                window=sc.WINDOW, dim=graded_rgb8(dim).tolist())
    (out_dir / "scene.json").write_text(json.dumps(meta) + "\n")
    sc.save_preview(idx, grade(base), out_dir / "scene-still-x4.png")
    metrics = sc.display_metrics(idx, base, lin)
    (out_dir / "scene-metrics.json").write_text(json.dumps(metrics, indent=1) + "\n")
    print(json.dumps(dict(info=info, columns=len(columns), fire_bytes=fire_bytes,
                          jump_links=meta["jump_links"], lamps=len(lamps), metrics=metrics)))
    return meta


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("music", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--frames", type=int, default=uf.N_FRAMES)
    parser.add_argument("--tables", type=Path, default=sc.ROOT / "build/upic/scene_tables.s")
    args = parser.parse_args()
    args.tables.parent.mkdir(parents=True, exist_ok=True)
    build(args.music, args.output, args.frames, args.tables)


if __name__ == "__main__":
    main()
