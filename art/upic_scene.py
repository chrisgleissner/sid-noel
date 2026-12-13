#!/usr/bin/env python3
"""Photographic 384x256 uPic conversion of Candidate C.

Pipeline: centre crop to 3:2 in linear light, Lanczos to 384x256, region masks,
constrained weighted k-means in OKLab (entries reserved for palette animation),
then a fixed blue-noise pair dither: each pixel picks the best pair of allowed
palette entries and mixing ratio in linear light (with a contrast penalty), and
a 64x64 void-and-cluster threshold chooses between them. The threshold is fixed
in screen space, so a pixel only changes where its target colour changes.
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "art/source/candidate-c.png"
OUT = ROOT / "art/out/upic"
W, H = 384, 256

# Palette roles (indices are fixed; the engine animates them).
BLACK = 0
ROOM = [1, 2, 3, 4, 5, 6]        # static room tones (needle green and chair grey among them)
GREY = 3                         # the moonlit chair grey, also the snow haze (fixed, not refined)
GREY_SRGB = (39, 45, 62)
LAMP_OFF = 4                     # an unlit bulb: dark amber, so a lamp fades to warm dark, not to a blue hole
DARKS = [1, 2, 4]                # shadow, dark and mid tones of wood and stone
NEEDLES = 5                      # the tree's lit needles: evergreen
LIGHT = 6                        # light neutral: fabrics, candle wax, lit stone
GLOW_MAX_CHROMA = 0.15           # the firelight entry: warm orange reflected light, on the rug and the candle
                                 # wax (0.13 until the 1.0.2 scene fixes)
GLOW = 7                         # firelight on the room
FIRE = [8, 9, 10, 11]            # deep red, orange, yellow, white-hot
LAMPS = [12, 13]                 # tree lamps, faded in antiphase
OUTDOOR = [14, 15]               # night sky, snow light
ROOM_SET = [BLACK] + ROOM + [GLOW]

# Rectangles in picture pixels (x0, y0, x1, y1), right/bottom exclusive.
FIREBOX = (112, 97, 277, 177)   # inner opening; the hearth lip starts at row 177
WINDOW = (318, 12, 384, 160)
TREE = (0, 4, 96, 176)
CANDLES = [(129, 34, 139, 54), (190, 33, 199, 53), (251, 36, 260, 56)]
# the candle flame images the engine swaps in (art/upic_build.py candle_frames): only these pixels flicker
# with the candle, so only they may use the flame entries
CANDLE_PATCHES = [(128, 32, 136, 51), (190, 31, 198, 50), (250, 34, 258, 53)]
MANTEL = (76, 68, 308, 98)
CHAIRS = [(0, 140, 56, 232), (332, 140, 384, 236)]
STONE = [(80, 95, 112, 182), (277, 95, 305, 182), (80, 178, 315, 206)]
THROW = (0, 160, 52, 240)        # the green throw on the left chair
BAUBLES = [(57, 65), (52, 109), (49, 143)]      # round tree ornaments (centre x, y)
STARS = [(34, 85), (69, 133)]                   # straw stars (centre x, y)
CUSHION = (350, 130, 384, 185)   # the green cushion on the right chair


# ---------------------------------------------------------------- colour

def srgb_to_linear(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660]])


def oklab(lin):
    lms = np.cbrt(np.maximum(lin @ _M1.T, 0))
    return lms @ _M2.T


def oklab_to_linear(lab):
    lms = lab @ np.linalg.inv(_M2).T
    return (lms ** 3) @ np.linalg.inv(_M1).T


# ---------------------------------------------------------------- source

def load_source():
    a = np.asarray(Image.open(SOURCE).convert("RGB")).astype(np.float32) / 255
    lin = srgb_to_linear(a)
    h, w = lin.shape[:2]
    cw = int(round(h * 1.5))
    x0 = (w - cw) // 2
    crop = lin[:, x0:x0 + cw]
    ch = [np.asarray(Image.fromarray(np.ascontiguousarray(crop[:, :, i])).resize((W, H), Image.LANCZOS))
          for i in range(3)]
    return np.clip(np.stack(ch, -1), 0, 1).astype(np.float64)


def rect_mask(r):
    m = np.zeros((H, W), bool)
    m[r[1]:r[3], r[0]:r[2]] = True
    return m


def scene_masks(lin):
    lab = oklab(lin)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    hue_blue = (b < -0.02) & (b < a)
    win = rect_mask(WINDOW)
    glass = win & (hue_blue | (L > 0.75)) & ~(L < 0.12)
    glass = ndimage.binary_opening(glass, iterations=1)
    glass = ndimage.binary_closing(glass, iterations=2) & win
    # The top rail has a cool-lit bevel that looks like glass. Where a column shows two
    # glass runs at the top (bevel, wood, glass), fit the glass's top edge and cut every
    # glass pixel above that line, so the whole rail stays wood.
    yy, xx = np.mgrid[0:H, 0:W]
    pts = []
    for x in range(WINDOW[0], WINDOW[2]):
        col = glass[WINDOW[1]:WINDOW[1] + 40, x]
        runs = np.flatnonzero(np.diff(np.r_[0, col.astype(int)]) == 1)
        if len(runs) >= 2:
            pts.append((x, WINDOW[1] + runs[1]))
    if len(pts) >= 4:
        px, py = np.array(pts, float).T
        slope, icpt = np.polyfit(px, py, 1)
        glass &= ~(yy < icpt + slope * xx + 0.5)
    # the right chair cuts the lower-right corner of the window
    glass &= ~((yy > 140) & (xx > 358) & ~hue_blue)
    fire = rect_mask(FIREBOX)
    flames = fire & (L > 0.55) & (a > 0.02)
    tree = rect_mask(TREE)
    lamps = tree & (L > 0.62) & (b > 0.06)
    lamps = lamps & (ndimage.maximum_filter(L, 3) == L) | (tree & (L > 0.78))
    candles = np.zeros((H, W), bool)
    for r in CANDLES:
        candles |= rect_mask(r) & (L > 0.8)
    # distance from the fire mouth, for strong firelight
    cx, cy = (FIREBOX[0] + FIREBOX[2]) / 2, FIREBOX[3] - 10
    dist = np.hypot((xx - cx) / 1.3, yy - cy)
    near = (dist < 120) & ~win
    # green fabrics outside the tree box (the throw on the left chair, the cushion on the right one)
    hue = np.degrees(np.arctan2(b, a))
    fabric = rect_mask(THROW) | rect_mask(CUSHION)
    green = fabric & (hue > 90) & (hue < 220) & (np.hypot(a, b) > 0.008)
    green = ndimage.binary_closing(green, iterations=2) & fabric
    # the foliage inside the tree box (the box also holds wall and a rafter, which must not turn green)
    # The tree's whole silhouette, the dark shade between the boughs included: the needles (green hue) closed
    # and filled, so the inner shade is drawn from the tree's tones and does not turn into the wall behind.
    foliage = tree & (hue > 85) & (hue < 220) & (np.hypot(a, b) > 0.008) & (L > 0.06)
    foliage = ndimage.binary_fill_holes(ndimage.binary_closing(ndimage.binary_opening(foliage), iterations=2))
    lab, n = ndimage.label(foliage)
    sizes = ndimage.sum(foliage, lab, range(1, n + 1))
    foliage = np.isin(lab, 1 + np.flatnonzero(sizes >= 40)) & tree     # no stray specks of the wall
    foliage &= ~(rect_mask(THROW) | rect_mask(CHAIRS[0]))         # the green throw is not needles
    ornaments = np.zeros((H, W), bool)
    for ox, oy in BAUBLES + STARS:
        ornaments |= np.hypot(xx - ox, yy - oy) <= 5.5
    foliage &= ~ornaments
    return dict(glass=glass, window=win, firebox=fire, flames=flames, tree=tree, lamps=lamps,
                candles=candles, near=near, dist=dist, green=green, foliage=foliage)


# ---------------------------------------------------------------- blue noise

def blue_noise(n=64, sigma=1.5, seed=7):
    path = OUT / f"bluenoise{n}.npy"
    if path.exists():
        return np.load(path)
    rng = np.random.default_rng(seed)
    d = np.minimum(np.arange(n), n - np.arange(n))
    k = np.exp(-(d[:, None] ** 2 + d[None, :] ** 2) / (2 * sigma ** 2))

    def energy(pattern):
        return np.real(np.fft.ifft2(np.fft.fft2(pattern) * np.fft.fft2(k)))

    pat = np.zeros((n, n), bool)
    pat.flat[rng.choice(n * n, n * n // 10, replace=False)] = True
    while True:
        e = energy(pat)
        cl = np.argmax(np.where(pat, e, -np.inf))
        pat.flat[cl] = False
        e = energy(pat)
        vd = np.argmin(np.where(pat, np.inf, e))
        if vd == cl:
            pat.flat[cl] = True
            break
        pat.flat[vd] = True
    rank = np.zeros(n * n, int)
    ones = int(pat.sum())
    p = pat.copy()
    e = energy(p)
    for r in range(ones - 1, -1, -1):
        cl = np.argmax(np.where(p, e, -np.inf))
        p.flat[cl] = False
        e -= np.roll(np.roll(k, cl // n, 0), cl % n, 1)
        rank[cl] = r
    p = pat.copy()
    e = energy(p)
    for r in range(ones, n * n):
        vd = np.argmin(np.where(p, np.inf, e))
        p.flat[vd] = True
        e += np.roll(np.roll(k, vd // n, 0), vd % n, 1)
        rank[vd] = r
    bn = ((rank.reshape(n, n) + 0.5) / (n * n)).astype(np.float32)
    OUT.mkdir(parents=True, exist_ok=True)
    np.save(path, bn)
    return bn


def threshold_map():
    bn = blue_noise()
    return np.tile(bn, (H // 64 + 1, W // 64 + 1))[:H, :W]


# ---------------------------------------------------------------- palette

def kmeans(lab, weights, k, init, iters=40, fixed=()):
    c = np.array(init, dtype=np.float64)
    for _ in range(iters):
        d = ((lab[:, None, :] - c[None]) ** 2).sum(-1)
        lbl = d.argmin(1)
        for j in range(k):
            if j in fixed:
                continue
            m = lbl == j
            if m.any():
                c[j] = (lab[m] * weights[m, None]).sum(0) / weights[m].sum()
    return c


def extremes(lab, weights, k, lo, hi):
    """Spread initial centres along lightness quantiles."""
    order = np.argsort(lab[:, 0])
    cw = np.cumsum(weights[order]) / weights.sum()
    picks = [order[np.searchsorted(cw, q)] for q in np.linspace(lo, hi, k)]
    return lab[picks]


def candle_bodies():
    """The wax of the three candles, below the flames (CANDLES), as a flat mask."""
    m = np.zeros((H, W), bool)
    for r in CANDLES:
        m[r[3] - 2:r[3] + 16, r[0] - 4:r[2] + 4] = True
    return m.reshape(-1)


def fit_palette(lin, masks):
    lab = oklab(lin).reshape(-1, 3)
    pal = np.zeros((16, 3))
    m = {k: v.reshape(-1) for k, v in masks.items() if isinstance(v, np.ndarray) and v.dtype == bool}
    room = ~(m["glass"] | m["flames"] | m["lamps"] | m["candles"])
    w = np.ones(H * W)
    w[m["firebox"]] *= 2.0
    w[m["window"]] *= 1.5
    chairs = np.zeros(H * W, bool)
    for r in CHAIRS:
        chairs |= rect_mask(r).reshape(-1)
    for r in STONE:
        w[rect_mask(r).reshape(-1)] *= 2.0
    w[m["tree"]] *= 2.5
    w[chairs] *= 3.0
    # One entry per material role, so that unrelated materials do not share a colour: the needles (5),
    # the light neutral of the fabrics, the wax and lit stone (6), the firelight on surfaces near the
    # fire (7), and three dark tones of wood, stone and shadow (1, 2, 4) from k-means over the rest.
    pal[BLACK] = oklab(np.array([0.0012, 0.0010, 0.0009]))
    # entry 3 is always the chair grey: the snow draws its haze and flake tails with it (effects.s)
    pal[GREY] = oklab(srgb_to_linear(np.array(GREY_SRGB) / 255.0))
    hue = np.degrees(np.arctan2(lab[:, 2], lab[:, 1]))
    needles = m["tree"] & room & (hue > 100) & (hue < 200) & (lab[:, 0] > 0.15)
    tp = lab[needles]
    # a dark needle green (the needles' 40-80 % lightness band): the body of the tree is this green, the deepest
    # gaps mix it with black and the lit boughs and tips mix it with the warm mid tone, so the boughs layer in
    # depth; a lighter green would leave the shade as black dither around a flat green
    band = (tp[:, 0] >= np.quantile(tp[:, 0], 0.4)) & (tp[:, 0] <= np.quantile(tp[:, 0], 0.8))
    pal[NEEDLES] = (tp[band].mean(0) if len(tp) > 20
                    else np.array([0.40, -0.05, 0.035]))
    chair_px = lab[chairs & room & ~m["green"]]
    wax_px = lab[candle_bodies() & room]
    pal[LIGHT] = np.vstack([chair_px[chair_px[:, 0] >= np.quantile(chair_px[:, 0], 0.8)],
                            wax_px[wax_px[:, 0] >= np.quantile(wax_px[:, 0], 0.5)]]).mean(0)
    near = m["near"] & room & ~m["firebox"] & ~m["tree"]
    np_ = lab[near]
    warm = np_[:, 1] + np_[:, 2]
    pick = (np_[:, 0] >= np.quantile(np_[:, 0], 0.85)) & (warm >= np.quantile(warm, 0.7))
    glow = np_[pick].mean(0)
    glow[1:] *= min(1.0, GLOW_MAX_CHROMA / max(np.hypot(*glow[1:]), 1e-6))
    pal[GLOW] = glow
    dark = room & ~needles & ~m["firebox"] & (lab[:, 0] < 0.45)
    rl, rw = lab[dark], w[dark]
    c = kmeans(rl, rw, 3, extremes(rl, rw, 3, 0.15, 0.9))
    for slot, i in zip(DARKS, np.argsort(c[:, 0])):
        pal[slot] = c[i]
    fl = lab[m["flames"]]
    cf = kmeans(fl, np.ones(len(fl)), 4, extremes(fl, np.ones(len(fl)), 4, 0.03, 0.995))
    pal[FIRE] = cf[np.argsort(cf[:, 0])]
    lp = lab[m["lamps"]]
    lamp = lp[lp[:, 0] >= np.quantile(lp[:, 0], 0.5)].mean(0) if len(lp) else oklab(np.array([1, .6, .25]))
    pal[LAMPS[0]] = lamp
    pal[LAMPS[1]] = lamp * np.array([0.8, 1.0, 1.0])
    gl = lab[m["glass"]]
    co = kmeans(gl, np.ones(len(gl)), 2, extremes(gl, np.ones(len(gl)), 2, 0.05, 0.99))
    pal[OUTDOOR] = co[np.argsort(co[:, 0])]
    return np.clip(oklab_to_linear(pal), 0, 1)


def pair_error(pal_lin, t_lin, t_lab, allowed, contrast):
    """Per-sample minimum pair-mix error. allowed: (n, 16) bool."""
    pal_lab = oklab(pal_lin)
    best = np.full(len(t_lin), np.inf)
    for i in range(16):
        for j in range(i, 16):
            ok = allowed[:, i] & allowed[:, j]
            if not ok.any():
                continue
            ci, cj = pal_lin[i], pal_lin[j]
            diff = ci - cj
            dd = diff @ diff
            tl = t_lin[ok]
            alpha = np.clip(((tl - cj) @ diff) / dd, 0, 1) if dd > 0 else np.ones(len(tl))
            mix = alpha[:, None] * ci + (1 - alpha[:, None]) * cj
            err = ((oklab(mix) - t_lab[ok]) ** 2).sum(1)
            err += contrast * alpha * (1 - alpha) * ((pal_lab[i] - pal_lab[j]) ** 2).sum()
            cur = best[ok]
            best[ok] = np.minimum(cur, err)
    return best


def refine_palette(pal, lin, region, sets, weight_map, entries, contrast, rounds=6, samples=9000, seed=3):
    rng = np.random.default_rng(seed)
    wflat = weight_map.reshape(-1)
    pick = rng.choice(H * W, samples, replace=False, p=wflat / wflat.sum())
    t_lin = lin.reshape(-1, 3)[pick]
    t_lab = oklab(t_lin)
    allowed = np.zeros((samples, 16), bool)
    reg = region.reshape(-1)[pick]
    for rid, ent in sets.items():
        allowed[np.ix_(reg == rid, ent)] = True
    lab = oklab(pal)
    cost = pair_error(pal, t_lin, t_lab, allowed, contrast).mean()
    step = 0.03
    for _ in range(rounds):
        for e in entries:
            for axis in range(3):
                for sign in (1, -1):
                    for _try in range(4):
                        cand = lab.copy()
                        cand[e, axis] += sign * step * (1 if axis == 0 else 0.6)
                        cpal = np.clip(oklab_to_linear(cand), 0, 1)
                        c = pair_error(cpal, t_lin, t_lab, allowed, contrast).mean()
                        if c < cost:
                            cost, lab = c, oklab(cpal)
                        else:
                            break
        step *= 0.6
    return np.clip(oklab_to_linear(lab), 0, 1), float(cost)


# ---------------------------------------------------------------- dither

def allowed_sets(masks):
    """Region id per pixel and the palette entries each region may use."""
    # The flame entries (8-11) stay in the flames: the room around the fire is lit through the firelight
    # entry (7) alone, which is a lit surface colour, not a flame colour. Far from the fire nothing
    # follows the fire level.
    # The needle green (5) is only for the needles. The green throw and cushion are drawn from the room
    # tones (their own green would need an entry the palette does not have), so no fabric shares it.
    # The fixed cool grey (3) is the snow's haze; the room is lit by the fire alone, so it has no cool tone.
    plain = [e for e in ROOM_SET if e not in (NEEDLES, GREY)]
    sets = {
        0: plain,                                  # room near the fire: static tones and the firelight
        1: [e for e in plain if e != GLOW],        # far room
        2: [BLACK] + list(OUTDOOR),                # window glass: blue hour, fir silhouettes
        # firebox (fire frames replace it): no green, no light neutral and no firelight, so the flames
        # are mixed from flame colours only and do not turn peach
        3: [e for e in ROOM_SET if e not in (NEEDLES, LIGHT, GLOW, GREY)] + FIRE,
        # needles (lamps are drawn by the effect): no dark brown and no light neutral, so the shade between
        # the boughs is needle green mixed with black (deep green, not the brown wall) and the needles do
        # not turn sage grey; the warm mid tone lights the tips on the fire side
        4: [BLACK, 1, LAMP_OFF, NEEDLES],
        # the candle flame patches: no firelight entry, which follows the fire, not the candle
        5: [e for e in ROOM_SET if e not in (GREY, GLOW)] + FIRE,
    }
    region = np.ones((H, W), np.int8)
    region[masks["near"]] = 0
    region[candle_bodies().reshape(H, W)] = 1                        # wax: the same static tones on every candle
    r = CHAIRS[0]
    region[r[1]:r[3], r[0]:r[2]] = 1        # left chair, far from the fire: no flickering firelight entry
    region[masks["foliage"]] = 4
    region[masks["glass"]] = 2
    region[masks["firebox"]] = 3
    for x0, y0, x1, y1 in CANDLE_PATCHES:
        region[y0:y1, x0:x1] = 5
    return region, sets


class PairDither:
    """Best pair + ratio per target colour, via a 64^3 sRGB lookup table per region."""

    def __init__(self, palette_lin, contrast=0.9, n=64, room_contrast=None):
        self.pal = np.asarray(palette_lin, float)
        self.lab = oklab(self.pal)
        self.contrast = contrast
        self.room_contrast = contrast if room_contrast is None else room_contrast
        self.n = n
        self.tables = {}

    def table(self, entries):
        contrast = self.contrast
        if set(entries) <= set(OUTDOOR) | {BLACK}:
            contrast = 0.12                         # the window keeps its texture
        elif not set(FIRE) <= set(entries):
            # the static room: a finer mix keeps soft light (candle halos, falloff) from posterising;
            # the fire sets keep the higher contrast, so their dither does not boil as the fire level moves
            contrast = self.room_contrast
        key = tuple(sorted(entries))
        if key in self.tables:
            return self.tables[key]
        n = self.n
        g = linear_to_srgb(np.zeros(1))  # noqa: F841 (keeps numpy warm)
        axis = (np.arange(n) + 0.5) / n
        rgb = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), -1).reshape(-1, 3)
        t_lin = srgb_to_linear(rgb)
        t_lab = oklab(t_lin)
        e = list(key)
        best = np.full(len(t_lin), np.inf)
        bi = np.zeros(len(t_lin), np.int8)
        bj = np.zeros(len(t_lin), np.int8)
        ba = np.ones(len(t_lin), np.float32)
        for x in range(len(e)):
            for y in range(x, len(e)):
                ci, cj = self.pal[e[x]], self.pal[e[y]]
                diff = ci - cj
                dd = diff @ diff
                if dd > 0:
                    alpha = np.clip(((t_lin - cj) @ diff) / dd, 0, 1)
                else:
                    alpha = np.ones(len(t_lin))
                mix = alpha[:, None] * ci + (1 - alpha[:, None]) * cj
                err = ((oklab(mix) - t_lab) ** 2).sum(1)
                dl = ((self.lab[e[x]] - self.lab[e[y]]) ** 2).sum()
                err += contrast * alpha * (1 - alpha) * dl
                better = err < best
                best[better] = err[better]
                bi[better], bj[better], ba[better] = e[x], e[y], alpha[better]
        tab = (bi.reshape(n, n, n), bj.reshape(n, n, n), ba.reshape(n, n, n))
        self.tables[key] = tab
        return tab

    def apply(self, lin, region, sets, thresh):
        srgb = linear_to_srgb(lin)
        q = np.clip((srgb * self.n).astype(int), 0, self.n - 1)
        out = np.zeros(lin.shape[:2], np.uint8)
        for rid, entries in sets.items():
            m = region == rid
            if not m.any():
                continue
            bi, bj, ba = self.table(entries)
            qi = q[m]
            i = bi[qi[:, 0], qi[:, 1], qi[:, 2]]
            j = bj[qi[:, 0], qi[:, 1], qi[:, 2]]
            a = ba[qi[:, 0], qi[:, 1], qi[:, 2]]
            out[m] = np.where(thresh[m] < a, i, j)
        return out


# ---------------------------------------------------------------- metrics

def display_metrics(indices, palette_lin, target_lin, sigma=0.8):
    shown = palette_lin[indices]
    blur = lambda img: np.stack([ndimage.gaussian_filter(img[..., c], sigma) for c in range(3)], -1)
    a, b = oklab(blur(shown)), oklab(blur(target_lin))
    de = np.sqrt(((a - b) ** 2).sum(-1))
    la, lb = a[..., 0], b[..., 0]
    return dict(delta_e_mean=float(de.mean()), delta_e_p95=float(np.quantile(de, 0.95)),
                ssim=float(ssim(la, lb)), sigma=sigma)


def ssim(x, y, sigma=1.5):
    c1, c2 = 0.01 ** 2, 0.03 ** 2
    f = lambda z: ndimage.gaussian_filter(z, sigma)
    mx, my = f(x), f(y)
    vx, vy, cxy = f(x * x) - mx * mx, f(y * y) - my * my, f(x * y) - mx * my
    s = ((2 * mx * my + c1) * (2 * cxy + c2)) / ((mx * mx + my * my + c1) * (vx + vy + c2))
    return s.mean()


def to_rgb8(palette_lin):
    return np.clip(linear_to_srgb(palette_lin) * 255 + 0.5, 0, 255).astype(np.uint8)


def save_preview(indices, palette_lin, path, scale=4):
    rgb = to_rgb8(palette_lin)[indices]
    Image.fromarray(rgb).resize((W * scale, H * scale), Image.NEAREST).save(path)


ROOM_CONTRAST = 0.75


def build_still(contrast=0.9, grade=None, fixed=None, room_contrast=ROOM_CONTRAST):
    """fixed: optional {entry: linear RGB} set after the fit and kept out of the refinement."""
    lin = load_source()
    if grade is not None:
        lin = grade(lin)
    masks = scene_masks(lin)
    pal = fit_palette(lin, masks)
    fixed = fixed or {}
    for e, c in fixed.items():
        pal[e] = c
    region, sets = allowed_sets(masks)
    wmap = np.ones((H, W))
    for key, f in (("tree", 2.5), ("window", 1.5)):
        wmap[masks[key]] *= f
    for r in CHAIRS + CANDLES:
        wmap[r[1]:r[3], r[0]:r[2]] *= 3.0
    wmap[candle_bodies().reshape(H, W)] *= 3.0
    # the material colours (needles, light colour, firelight) keep their fitted colour: the refinement would trade
    # them for tones of the warm-lit wood, which covers far more pixels
    free = [r for r in ROOM[2:] + [GLOW] + ROOM[:2] + FIRE + OUTDOOR
            if r not in (GREY, NEEDLES, LIGHT, GLOW) and r not in fixed]
    # The darks are fitted with the tree shade allowed the dark brown, as before the tree drew its shade from
    # needle green and black only: the room keeps its dark tones, and the fire frames above the flames do not
    # start to flicker between two darks that a darker fit puts on either side of the back wall's tone.
    fit_sets = dict(sets)
    fit_sets[4] = sorted(set(sets[4]) | {DARKS[0]})
    pal, cost = refine_palette(pal, lin, region, fit_sets, wmap, free, contrast)
    dith = PairDither(pal, contrast, room_contrast=room_contrast)
    idx = dith.apply(lin, region, sets, threshold_map())
    return dict(lin=lin, masks=masks, palette=pal, region=region, sets=sets, dither=dith, indices=idx)


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contrast", type=float, default=0.9)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    s = build_still(args.contrast)
    metrics = display_metrics(s["indices"], s["palette"], s["lin"])
    np.save(args.out / "still.indices.npy", s["indices"])
    np.save(args.out / "palette.npy", s["palette"])
    save_preview(s["indices"], s["palette"], args.out / "still-x4.png")
    Image.fromarray(to_rgb8(s["lin"])).resize((W * 4, H * 4), Image.LANCZOS).save(args.out / "source-x4.png")
    metrics["palette"] = to_rgb8(s["palette"]).tolist()
    metrics["usage"] = np.bincount(s["indices"].ravel(), minlength=16).tolist()
    (args.out / "still-metrics.json").write_text(json.dumps(metrics, indent=1) + "\n")
    print(json.dumps({k: v for k, v in metrics.items() if k != "palette"}))


if __name__ == "__main__":
    main()
