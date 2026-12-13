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
  CANDLE   candle frames, 128 bytes each, candle c image n (height * 16 + lean) at CANDLE + (c*128+n)*128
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
import candle_model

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
    return len(CANDLE_CENTRES) * CANDLE_FRAMES * CANDLE_STRIDE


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
CANDLE_FRAMES = candle_model.LEANS * candle_model.HEIGHTS   # fix C: 16 leans x 8 heights (32 images until 1.0.2)
CANDLE_STRIDE = 128
LEVELS = 64
JUMP_MASK = 1                       # at a segment end, bit 0 of the PRNG picks the successor
CANDLE_CENTRES = [(133, 45), (194, 44), (255, 47)]   # flame core x, y
CANDLE_RECT = (-5, -13, 7, 6)       # around the centre: x0, y0, x1, y1 (x even-aligned); 6 x 19 bytes a frame;
                                    # one column more on the window side, where the flames lean furthest
CANDLE_FLAME = (5.0, 9.0, 5.0)      # flame mask: half width, half height (px) and centre above the wick (rows)
CANDLE_FEATHER = 0.35               # width of the mask's soft edge (share of the radius)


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
    jumps[t] = (a, b) at the last frame of a segment, else None. A successor that was played two or three
    segments ago is replaced by the other one (1.0.2 round 2)."""
    state, cur, seq = seed, start, []
    hist = [None, None, None]                       # start frames: current segment, previous, the one before
    for _ in range(count):
        seq.append(cur)
        state, r = lfsr32_step(state)
        j = jumps[cur]
        if j is not None and j[0] >= 0:
            pick = j[r & 1]
            if pick in hist[1:]:                    # no 2- or 3-segment loops (native/upic/effects.s seg_avoid)
                pick = j[1 - (r & 1)]
            hist = [pick, hist[0], hist[1]]
            cur = pick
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
# the four colours glow in turn, two at a time: red, yellow, white, orange. One step every frame, 256 steps
# per glow (5.1 s; 10.2 s until 1.0.2, too slow and subtle for the user), 512 steps for all four colours.
# A dark LED is the darkest warm tone (LED_OFF, entry 1, until 1.0.2 the warm mid tone 4), so the fade has
# the contrast of the dark tree; the level rises as a raised cosine to the power LED_SHAPE, which keeps
# the LED lit for longer than the dark (still a smooth fade, no blinking).
LED_SRGB = [[(232, 62, 30), (255, 236, 190)],     # channel A (entry 12): red, warm white
            [(255, 196, 64), (255, 140, 20)]]     # channel B (entry 13): yellow, orange
LED_PHASES = 512
LED_OFF = 1                # palette entry of a dark LED (static darkest warm tone)
LED_SHAPE = 0.7
LED_ROWS = 0x30            # offset in the low block ($0c00): $0c30-$0c67, between the base palette and sm_cmd
LED_BITS_DATA = 0x2A00     # offset in the data area ($01d000): $01fa00, after the seek records and skip stash
LED_BITS_RAM = 0x0900      # where the engine keeps them (free since the lamp state table went)


def led_channel(p, ch):
    """(level 0-1, colour 0/1) of channel ch at phase p. Channel B is dark at p = 0 and 256, channel A at
    128 and 384; a channel changes colour exactly there."""
    shift = 128 if ch == 0 else 0
    level = (0.5 - 0.5 * np.cos(2 * np.pi * ((p - shift) % 256) / 256)) ** LED_SHAPE
    return level, ((p + 256 - shift) // 256) % 2 if ch == 0 else (p // 256) % 2


def led_string(lamps):
    """Order the LEDs along a wire that zig-zags down the tree in bands, and give each its channel and
    colour in the string's repeating order red, yellow, white, orange: [(y, x, channel, colour)]."""
    band = 10
    rows = sorted(lamps, key=lambda p: (p[0] // band, p[1] if (p[0] // band) % 2 == 0 else -p[1]))
    return [(y, x, k & 1, (k >> 1) & 1) for k, (y, x) in enumerate(rows)]


def foliage_mask(lin):
    """Lit needles of the tree, found in the ungraded source: in this warm picture the foliage is the part with little blue against its red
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
    # where the needles are does not depend on the grade; LEDs sit at least 2 px inside the needles (both
    # pixels of the LED's byte), so none hangs below the lowest boughs (realism review item 13)
    foliage = tree & clear & ndimage.binary_erosion(foliage_mask(sc.load_source()), iterations=2)
    foliage = np.repeat(foliage[:, 0::2] & foliage[:, 1::2], 2, axis=1)
    chosen = [(y, x) for y, x, _ in lights if foliage[y, x]]
    ys, xs = np.nonzero(foliage)
    for k in rng.permutation(len(ys)):
        if len(chosen) >= LED_COUNT:
            break
        y, x = int(ys[k]), int(xs[k])
        if all(np.hypot(y - cy, x - cx) >= LED_SPACING for cy, cx in chosen):
            chosen.append((y, x))
    return sorted(chosen)


LEFT_CHAIR = (0, 140, 60, 256)       # x0, y0, x1, y1: no tree lamps on the chair (its back starts at row 140)
BAUBLES = sc.BAUBLES
STARS = sc.STARS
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


SPECKLE_DL = 0.10           # OKLab lightness above every neighbour that makes a static room pixel a speckle


def despeckle(idx, pal_lin, where):
    """Single dither pixels much lighter than all eight neighbours read as bright dots on dark fabric and wood;
    within `where` each takes the most common colour of its neighbours."""
    L = sc.oklab(np.asarray(pal_lin))[:, 0][idx]
    ring = np.ones((3, 3), bool)
    ring[1, 1] = False
    brighter = (L - ndimage.maximum_filter(L, footprint=ring, mode="nearest") > SPECKLE_DL) & where
    out = idx.copy()
    for y, x in zip(*np.nonzero(brighter)):
        near = idx[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel()
        near = near[near != idx[y, x]]
        out[y, x] = np.bincount(near).argmax()
    return out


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


PIXEL_ASPECT = 1456 / 1536          # PAL pixel width / height on the display (capture/crt_render.py PIXEL_ASPECT)
MOON_PLAIN_TOP = False
MOON_SKY_AT = 0.09                  # moon height as a share of the sky, from the top (user's choice, option C)
MOON_SKY_TOP = 22                   # first glass-box row in which the glass spans the whole width
MOON_RADIUS = 4.2                   # display radius of the moon in rows; in columns it is MOON_RADIUS / PIXEL_ASPECT


def window_moon(glass, local=False):
    """Moon centre and radius of the window view: (x, y, r), in picture coordinates or, with local, in the
    coordinates of the glass bounding box (blue_hour_window)."""
    ys, xs = np.nonzero(glass)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    # after 1.0.2: the moon sits on the golden section of the view's width, 1/phi^2 of the glass width from the
    # left, and high in the sky: MOON_SKY_AT of the way from where the glass spans the whole width (MOON_SKY_TOP
    # rows below the box top) down to the horizon (0.80 of the box height). At the golden section of the sky
    # (0.382) it lined up with the top of the mantel; the user chose the highest of three heights. It was 30 rows
    # above the horizon (0.36 / 0.80 - 30).
    gs = 1 - 1 / ((1 + 5 ** 0.5) / 2)
    mx, my = gs * (x1 - x0), MOON_SKY_TOP + MOON_SKY_AT * (0.80 * (y1 - y0) - MOON_SKY_TOP)
    mx, my = np.floor(mx) + 0.5, np.floor(my) + 0.5        # on a pixel centre: the disc is mirror-symmetric
    return (mx, my, MOON_RADIUS) if local else (x0 + mx, y0 + my, MOON_RADIUS)


def moon_disc(shape, glass):
    """Fix B (after 1.0.2): the moon as the rasterised ideal disc, round on the display: the pixels whose centre
    lies inside the circle of radius MOON_RADIUS rows, measured with the display pixel aspect."""
    mx, my, mr = window_moon(glass)
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]] + 0.5
    return np.hypot((xx - mx) * PIXEL_ASPECT, yy - my) < mr


SNOW_GLINT = 0.08                   # share of entry 15 in snow lit by the moon, looking down; up to 1.55 x that
                                    # towards the horizon (forward scattering); shadowed snow has none
SNOW_GLINT_Z = 60.0                 # distance (m) at which the glint share is SNOW_GLINT
SNOW_FOV = 40.0                     # vertical field of view of the window view (degrees)
SNOW_EYE = 2.5                      # height of the window above the snow (m)


def moonlit_snow(Y, X, horizon, moon, firs, size):
    """Fix B2 (after 1.0.2): the snow field under a moon about 8 degrees above the horizon, as in the reference
    render build/final103/window-reference/moon_reference.py. Snow reflects diffusely, so the lit field is even,
    with a mild forward-scattering lobe (Henyey-Greenstein, g 0.35) towards the horizon; the firs, seen as cones
    standing on the ground, cast shadows found by marching from each snow point towards the moon, so the shadows
    radiate from the point on the horizon below the moon and widen towards the viewer. The window has only two
    outdoor entries, and the flakes are drawn in entry 15, so the snow is entry 14 with a sparse sprinkle of 15
    in the lit parts (share SNOW_GLINT times the lobe) and none in the shadows. Returns linear RGB as a mix of the
    two outdoor colours, which the dither turns into that share of 15 (flat_window keeps it)."""
    mx, my = moon
    w, h = size
    f = (h / 2) / np.tan(np.radians(SNOW_FOV / 2))
    cx = w / 2
    el, az = np.arctan((horizon - my) / f), np.arctan((mx - cx) / f)
    light = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)])
    cones = []
    for fx, fb, fh, fw in firs:
        z = SNOW_EYE * f / (fb - horizon)
        cones.append(((fx - cx) * z / f, z, fh * z / f, fw * z / f))
    g = Y > horizon + 0.02
    gy, gx = Y[g], X[g]
    wz = SNOW_EYE * f / (gy - horizon)
    wx = (gx - cx) * wz / f
    lit = np.ones(wx.shape, bool)
    for s in np.geomspace(0.5, 600, 260):
        px, py, pz = wx + light[0] * s, light[1] * s, wz + light[2] * s
        for tx, tz, th, tr in cones:
            rad = tr * (1 - np.clip(py / th, 0, 1))
            lit &= ~((py >= 0) & (py <= th) & ((px - tx) ** 2 + (pz - tz) ** 2 < rad ** 2))
    view = -np.stack([wx, -SNOW_EYE * np.ones_like(wx), wz], -1)
    view /= np.linalg.norm(view, axis=-1, keepdims=True)
    gph = 0.35
    hg = (1 - gph ** 2) / (1 + gph ** 2 - 2 * gph * -(view @ light)) ** 1.5
    share = np.zeros(Y.shape)
    # after 1.0.2: each pixel covers more snow towards the horizon, so it holds more glints: the share grows with
    # the distance (square root, SNOW_GLINT at SNOW_GLINT_Z metres), sparse at the viewer's feet
    depth = np.clip(np.sqrt(wz / SNOW_GLINT_Z), 0.35, 1.8)
    share[g] = SNOW_GLINT * depth * (0.75 + 0.25 * hg) * lit
    c14, c15 = (sc.srgb_to_linear(np.array(c) / 255.0) for c in OUTDOOR_SRGB)
    return c14 + share[..., None] * (c15 - c14)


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
    mx, my, mr = window_moon(glass, local=True)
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
    d_disc = np.hypot((X - mx) * PIXEL_ASPECT, Y - my)                 # round on the display (fix B)
    moon = np.clip((mr - d_disc) * S * 0.5 + 0.5, 0, 1) * (0.55 + 0.45 * veil)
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
        if fx == 31:
            # fix A (after 1.0.2): the top ledge of the fir nearest the moon, lit by the ledge and rim terms, was a
            # lone 2 x 2 dot of entry 15 at picture (349-350, 85-86). The fir's top (picture rows 74-95) is a plain
            # black silhouette in the pixels it covers fully: no ledge, no rim, and no silhouette blue, which
            # dithers to some 14. Pixels it covers in part keep their light.
            plain = (inside | trunk) & (t > 0.60)
        # long shadow towards the viewer (down the picture, away from the moon); from WINDOW_GROUND down it remains
        # only in the pixels a fir covers in part (fix B2 below)
        sx = fx + (fx - mx) * 0.35 * (Y - fb) / 20
        shadow = (Y > fb) & (np.abs(X - sx) < fw * 0.35 * np.exp(-(Y - fb) / 18)) & g
        img = np.where(shadow[..., None], img * 0.55, img)
    # fix B2 (after 1.0.2): from picture row WINDOW_GROUND down, moonlit snow with the fir shadows of a low moon
    # (moonlit_snow). The pixels a fir covers in part keep the ground above, so the dither leaves the fir
    # silhouettes as they were; the first ground row, above WINDOW_GROUND, keeps it too.
    # Glass pixels next to the frame get no glint: the room's despeckle compares frame pixels with them.
    cover = tree.reshape(y1 - y0, S, x1 - x0, S).any((1, 3)).repeat(S, 0).repeat(S, 1)
    new_ground = (Y >= WINDOW_GROUND - y0) & ~cover
    snow = moonlit_snow(Y, X, horizon, (mx, my), firs, (x1 - x0, y1 - y0))
    rim_px = ndimage.binary_dilation(~glass, np.ones((3, 3), bool))[y0:y1, x0:x1].repeat(S, 0).repeat(S, 1)
    snow[rim_px] = snow[0, 0]                                        # entry 14: no ground in the top row
    img = np.where(new_ground[..., None], snow, img)
    # silver rim light where the tree edge faces the moon glow
    dist_out = ndimage.distance_transform_edt(tree) / S
    edge = np.clip(1 - dist_out / 0.9, 0, 1) * tree
    toward = np.clip(1 - d / 34, 0, 1) ** 1.5
    rim = edge * toward * 0.9 + ledge * tree * (0.08 + 0.35 * toward)
    silhouette = np.array([0.002, 0.003, 0.009])
    img = np.where(tree[..., None], silhouette + rim[..., None] * np.array([0.30, 0.34, 0.42]), img)
    out = img.reshape(y1 - y0, S, x1 - x0, S, 3).mean((1, 3))
    if MOON_PLAIN_TOP:
        out[plain.reshape(y1 - y0, S, x1 - x0, S).all((1, 3))] = 0.0
    res = lin.copy()
    box = res[y0:y1, x0:x1]
    m = glass[y0:y1, x0:x1]
    box[m] = out[m]
    return res


BURN_STEPS = 128                    # fire vigour: one value per 512 engine frames (10.2 s), period 43.6 min
BURN_SPAN = 14                      # the fire level moves up to 14 of 64 steps either way (12 until 1.0.2, 20 in
                                    # round 2, which flat-topped the room light; realism review 2, item 9)


def burn_table(seed=20261204):
    """How strongly the fire burns, over minutes: it settles and revives as the logs burn, independent of the
    flame clips. A few slow cosines with random phases (periods of 7 to 22 minutes), periodic over the table,
    scaled to 0..2 BURN_SPAN; the engine adds value - BURN_SPAN to each frame's fire level."""
    rng = np.random.default_rng(seed)
    t = np.arange(BURN_STEPS) / BURN_STEPS
    v = sum(rng.uniform(0.5, 1.0) / k * np.cos(2 * np.pi * (k * t + rng.uniform())) for k in range(2, 7))
    v = (v - v.min()) / (v.max() - v.min())
    return [int(round(x * 2 * BURN_SPAN)) for x in v]


# The flame entries 8-11 are points on the fire simulation's own colour ramp (art/upic_fire.py
# flame_colour): dark red tips and embers, orange body, amber, yellow-white core. The fire level moves
# the points along the ramp, so a low fire is dimmer and redder and a high fire brighter and whiter,
# and no channel ever clips. The firelight on the room (entry 7) is a lit surface colour whose
# brightness follows the fire level, without changing its hue.
FLAME_POINTS = [0.24, 0.50, 0.90, 1.22]
FLAME_SPAN = (0.86, 1.10)            # ramp scale at fire level 0 and 63 (1.0 near the middle)
GLOW_SPAN = (0.60, 1.30)             # firelight gain at fire level 0 and 63 ((0.74, 1.22) until 1.0.2)
ROOM_SPAN = (0.88, 1.12)             # gain of the room mid tones (entries 4 and 6) at fire level 0 and 63
                                     # ((0.94, 1.06) until the 1.0.2 scene fixes)
ROOM_ENTRIES = [4, 5, 6, 7]          # sent per frame from the smoothed fire level (5 stays constant)
ROOM_TABLE = 0x01FC00               # 64 rows of 16 bytes: entries 4-7 by smoothed level


def flame_entries(scale=1.0):
    return {e: uf.flame_colour(p * scale) for e, p in zip(sc.FIRE, FLAME_POINTS)}


def hue_safe(c):
    """Scale a linear colour down to the gamut without changing its hue."""
    return c / max(1.0, float(np.max(c)))


# The lit room tones (after the 1.0.2 scene fixes, user: "too brown ... earlier versions were more orange, warm"):
# the grade's mid-tone lift had turned the light neutral (6) into a pale beige, (184, 117, 69) on the C64U. Entries
# 4, 6 and the firelight 7 get more chroma (and 4 and 6 a little less lightness, which the lift gives back), so the
# lit surfaces read orange as in 1.0.1, whose entry 6 was (155, 79, 34); the dark tones stay as they are.
LIT_WARM = {4: (1.25, 0.93), 6: (1.25, 0.93), 7: (1.1, 1.0)}   # entry: (OKLab chroma gain, lightness gain)


def lit_warm(base_lin):
    out = np.array(base_lin, float)
    for e, (kc, kl) in LIT_WARM.items():
        L, a, b = sc.oklab(out[e])
        out[e] = np.clip(sc.oklab_to_linear(np.array([L * kl, a * kc, b * kc])), 0, 1)
    return out


def palette_tables(base_lin):
    """Linear-light palettes: fire levels, lamp phases, outdoor drift."""
    base_lin = lit_warm(base_lin)
    fire = np.zeros((LEVELS, 5, 3))
    room = np.zeros((LEVELS, 4, 3))
    for lv in range(LEVELS):
        u = lv / (LEVELS - 1)
        fire[lv, 0] = hue_safe(base_lin[sc.GLOW] * (GLOW_SPAN[0] + (GLOW_SPAN[1] - GLOW_SPAN[0]) * u))
        g = ROOM_SPAN[0] + (ROOM_SPAN[1] - ROOM_SPAN[0]) * u
        room[lv] = [hue_safe(base_lin[4] * g), base_lin[5], hue_safe(base_lin[6] * g), fire[lv, 0]]
        for k, c in enumerate(flame_entries(FLAME_SPAN[0] + (FLAME_SPAN[1] - FLAME_SPAN[0]) * u).values()):
            fire[lv, 1 + k] = hue_safe(c)
    dim = base_lin[LED_OFF]                          # an unlit LED: the darkest warm tone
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
    return fire, lamps, outdoor, dim, room


# Colour grade of every palette the engine sends (static, fire, LEDs, outdoor): more saturated colours and
# brighter mid-tones, with the night shadows and the bright fire colours unchanged (OKLab, gamut-mapped).
GRADE_CHROMA = 1.0         # chroma gain (1.0.1 used 1.15 on every entry, which strengthened the orange cast)
GRADE_BLUE = 1.0           # extra chroma gain for blue hues (the window)
GRADE_LIFT = 0.06          # lightness lift, largest at L = 0.525, none below 0.30 or above 0.75

# Source grade: a relighting. The painting is lit by one saturated orange light everywhere, so every material
# carries the same orange cast. The grade divides that light out and lights each pixel again with the fire,
# the room's only light (user, 1.0.2): amber near the opening, and further away the same warm light as a camera
# with a slightly warm white balance records it (linear RGB, luminance of every pixel kept). The hue stays
# warm everywhere; only the brightness, which the painting already has, falls off with distance.
Y709 = np.array([0.2126, 0.7152, 0.0722])
SRC_LIGHT = np.array([1.0, 0.74, 0.50])      # the painting's light
FIRE_LIGHT = np.array([1.0, 0.66, 0.37])     # firelight: amber, as a camera balanced for the room sees it
ROOM_LIGHT = np.array([1.0, 0.75, 0.51])     # the firelight further from the fire: the painting's own warm light
FIRE_REACH = 60.0                            # pixels from the fire opening at which firelight is half
MANTEL_SHADE = 0.30                          # firelight left on the wall above the mantel
WAX_CHROMA = 0.6                             # candle wax before the palette fit (wax_bodies finds the bodies by it)
STONE_CHROMA = 0.85                          # masonry away from the fire: warm grey stone, not brown
TREE_HUE = 2.5                               # needle hue (OKLab radians, about 143 degrees: evergreen)
TREE_PULL = 0.85                             # how far the needles' hue moves towards TREE_HUE
TREE_DEPTH = 1.3                             # local lightness contrast of the needles (tonal depth)
TREE_CHROMA = 1.3                            # needle chroma: a deep evergreen, not sage grey
ROOM_CHROMA = 1.2                            # room surfaces (not needles, wax, window, fire): warm amber-brown,
ROOM_HUE = 0.873                             # at about 1.0.1's hue (50 degrees) and 80 % of its chroma
ROOM_HUE_PULL = 0.5
LIT_DETAIL = 0.6                             # local lightness contrast of surfaces, scaled by their firelight
ROOM_EXPOSURE = 1.2                          # linear gain on the room surfaces: after the 1.0.2 scene fixes the user
                                             # found the room dull and brown; 40 % of it sat in the darkest warm tone
                                             # (OKLab L 0.21) against 25 % in 1.0.1, whose room had its bulk at L 0.26


def firelight_map(shape=(sc.H, sc.W)):
    """Share of firelight in the light of each pixel, 0-1: 1 at the fire opening, half at FIRE_REACH
    pixels from it (inverse square), and shaded by the mantel above it."""
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    x0, y0, x1, y1 = sc.FIREBOX
    dx = np.maximum(0, np.maximum(x0 + 10 - xx, xx - (x1 - 10)))
    dy = np.maximum(0, np.maximum(y0 + 25 - yy, yy - (y1 - 5)))
    f = 1 / (1 + (np.hypot(dx / 1.2, dy) / FIRE_REACH) ** 2)
    f *= MANTEL_SHADE + (1 - MANTEL_SHADE) * np.clip((yy - 62) / 10, 0, 1)
    return ndimage.gaussian_filter(f, 4)


def relight(lin, fire):
    """Divide out SRC_LIGHT and light each pixel with fire * FIRE_LIGHT + (1 - fire) * ROOM_LIGHT,
    keeping its luminance."""
    light = ROOM_LIGHT * (1 - fire[..., None]) + FIRE_LIGHT * fire[..., None]
    out = lin * (light / SRC_LIGHT)
    out *= ((lin @ Y709) / np.maximum(out @ Y709, 1e-6))[..., None]
    return np.clip(out, 0, 1)


def candle_wax_mask(lin):
    """The candle bodies below the wicks (the flames stay untouched)."""
    m = np.zeros(lin.shape[:2], bool)
    for cx, cy in CANDLE_CENTRES:
        m[cy + 6:cy + 26, cx - 9:cx + 10] = True
    return m


def source_grade(lin):
    """Grade of the source picture before the palette is fitted, towards a photograph of a room lit by a
    fire, candles and the winter twilight: relit (relight), candle wax ivory, and the needles of the tree
    an evergreen with light and shade. The flames are left as painted (the fire frames replace them)."""
    masks = sc.scene_masks(lin)
    fire = firelight_map(lin.shape[:2])
    out = relight(lin, fire)
    out = np.where(masks["firebox"][..., None], lin, out)
    lab = sc.oklab(out)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    wax = candle_wax_mask(lin) & (L > 0.45)
    stone = np.zeros_like(wax)
    for r in sc.STONE:
        stone |= sc.rect_mask(r)
    stone = ndimage.gaussian_filter((stone & ~masks["firebox"]).astype(float), 1.5)
    k = np.where(wax, WAX_CHROMA, 1.0) * (1 - (1 - STONE_CHROMA) * stone * (1 - fire))
    a, b = a * k, b * k
    rgb = sc.to_rgb8(lin).astype(float)
    r, g, bl = (ndimage.uniform_filter(rgb[..., c], 3) for c in range(3))
    needles = ndimage.binary_opening((bl < 0.30 * r) & (g > 0.55 * r) & (r > 8) & masks["tree"])
    tree = ndimage.gaussian_filter(needles.astype(float), 0.8)
    C, h = np.hypot(a, b), np.arctan2(b, a)
    h = h + TREE_PULL * tree * (TREE_HUE - h)
    C = C * (1 + (TREE_CHROMA - 1) * tree)
    room = ndimage.gaussian_filter((~(masks["firebox"] | masks["window"] | masks["green"] | masks["foliage"]
                                      | candle_wax_mask(lin))).astype(float), 1.5) * (1 - tree)
    h = h + ROOM_HUE_PULL * room * (ROOM_HUE - h) * (C > 0.01)
    C = C * (1 + (ROOM_CHROMA - 1) * room)
    a, b = C * np.cos(h), C * np.sin(h)
    detail = L - ndimage.gaussian_filter(L, 3)
    lit = fire * ~masks["firebox"] * (1 - tree)
    L = L + TREE_DEPTH * tree * detail + LIT_DETAIL * lit * detail
    out = sc.oklab_to_linear(np.stack([L, a, b], -1))
    out *= (1 + (ROOM_EXPOSURE - 1) * room)[..., None]
    return np.clip(out, 0, 1)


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


# Candle wax form (user, 1.0.2 final: "the candles look very two dimensional"; realism review 2, item 1). Each
# pillar is shaded as a lit cylinder in the static wax tones light neutral (6), warm mid (4) and warm dark (2),
# with solid vertical bands (a half-step dither read as grain on the CRT). Across the body: a Lambert term for a
# light that comes from the front, turned towards the fire (WAX_LIGHT_TURN), a highlight stripe that stays light
# further down than the rest, a dark terminator, reflected light one column inside the shadow edge, and a dark
# outline column on both sides so the body holds against the halo. Down the body: the top rows are lit through the
# wax by the flame, the light falls off downwards, and the foot is darker. The top is a lit rim with cut corners,
# a lip of the warm mid below it, and a small molten pool of flame tones under the wick (round 3 item 3).
WAX_RAMP = [9, sc.GLOW, 4]               # tone for shade levels 0 (lit), 1, 2 (dark): flame orange on the lit side and
                                         # the firelight entry across the body, both following the fire level, so the
                                         # bodies glow orange and breathe with the fire like the rug (1.0.1's bodies
                                         # were flame entries 8-11); the warm mid in the shade
WAX_LIT = (0.80, 0.42)                   # Lambert value above which a pixel is tone 6, resp. tone 4
WAX_LIGHT_TURN = 0.55                    # light direction towards the fire (radians, at 61 px from it)
WAX_TOP_GLOW = (0.30, 4.0)               # light through the wax under the flame: gain and depth (rows)
WAX_LIMB = 0.35                          # darkening towards both edges (limb), so the lit side has an edge too
WAX_FALL = 0.12                          # fall-off of the light from the top to the foot
WAX_FOOT = (0.30, 3)                     # extra darkening of the lowest rows: amount and rows
WAX_POOL = [9, 10, 9]                    # molten pool under the wick (round 3 item 3)


def wax_bodies(idx):
    """Per candle the static wax body below the flame patch: (x0, y0, x1, y1), found as the run of the light
    neutral (6) under the flame, from the first to the last row below the patch that the run fills (the shelf
    glow starts below it)."""
    bodies = []
    for (cx, cy), (_, _, _, py1) in zip(CANDLE_CENTRES, sc.CANDLE_PATCHES):
        row = idx[py1 + 3]
        x0 = x1 = cx
        while row[x0 - 1] == sc.LIGHT:
            x0 -= 1
        while row[x1] == sc.LIGHT:
            x1 += 1
        y0 = py1
        while not (idx[y0, x0 + 2:x1 - 2] == sc.LIGHT).all():
            y0 += 1
        y1 = y0
        while (idx[y1, x0 + 2:x1 - 2] == sc.LIGHT).mean() > 0.75:
            y1 += 1
        bodies.append((x0, y0, x1, y1))
    return bodies


def wax_column_shade(w, cx_offset):
    """Lambert shade (0-1) per column of a body w pixels wide; cx_offset: candle x minus the fire's centre."""
    u = ((np.arange(w) + 0.5) - w / 2) / (w / 2)
    theta = np.arcsin(np.clip(u, -0.999, 0.999))                  # surface normal angle, 0 facing the viewer
    phi = -WAX_LIGHT_TURN * np.clip(cx_offset / 61, -1, 1)        # light from the fire's side
    return np.clip(np.cos(theta - phi), 0, 1) - WAX_LIMB * np.abs(u) ** 6, theta, phi


def shade_wax(idx):
    """Replace the flat wax of each candle body with the shaded cylinder; returns (indices, bodies)."""
    out = idx.copy()
    bodies = wax_bodies(idx)
    fire_x = (sc.FIREBOX[0] + sc.FIREBOX[2]) / 2
    for (cx, cy), (x0, y0, x1, y1) in zip(CANDLE_CENTRES, bodies):
        w = x1 - x0
        top = cy + 5                                              # first row under the wick
        lam, theta, phi = wax_column_shade(w, cx - fire_x)
        hi_col = int(np.argmin(np.abs(theta - phi / 2)))          # highlight: half way between light and viewer
        shadow_left = phi > 0                                     # the light comes from the right
        rows = np.arange(top + 2, y1)
        depth = (rows - (top + 2)) / max(1, y1 - top - 3)         # 0 under the lip, 1 at the foot
        for r, dz in zip(rows, depth):
            v = lam * (1 - WAX_FALL * dz) + WAX_TOP_GLOW[0] * np.exp(-(r - top - 2) / WAX_TOP_GLOW[1])
            if r >= y1 - WAX_FOOT[1]:
                v = v - WAX_FOOT[0]
            lvl = np.where(v > WAX_LIT[0], 0, np.where(v > WAX_LIT[1], 1, 2))
            if dz < 0.85:
                lvl[hi_col] = 0                                   # the highlight stripe
            refl = 1 if shadow_left else w - 2                    # reflected light inside the shadow edge
            if lvl[refl] == 2 and dz < 0.8:
                lvl[refl] = 1
            lvl[[0, -1]] = 2                                      # outline
            out[r, x0:x1] = np.array(WAX_RAMP)[lvl]
            out[r, [x0, x1 - 1]] = 2                              # the dark outline holds against the halo
        out[top, x0 + 2:x1 - 2] = sc.GLOW                         # the lit back rim, corners cut
        out[top + 1, x0:x1] = sc.GLOW                             # the front lip: warm mid at the sides
        out[top + 1, [x0, x0 + 1, x1 - 2, x1 - 1]] = 4
        out[top, cx - 1:cx + 2] = WAX_POOL                        # molten pool under the wick
    return out, bodies


TREE_SIDE = (0.78, 1.22)            # round 2 (item 13): needle brightness at the tree's far and fire side
WALL_RECT = (96, 4, 296, 69)        # round 2 (item 11): the wall above the mantel, softened
WALL_SIGMA = 6.0
WALL_CONTRAST = 0.12                # dither contrast there: a fine mix instead of flat shapes


def tree_side_light(lin, foliage):
    """Realism review item 13: the tree stands in the fire's light, which comes from its right: the needles get
    brighter and a little warmer towards the fire side and darker on the far side."""
    xs = np.nonzero(foliage.any(0))[0]
    u = np.clip((np.arange(lin.shape[1]) - xs.min()) / max(1, xs.max() - xs.min()), 0, 1)
    g = TREE_SIDE[0] + (TREE_SIDE[1] - TREE_SIDE[0]) * u
    gain = np.stack([g * (1 + 0.06 * u), g, g * (1 - 0.04 * u)], -1)[None]
    m = ndimage.gaussian_filter(foliage.astype(float), 1.0)[..., None]
    return np.clip(lin * (1 + m * (gain - 1)), 0, 1)


WINDOW_GROUND = 130                 # first picture row of the snow field in the window
SPECK_MAX = 4                       # largest detached black speck in the window sky that flat_window removes
MOON_NEAR = 12.0                    # display radius round the moon centre in which flat_window draws the disc on 14


def flat_window(idx, glass):
    """Realism review item 12: the moon's halo and the snow field were a regular lattice of moonlit dots (15) on the
    sky (14), which reads as frozen flakes. The share of 15 is measured over a small neighbourhood and drawn
    again as flat areas: 15 where it is dense, 14 where it is sparse, and a checkerboard only in the narrow
    transition; on the snow field (from WINDOW_GROUND) a medium share becomes the checkerboard, a flat mid tone
    on the CRT. The firs (black) are unchanged."""
    sky = glass & np.isin(idx, sc.OUTDOOR)
    d = ndimage.gaussian_filter(((idx == sc.OUTDOOR[1]) & sky).astype(float), 1.6) / np.maximum(ndimage.gaussian_filter(sky.astype(float), 1.6), 1e-3)
    yy, xx = np.mgrid[0:idx.shape[0], 0:idx.shape[1]]
    out = idx.copy()
    # round 3 (realism review 2, item 10): no checkerboard: the moon is a solid disc with a plain edge, the snow
    # field flat moonlit snow (15) with its own irregular edge and flat shadows (14)
    new = np.where(d > np.where(yy >= WINDOW_GROUND, 0.15, 0.5), sc.OUTDOOR[1], sc.OUTDOOR[0])
    # fix B (after 1.0.2): the halo dithers to about half 15 next to the disc, so the threshold merged it into a
    # 15 x 12 px blob with flat top, bottom and left edge. Near the moon the sky is now 14 and the disc exactly
    # the rasterised circle; the fir pixels in front of it (black) stay as they are.
    mx, my, _ = window_moon(glass)
    near = np.hypot((xx + 0.5 - mx) * PIXEL_ASPECT, yy + 0.5 - my) < MOON_NEAR
    new = np.where(near, np.where(moon_disc(idx.shape, glass), sc.OUTDOOR[1], sc.OUTDOOR[0]), new)
    # fix B2 (after 1.0.2): the snow field is a sparse blue-noise sprinkle of 15 on 14 (moonlit_snow), kept as
    # dithered; the threshold at 0.15 made a bright column of solid 15 under the moon
    new = np.where(yy >= WINDOW_GROUND, idx, new)
    out[sky] = new[sky]
    # after 1.0.2: a fir tip that dithers to a few black pixels detached from the tree (the moon moved up, so the
    # rim light thins the tips) is sky: black specks of up to SPECK_MAX pixels in the sky become entry 14
    black = glass & (idx == 0) & (yy < WINDOW_GROUND)
    lab, n = ndimage.label(black, np.ones((3, 3), int))
    size = ndimage.sum(black, lab, np.arange(1, n + 1))
    out[np.isin(lab, np.nonzero(size <= SPECK_MAX)[0] + 1)] = sc.OUTDOOR[0]
    return out


def soft_wall(idx, lin, dith, sets, thresh):
    """Realism review item 11: the wall above the mantel was two flat browns in hard-edged tongue shapes (the
    strongest banding of the picture), and the candle halos were blotches. The wall is blurred (WALL_SIGMA, the
    flames excluded; the halos are drawn afterwards by candle_halos) and dithered with a fine mix of the static room
    tones; a feathered edge joins it to the rest of the picture. The firelight and flame entries are not used."""
    x0, y0, x1, y1 = WALL_RECT
    # the wall alone (normalised convolution without the wax and the flames), then a soft glow round each flame
    src = np.ones(idx.shape, bool)
    for bx0, by0, bx1, by1 in wax_bodies(idx):
        src[by0 - 1:by1 + 1, bx0 - 1:bx1 + 1] = False
    for cx, cy in CANDLE_CENTRES:
        src[cy - 9:cy + 7, cx - 4:cx + 5] = False
    m = src.astype(float)
    blur = np.stack([ndimage.gaussian_filter(lin[..., c] * m, WALL_SIGMA) for c in range(3)], -1)
    blur /= np.maximum(ndimage.gaussian_filter(m, WALL_SIGMA), 1e-3)[..., None]
    yy, xx = np.mgrid[0:lin.shape[0], 0:lin.shape[1]]
    edge = np.minimum.reduce([xx - x0, x1 - 1 - xx, yy - y0, y1 - 1 - yy]).astype(float)
    wgt = np.clip(edge / 6.0, 0, 1)[..., None]
    soft = lin * (1 - wgt) + blur * wgt
    room = dith.room_contrast
    dith.room_contrast, dith.tables = WALL_CONTRAST, {}
    wall_idx = dith.apply(soft, np.ones(idx.shape[:2], np.int8), {1: sets[1]}, thresh)
    dith.room_contrast, dith.tables = room, {}
    m = wgt[..., 0] > 0
    for bx0, by0, bx1, by1 in wax_bodies(idx):           # not the wax bodies (shaded later)
        m[by0:by1, bx0:bx1] = False
    out = idx.copy()
    out[m] = wall_idx[m]
    return out


# Round 3 (realism review 2, item 2): the candle halo was a one-pixel dither of the warm mid (4) on the warm dark
# (2), two tones too far apart to merge, so it read as a dotted ring. It is now drawn in steps: a small solid aura
# of entry 4 round the flame, a two-pixel ring of 4 and 2 alternating, flat entry 2 further out, then a slow
# fall from 2 to the darkest warm tone (1) with the blue-noise threshold, merged between the candles (the largest
# of the three glows counts), so no arc closes round one candle. No entry-4 pixel is left on the wall beyond the
# ring. The distance is measured to an ellipse round the resting flame.
HALO_FLAME = (3.0, 4.0, 1.0)          # the resting flame's bright part as an ellipse: half width, half height,
                                      # centre above cy
HALO_AURA = 4.0                       # solid entry 4 up to this distance from the flame (px; 2 until the 1.0.2
                                      # scene fixes: the user missed 1.0.1's warm glow round the candles)
HALO_RING = 4.0                       # then a ring of 4 / 2 alternating
HALO_FLAT = 24.0                      # flat entry 2 up to this distance
HALO_FALL = 26.0                      # then 2 -> 1 over this distance
HALO_WALL = 1.0                       # gain on the wall's own share of entry 2 away from the candles (0.75 left the
                                      # whole wall a coarse 1/2 dither)


def halo_distance(shape):
    """Distance (px, approximate) from the nearest candle flame's ellipse."""
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    ax, ay, up = HALO_FLAME
    d = np.full(shape, np.inf)
    for cx, cy in CANDLE_CENTRES:
        dx, dy = xx - cx, yy - (cy - up)
        r = np.hypot(dx / ax, dy / ay)
        scale = np.hypot(dx, dy) / np.maximum(r, 1e-6)            # the ellipse's radius in this direction
        d = np.minimum(d, np.where(r > 1, np.hypot(dx, dy) - scale, 0))
    return d


def candle_halos(idx, thresh):
    """Redraw the wall above the mantel round the candle flames (see HALO_*)."""
    x0, y0, x1, y1 = WALL_RECT
    out = idx.copy()
    wall = np.zeros(idx.shape, bool)
    wall[y0:y1, x0:x1] = True
    wall &= np.isin(idx, [1, 2, 4])
    for (cx, cy), (bx0, by0, bx1, by1) in zip(CANDLE_CENTRES, wax_bodies(idx)):
        wall[cy + 5:by1 + 1, bx0:bx1] = False                    # the body from the row under the wick
    d = halo_distance(idx.shape)
    level = np.where(idx == 1, 0.0, 1.0)                             # the wall's own share of entry 2
    share = ndimage.gaussian_filter(level * wall, 3.0) / np.maximum(ndimage.gaussian_filter(wall.astype(float), 3.0), 1e-3)
    glow = np.clip(1 - (d - HALO_FLAT) / HALO_FALL, 0, 1)
    p = np.maximum(HALO_WALL * share, glow)
    new = np.where(p > thresh, 2, 1)
    yy, xx = np.mgrid[0:idx.shape[0], 0:idx.shape[1]]
    new = np.where(d <= HALO_AURA + HALO_RING, np.where((xx + yy) % 2 == 0, 4, 2), new)
    new = np.where(d <= HALO_AURA, 4, new)
    out[wall] = new[wall]
    return out


def candle_pools(idx, bodies, thresh):
    """Realism review item 11: each candle lights a short pool on the mantel beside its foot and leaves a
    one-row contact shadow under it."""
    out = idx.copy()
    for x0, y0, x1, y1 in bodies:
        out[y1, x0:x1] = 2
        for k in range(1, 6):
            for x in (x0 - k, x1 - 1 + k):
                for dy, fall in ((0, 6.0), (1, 4.0)):
                    if thresh[y1 + dy, x] < 1 - k / fall:
                        out[y1 + dy, x] = sc.LIGHT
    return out


GLOW_SOFT = 2.5                     # firelight (entry 7) edge: blur radius of its area, pixels


def soften_glow(idx, lit, thresh):
    """Realism review item 3: the firelight entry 7 ends in hard, stepped borders (the rug pool, the hearth lip),
    so its flicker is all or nothing by pixel. Its area is blurred and dithered again with the fixed blue-noise
    threshold, inside the regions that may use it: light neutral (6) and warm mid (4) pixels near it take entry 7
    with the blurred share, and entry-7 pixels at the fringe give way to their most common other neighbour."""
    m = (idx == sc.GLOW).astype(float)
    soft = ndimage.gaussian_filter(m, GLOW_SOFT)
    out = idx.copy()
    on = lit & ((idx == sc.LIGHT) & (soft > 0.15 + 0.7 * thresh) | (idx == 4) & (soft > 0.45 + 0.5 * thresh))
    out[on] = sc.GLOW
    off = lit & (idx == sc.GLOW) & (soft < 0.1 + 0.4 * thresh)
    for y, x in zip(*np.nonzero(off)):
        win = idx[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel()
        win = win[win != sc.GLOW]
        if len(win):
            out[y, x] = np.bincount(win).argmax()
    return out


def lone_glow(idx, where):
    """Realism review item 6: a single entry-7 pixel with no entry-7 neighbour flickers alone in dark stone or by
    the tree pot; it takes the most common colour of its neighbours."""
    m = idx == sc.GLOW
    ring = np.ones((3, 3), int)
    ring[1, 1] = 0
    alone = m & (ndimage.convolve(m.astype(int), ring, mode="constant") == 0) & where
    out = idx.copy()
    for y, x in zip(*np.nonzero(alone)):
        win = idx[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel()
        out[y, x] = np.bincount(win[win != sc.GLOW]).argmax()
    return out


def smooth_levels(emission, lo, hi):
    """The level of the room's firelight (entries 4-7): the fire level low-passed over three frames, [1, 2, 1] / 4
    of the neighbours in each segment's own order (periodic per segment, so a segment's start and end use its own
    frames), so the lit surfaces have no single-frame steps."""
    n = len(emission)
    e = np.asarray(emission, float).reshape(-1, uf.SEGMENT)
    sm = (np.roll(e, 1, 1) + 2 * e + np.roll(e, -1, 1)) / 4
    return np.clip(np.round((sm.reshape(n) - lo) / (hi - lo) * (LEVELS - 1)), 0, LEVELS - 1).astype(int)


def candle_mask(h, w, cx_local, wick):
    """Where a candle frame may differ from the still: 1 in an ellipse around the flame, a soft edge, and 0 on
    the rectangle's border ring and on the wick row and below (wax), so the frames join the still without a seam
    (user, 1.0.2 final: the stamped rectangle showed as the flame moved)."""
    ax, ay, up = CANDLE_FLAME
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    r = np.hypot((xx - cx_local) / ax, (yy - (wick - up)) / ay)
    m = np.clip((1 - r) / CANDLE_FEATHER, 0, 1)
    m[[0, -1], :] = 0
    m[:, [0, -1]] = 0
    m[wick:] = 0
    return m


# Round 2 (realism review items 10 and 17): the candle flames are drawn, not warped from the painting: a teardrop
# on the wick, widest in its lower quarter, with a bright base (at most CANDLE_CORE_PX pixels of the white entry
# 11, whose colour swings most with the hearth), a yellow body (10), orange (9) and dark orange (8) edges and tip,
# and a dark wick pixel. Each candle has its own height and lean.
CANDLE_HEIGHT = [10.5, 12.0, 11.0]       # flame height at the middle height step (rows)
CANDLE_LEAN = [-0.3, 0.0, 0.4]          # tip offset at rest (px; + = right)
CANDLE_WIDTH = 3.0                      # half width at the widest point (px)
CANDLE_CORE_PX = 2                       # white core pixels (entry 11), in the middle of the flame
CANDLE_CORE_AT = 0.4                     # the core's height in the flame (0 base, 1 tip)
CANDLE_TIP_ROWS = 2                      # rows of entry 8 at the tip


def draw_flame(h, w, cxl, wick, height, lean, s_up=4, width=CANDLE_WIDTH):
    """Coverage and intensity (h, w) of a teardrop flame whose base sits on row `wick` (exclusive)."""
    yy, xx = np.mgrid[0:h * s_up, 0:w * s_up].astype(float)
    y = (yy + 0.5) / s_up
    x = (xx + 0.5) / s_up
    s = (wick - y) / height                                  # 0 at the base, 1 at the tip
    r = np.where(s < 0.25, np.sqrt(np.clip(s, 0, None) / 0.25), np.clip((1 - s) / 0.75, 0, 1) ** 1.3) * width
    d = np.abs(x - (cxl + lean * np.clip(s, 0, 1) ** 2)) / np.maximum(r, 1e-3)
    inside = (s >= 0) & (s <= 1) & (d < 1)
    inten = np.where(inside, (1 - d ** 2) * (1.05 - 0.75 * np.clip(s, 0, 1)), 0)
    cover = inside.reshape(h, s_up, w, s_up).mean((1, 3))
    inten = inten.reshape(h, s_up, w, s_up).sum((1, 3)) / np.maximum(inside.reshape(h, s_up, w, s_up).sum((1, 3)), 1)
    return cover, inten


# Fix C (after 1.0.2): 16 lean x 8 height images with sub-pixel steps, chosen every frame by a smooth motion
# (art/candle_model.py, native/upic/candles.s) instead of a random walk over 8 x 4 whole-pixel steps. The flame bends
# from the wick (the offset grows with the square of the height in the flame, draw_flame), and stretches and narrows
# a little as it leans.
CANDLE_SWAY = (0.5, 0.2)                # tip offset per lean step (px), towards the window for a higher index: 0.5 px
                                        # per step up to 3 steps from LEAN_REST (the slow sway and the flicker in
                                        # still air), 0.2 px per step beyond (draughts): -2.5 to +2.9 px
CANDLE_SCALE = (0.84, 0.05)             # flame height: CANDLE_HEIGHT * (0.84 + 0.05 * height step 0-7), as 1.0.1's
                                        # 0.82-1.18


def candle_sway(lean):
    """Tip offset (px) of lean index `lean` (see CANDLE_SWAY)."""
    d = lean - candle_model.LEAN_REST
    return CANDLE_SWAY[0] * min(d, 3) + CANDLE_SWAY[1] * max(0, d - 3)
CANDLE_STRETCH = (0.06, 0.08)           # at full lean: 6 % taller, 8 % narrower
CANDLE_NUDGES = [(0, 0)] + [(dl * k, ds * k) for k in (1, 2, 3) for dl, ds in ((0.12, 0), (-0.12, 0), (0, 0.03),
                                                                      (0, -0.03), (0.12, 0.03), (-0.12, -0.03))]
CANDLE_REST = 3 * candle_model.LEANS + candle_model.LEAN_REST   # the image in the still: height 3, still air


def candle_frames(still, mask_soft, centre, c):
    """CANDLE_FRAMES frames (lean j % 16, height j // 16) of candle c drawn over the still's patch `still`; pixels
    outside the flame mask stay the still's."""
    cx, cy = centre
    x0 = (cx + CANDLE_RECT[0]) & ~1
    h, w = still.shape
    wick = cy + 5 - (cy + CANDLE_RECT[1])

    def render(li, hi, nudge_lean, nudge_scale):
        sway = candle_sway(li) + nudge_lean
        bend = abs(sway) / candle_sway(candle_model.LEANS - 1)
        hs = (CANDLE_SCALE[0] + CANDLE_SCALE[1] * hi + nudge_scale) * (1 + CANDLE_STRETCH[0] * bend)
        cover, inten = draw_flame(h, w, cx - x0 + 0.5, wick, CANDLE_HEIGHT[c] * hs, CANDLE_LEAN[c] + sway, s_up=8,
                                  width=CANDLE_WIDTH * (1 - CANDLE_STRETCH[1] * bend))
        fr = still.copy()
        draw = (cover > 0.3) & (mask_soft > 0)
        # round 3 (realism review 2, item 3): a pale yellow candle flame, not a small hearth flame: body entry 10,
        # a one-pixel rim of 9, entry 8 only in the top rows of the tip, the white core (11) in the middle of the
        # flame, not at its base, and a dark pixel between the wick and the flame
        e = np.full(draw.shape, 10)
        pad = np.pad(draw, 1)
        inner = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
        e[draw & ~inner] = 9
        rows = np.nonzero(draw.any(1))[0]
        if len(rows):
            e[:rows[0] + CANDLE_TIP_ROWS] = np.where(draw[:rows[0] + CANDLE_TIP_ROWS], 8, e[:rows[0] + CANDLE_TIP_ROWS])
            mid = int(round(rows[-1] - CANDLE_CORE_AT * (rows[-1] - rows[0])))
            axis = np.nonzero(draw[mid])[0]
            if len(axis):
                core = axis[np.argmin(np.abs(axis - (cx - x0 + 0.5 + (CANDLE_LEAN[c] + sway) * CANDLE_CORE_AT ** 2)))]
                e[mid, core] = 11
                if CANDLE_CORE_PX > 1 and draw[mid - 1, core] and inner[mid - 1, core]:
                    e[mid - 1, core] = 11
        fr[draw] = e[draw]
        cxi = cx - x0
        if mask_soft[wick - 1, cxi] > 0:
            fr[wick - 1, cxi] = 1                   # the wick
        if mask_soft[wick - 2, cxi] > 0 and draw[wick - 2, cxi]:
            fr[wick - 2, cxi] = 2                   # the dark base of the flame round the wick
        return fr

    # fix C: the engine moves lean and height by one step per frame, so an image that equals a neighbour one step
    # away (lean, height or both) would show no change in that frame. Such an image is drawn again with a small
    # sub-pixel nudge until it differs from every neighbour drawn before it.
    frames = []
    for j in range(CANDLE_FRAMES):
        li, hi = j % candle_model.LEANS, j // candle_model.LEANS
        near = [frames[(hi + dh) * candle_model.LEANS + li + dl] for dh, dl in ((0, -1), (-1, -1), (-1, 0), (-1, 1))
                if 0 <= hi + dh and 0 <= li + dl < candle_model.LEANS]
        for nudge in CANDLE_NUDGES:
            fr = render(li, hi, *nudge)
            if not any((fr == f).all() for f in near):
                break
        frames.append(fr)
    return frames


dith_sets = None


def pack_columns(idx):
    """(rows, cols even) indices -> column-major bytes, low nybble = even x."""
    pairs = idx[:, 0::2] | (idx[:, 1::2] << 4)
    return pairs.T.copy().tobytes()


FIRE_BYTES_MAX = 4037       # bytes per fire frame in picture round 2 (the probe's work_peak); round 3 must not exceed it


def trim_fire_columns(fire_idx, limit):
    """The engine copies, per byte column, every row between the first and the last row that changes in any frame,
    so a rare high tongue tip lengthens every frame's copy. While the total is above `limit`, the end row (top or
    bottom) of a column that changes in the fewest frames is fixed to its most common value in all frames.
    Changes fire_idx in place; returns the number of rows fixed."""
    n, h, w = fire_idx.shape
    pairs = fire_idx.reshape(n, h, w // 2, 2)
    diff = (pairs != pairs[0]).any(3)                               # (n, rows, columns)
    count = diff.sum(0)
    fixed = 0
    while True:
        spans = []
        for c in range(w // 2):
            rows = np.nonzero(count[:, c])[0]
            if len(rows):
                spans.append((c, rows[0], rows[-1]))
        if sum(b - a + 1 for _, a, b in spans) <= limit:
            return fixed
        c, r = min(((c, r) for c, a, b in spans for r in {a, b}), key=lambda cr: count[cr[1], cr[0]])
        for k in range(2):
            col = fire_idx[:, r, 2 * c + k]
            fire_idx[:, r, 2 * c + k] = np.bincount(col).argmax()
        count[r, c] = 0
        fixed += 1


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
    # The palette is fitted to what the screen shows: the firebox holds a simulated fire frame, not the
    # painted flames. The fire model only reads the firebox, which the grade leaves as painted.
    graded = source_grade(sc.load_source())
    fx0, fy0, fx1, fy1 = sc.FIREBOX
    # the palette is fitted to the round-1 fire (legacy), so the round-2 fire does not change the still
    # (1024 frames on 4 keyframes with steps 1 and 2, as it was built then)
    keys, jumps_ = uf.KEYS, uf.JUMPS
    uf.KEYS, uf.JUMPS = 4, (1, 2)
    shown = uf.HearthFire(graded, sc.scene_masks(graded), n=1024, legacy=True).frame(uf.SEGMENT // 2)[0]
    uf.KEYS, uf.JUMPS = keys, jumps_
    fm = uf.HearthFire(graded, sc.scene_masks(graded), n=n_frames)

    def fitting_grade(src):
        g = source_grade(src)
        g[fy0:fy1, fx0:fx1] = shown
        return g

    s = sc.build_still(grade=fitting_grade, fixed=flame_entries())
    lin, masks, pal, region, sets, dith = (s[k] for k in ("lin", "masks", "palette", "region", "sets", "dither"))
    dith_sets = sets
    pal = pal.copy()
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
    lin = tree_side_light(lin, masks["foliage"])
    idx = dith.apply(lin, region, sets, thresh)
    idx = no_black_off_glass(idx, masks["glass"])
    idx = flat_window(idx, masks["glass"])
    idx = despeckle(idx, pal, np.isin(region, [1, 4]))        # far room, chair and needles
    idx = soft_wall(idx, lin, dith, sets, thresh)
    idx = candle_halos(idx, thresh)
    idx, wax = shade_wax(idx)                                 # the candle bodies' cylindrical form
    idx = candle_pools(idx, wax, thresh)
    keep_out = np.zeros(idx.shape, bool)                       # fire texture and candle patches: drawn later
    keep_out[fy0:fy1, fx0 & ~1:(fx1 + 1) & ~1] = True
    for cx, cy in CANDLE_CENTRES:
        keep_out[cy + CANDLE_RECT[1]:cy + CANDLE_RECT[3], (cx + CANDLE_RECT[0]) & ~1:((cx + CANDLE_RECT[0]) & ~1) + CANDLE_RECT[2] - CANDLE_RECT[0]] = True
    idx = soften_glow(idx, np.isin(region, [r for r, e in sets.items() if sc.GLOW in e]) & ~keep_out, thresh)
    idx = lone_glow(idx, ~keep_out)

    # fire: the back wall stays the same in every frame (upic_fire steady_wall)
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
    trimmed = trim_fire_columns(fire_idx, FIRE_BYTES_MAX)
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
    room_levels = smooth_levels(emission, lo, hi)
    recs = []
    for t in range(n_frames):
        rec = bytearray(8)                  # header, completed below with REU pages
        rec[0] = levels[t]
        rec[7] = room_levels[t]
        for col, y, n in columns:
            k = col - (bx0 >> 1)
            seg = fire_idx[t, y - fy0:y - fy0 + n, 2 * k:2 * k + 2]
            rec += bytes(seg[:, 0] | (seg[:, 1] << 4))
        recs.append(bytes(rec))
    stride_pages = (max(map(len, recs)) + 255) // 256
    assert stride_pages <= fire_frame_bound()
    pages, fire_end_page = fire_pages(n_frames, stride_pages)
    starts = [pages[k * uf.SEGMENT] >> 8 for k in range(n_frames // uf.SEGMENT)]
    assert len(set(starts)) == len(starts) and 0xFF not in starts, "seg_avoid compares start page high bytes"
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
    candle_rects, candle_blob, candle_all, candle_moving = [], bytearray(), [], []
    for c, centre in enumerate(CANDLE_CENTRES):
        cx, cy = centre
        x0 = (cx + CANDLE_RECT[0]) & ~1
        x1 = x0 + (CANDLE_RECT[2] - CANDLE_RECT[0])
        y0, y1 = cy + CANDLE_RECT[1], cy + CANDLE_RECT[3]
        rect = (x0, y0, x1, y1)
        px0, py0, px1, py1 = sc.CANDLE_PATCHES[c]                # the flame entries' region (upic_scene)
        assert rect[0] <= px0 and rect[1] <= py0 and px1 <= rect[2] and py1 <= rect[3]
        mask = candle_mask(y1 - y0, x1 - x0, cx - x0, cy + 5 - y0)
        # the painted flame is removed from the still's patch: inside the mask the wall's halo tones
        base = idx[y0:y1, x0:x1].copy()
        flame_px = np.isin(base, sc.FIRE) & (mask > 0)
        for yy_, xx_ in zip(*np.nonzero(flame_px)):
            win = base[max(0, yy_ - 2):yy_ + 3, max(0, xx_ - 2):xx_ + 3].ravel()
            win = win[~np.isin(win, sc.FIRE)]
            base[yy_, xx_] = np.bincount(win).argmax() if len(win) else sc.LIGHT
        idx[y0:y1, x0:x1] = base
        frames = candle_frames(base, mask, centre, c)
        moving = mask > 0
        candle_moving.append(moving)
        candle_rects.append(rect)
        candle_all.append(np.stack(frames))
        x0, y0, x1, y1 = rect
        idx[y0:y1, x0:x1] = frames[CANDLE_REST]
    # fix C: the engine copies only the rows in which some image differs from the still, so all three candles fit
    # in one frame (tests/test_frame_budget.py); the same rows for every candle
    moved = np.zeros(candle_all[0].shape[1:], bool)
    for frames, rect in zip(candle_all, candle_rects):
        x0, y0, x1, y1 = rect
        moved |= (frames != idx[y0:y1, x0:x1]).any(0)
    r0, r1 = np.nonzero(moved.any(1))[0][[0, -1]]
    c0, c1 = np.nonzero(moved.any(0))[0][[0, -1]]
    c0, c1 = c0 & ~1, c1 | 1                                  # whole byte columns
    for k, (x0, y0, x1, y1) in enumerate(candle_rects):
        candle_rects[k] = (x0 + int(c0), y0 + int(r0), x0 + int(c1) + 1, y0 + int(r1) + 1)
        candle_all[k] = candle_all[k][:, r0:r1 + 1, c0:c1 + 1]
        candle_moving[k] = candle_moving[k][r0:r1 + 1, c0:c1 + 1]
        for fr in candle_all[k]:
            data = pack_columns(fr)
            assert len(data) <= CANDLE_STRIDE
            candle_blob += pk.padded(data, CANDLE_STRIDE)

    # firelight glints on the three round baubles: a few pixels on the side facing the
    # fire, in palette entries 8-9, which follow the fire level like the hearth glow
    # each bauble mirrors the fire as a small bright point with a warm edge (entries 8-11 follow the fire)
    for bx, by in BAUBLES:
        for dx, dy, entry in BAUBLE_GLINT:
            idx[by + dy, bx + dx] = entry

    # entry 7 is the firelight on the room and follows the fire level; a stray pixel of it away from the
    # fire (outside the regions that may use it) takes the most common other colour of its 3x3 neighbourhood
    lit = np.isin(region, [r for r, entries in sets.items() if sc.GLOW in entries])
    for wx0, wy0, wx1, wy1 in wax:                             # the lit side of the candle wax is firelight too
        lit[wy0 - 2:wy1 + 1, wx0:wx1] = True
    for y, x in zip(*np.nonzero(idx == sc.GLOW)):
        if not lit[y, x]:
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

    idx = lone_glow(idx, ~keep_out)
    for rect, frames, moving in zip(candle_rects, candle_all, candle_moving):
        x0, y0, x1, y1 = rect
        assert (frames[:, ~moving] == idx[y0:y1, x0:x1][~moving]).all(), "a candle frame differs from the still"

    # lamps
    # LEDs: single pixels on a two-channel string (led_string); at phase 0 channel A shows its first colour
    # and channel B is dark, so every LED of another colour starts in the off colour
    leds = led_string(place_leds(lin, masks, lights, np.random.default_rng(11)))
    assert len(leds) <= 56, "the LED tables hold 56 LEDs"
    for y, x, ch, colour in leds:                    # an LED is the two pixels of its byte (1.0.2 round 2)
        idx[y, x & ~1:(x | 1) + 1] = sc.LAMPS[ch] if colour == led_channel(0, ch)[1] else LED_OFF
    lamps = [(y, x) for y, x, _, _ in leds]
    lamp_pixels = [(y, xx) for y, x in lamps for xx in (x & ~1, x | 1)]

    # palettes
    fire_t, lamp_t, out_t, dim, room_t = palette_tables(pal)
    base = pal.copy()
    base[[sc.GLOW] + sc.FIRE] = fire_t[levels[fire_start]]
    base[ROOM_ENTRIES] = room_t[room_levels[fire_start]]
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
    # the room's firelight tones (entries 4-7) by smoothed level, at the end of the data area
    room_offset = ROOM_TABLE - pk.ART_BASE - pk.DATA_OFFSET
    assert len(data) <= room_offset and room_offset + LEVELS * 16 == pk.FIRE_OFFSET - pk.DATA_OFFSET
    data = pk.padded(data, room_offset)
    for lv in range(LEVELS):
        data += pk.padded(palette_bytes(room_t[lv]), 16)
    low = bytearray(pk.padded(base_rgb, 0x400))
    # the snow's tables: sine, music mood, flake ranks, draw modes (art/snow_model.py, art/snow_weather.py)
    for offset, table in snow_model.low_tables(SNOW_MOOD.read_bytes()).items():
        low[offset:offset + len(table)] = table
    burn = burn_table()
    low[0x380:0x380 + BURN_STEPS] = bytes(burn)
    for offset, table in candle_model.low_tables().items():          # fix C: candle tables and start state
        assert not any(low[offset:offset + len(table)])
        low[offset:offset + len(table)] = table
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
    bases = [candle_base + k * CANDLE_FRAMES * CANDLE_STRIDE for k in range(len(CANDLE_CENTRES))]
    rows.append("cd_base_mid:   .byte " + ",".join(f"${(b >> 8) & 0xFF:02x}" for b in bases))
    rows.append("cd_base_bank:  .byte " + ",".join(f"${b >> 16:02x}" for b in bases))
    rows.append(f"glint_colour = {sc.FIRE[3]}")
    rows.append(f"burn_span = {BURN_SPAN}")
    rows.append(f"room_table_mid = ${(ROOM_TABLE >> 8) & 0xFF:02x}")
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
    rows.append(f"led_off = {LED_OFF}")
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
                candle_rects=candle_rects, wax_bodies=wax, lamps=lamp_pixels, lamp_bulbs=[list(p) for p in lamps], firebox=[bx0, fy0, bx1, fy1],
                base_palette=graded_rgb8(base).tolist(), palette=graded_rgb8(pal).tolist(),
                fire_palette=[graded_rgb8(fire_t[lv]).tolist() for lv in range(LEVELS)],
                room_levels=room_levels.tolist(), room_entries=ROOM_ENTRIES,
                room_palette=[graded_rgb8(room_t[lv]).tolist() for lv in range(LEVELS)],
                lamp_palette=[graded_rgb8(lamp_t[p]).tolist() for p in range(LED_PHASES)],
                outdoor_palette=[graded_rgb8(out_t[q]).tolist() for q in range(256)],
                fire_burn=burn, fire_burn_span=BURN_SPAN,
                window=sc.WINDOW, dim=graded_rgb8(dim).tolist(), led_off=LED_OFF)
    (out_dir / "scene.json").write_text(json.dumps(meta) + "\n")
    sc.save_preview(idx, grade(base), out_dir / "scene-still-x4.png")
    metrics = sc.display_metrics(idx, base, lin)
    (out_dir / "scene-metrics.json").write_text(json.dumps(metrics, indent=1) + "\n")
    print(json.dumps(dict(info=info, columns=len(columns), fire_bytes=fire_bytes, fire_rows_trimmed=trimmed,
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
