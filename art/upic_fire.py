#!/usr/bin/env python3
"""Fire video texture for the uPic scene.

The painted firebox is animated by a time-periodic, upward-advected turbulence:
each frame warps the flame layer (displacement grows with height above the logs),
modulates its emission so tongues lengthen, break and detach, and leaves the logs
and the back wall in place. All noise fields come from 3D FFT synthesis, so frame
N-1 continues seamlessly into frame 0. Jump links between similar frames let the
player wander through the sequence without a fixed loop.
"""

from pathlib import Path

import numpy as np
from scipy import ndimage

import upic_scene as sc

N_FRAMES = 1024
PERIOD_Y = 128
SEGMENT = 128                    # frames per segment
KEYS = 4                         # keyframe states; each has two outgoing segments


def segment_ends(seg):
    """Segment 2k+j runs from keyframe k to keyframe (k+1+j) mod KEYS."""
    a = seg // 2
    return a, (a + 1 + seg % 2) % KEYS


def successors(seg):
    """The two segments that may follow `seg` (both start at its end keyframe)."""
    b = segment_ends(seg)[1]
    return 2 * b, 2 * b + 1


def bridge(g, keys):
    """Pin each segment of g to its start and end keyframe states (smooth Brownian-bridge
    style correction), so any successor continues without a jump."""
    n = len(g)
    out = np.empty_like(g)
    u = np.arange(SEGMENT) / SEGMENT
    s = (u * u * (3 - 2 * u)).astype(np.float32)
    for seg in range(n // SEGMENT):
        a, b = segment_ends(seg)
        t0 = seg * SEGMENT
        ka, kb = keys[a * 128], keys[b * 128]
        start, end = g[t0], g[(t0 + SEGMENT) % n]
        sh = (-1,) + (1,) * (g.ndim - 1)
        out[t0:t0 + SEGMENT] = (g[t0:t0 + SEGMENT] - (1 - s).reshape(sh) * (start - ka)[None]
                                - s.reshape(sh) * (end - kb)[None])
    return out


def periodic_noise(shape, scale, seed, power=2.0):
    """Smooth periodic noise (T, Y, X) with a power-law spectrum, unit std."""
    rng = np.random.default_rng(seed)
    t, y, x = shape
    ft = np.fft.fftfreq(t)[:, None, None] * scale[0]
    fy = np.fft.fftfreq(y)[None, :, None] * scale[1]
    fx = np.fft.rfftfreq(x)[None, None, :] * scale[2]
    f2 = ft ** 2 + fy ** 2 + fx ** 2
    amp = np.exp(-power * 4.0 * f2)
    amp[0, 0, 0] = 0
    spec = (rng.standard_normal(amp.shape) + 1j * rng.standard_normal(amp.shape)) * amp
    field = np.fft.irfftn(spec, s=shape, axes=(0, 1, 2)).astype(np.float32)
    return field / field.std()


class FireModel:
    def __init__(self, lin, masks, n=N_FRAMES):
        x0, y0, x1, y1 = sc.FIREBOX
        self.box = (x0, y0, x1, y1)
        self.src = lin[y0:y1, x0:x1].copy()
        h, w = self.src.shape[:2]
        self.h, self.w, self.n = h, w, n
        lab = sc.oklab(self.src)
        L = lab[..., 0]
        # emission estimate: bright warm pixels
        self.emis = np.clip((L - 0.42) / 0.5, 0, 1) * (lab[..., 1] > 0.0)
        # logs: dark brown lower part, kept in place
        yy = np.arange(h)[:, None] * np.ones((1, w))
        self.logs = (L < 0.45) & (yy > h * 0.55)
        self.logs = ndimage.binary_opening(self.logs, iterations=1)
        # base: the firebox without flames (blur of dark surroundings)
        dark = np.where(self.emis[..., None] > 0.05, np.nan, self.src)
        base = self.src.copy()
        for c in range(3):
            ch = dark[..., c]
            filled = np.where(np.isnan(ch), 0, ch)
            wgt = (~np.isnan(ch)).astype(float)
            num = ndimage.gaussian_filter(filled, 6)
            den = ndimage.gaussian_filter(wgt, 6) + 1e-6
            base[..., c] = np.where(np.isnan(ch), num / den, ch)
        self.base = base
        # height above the log line, 0 at the bottom of the flames, 1 at the top
        top = np.argmax(self.emis.max(1) > 0.2)
        self.height = np.clip((h * 0.8 - yy) / (h * 0.8 - top + 1e-6), 0, 1)
        # noise fields (T, PERIOD_Y, W): displacement x/y and emission modulation
        shape = (n, PERIOD_Y, w)
        kshape = (KEYS * 128, PERIOD_Y, w)
        self.nx = bridge(periodic_noise(shape, (34, 40, 26), 11), periodic_noise(kshape, (34, 40, 26), 21))
        self.ny = bridge(periodic_noise(shape, (34, 44, 34), 12), periodic_noise(kshape, (34, 44, 34), 22))
        self.ne = bridge(periodic_noise(shape, (16, 26, 14), 13), periodic_noise(kshape, (16, 26, 14), 23))
        self.nf = bridge(periodic_noise((n, 1, w), (60, 1, 18), 14),
                         periodic_noise((KEYS * 128, 1, w), (60, 1, 18), 24))[:, 0]   # per-column flicker
        self.v = 3.0                                                 # rows per frame; 3*SEGMENT = 0 mod PERIOD_Y

    def frame(self, t):
        h, w = self.h, self.w
        rows = (np.arange(h) + self.v * t) % PERIOD_Y
        r0 = np.floor(rows).astype(int)
        fr = (rows - r0)[:, None]
        r1 = (r0 + 1) % PERIOD_Y

        def sample(field):
            f = field[t]
            return f[r0] * (1 - fr) + f[r1] * fr

        hgt = self.height
        lintel = np.clip(np.arange(h)[:, None] / 10.0, 0, 1)        # no warp across the top edge
        dx = sample(self.nx) * (0.5 + 4.5 * hgt) * lintel
        dy = (sample(self.ny) * (0.5 + 4.5 * hgt) + 2.0 * hgt) * lintel
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        sy, sx = yy + dy, xx + dx
        em = ndimage.map_coordinates(self.emis, [sy, sx], order=1, mode="nearest")
        col = np.stack([ndimage.map_coordinates(self.src[..., c], [sy, sx], order=1, mode="nearest")
                        for c in range(3)], -1)
        mod = sample(self.ne) * (0.15 + 0.6 * hgt) + 0.35 * self.nf[t][None, :] * hgt
        e = em * np.clip(1 + 0.45 * mod, 0.3, 1.6)
        thr = 0.08 + 0.30 * hgt
        keep = np.clip((e - thr) / 0.12 + 0.5, 0, 1)
        keep = keep * keep * (3 - 2 * keep)
        e = e * keep
        a = np.clip(e / np.maximum(em, 0.05), 0, 1.2)[..., None] * np.clip(em * 2.5, 0, 1)[..., None]
        a = np.clip(a, 0, 1)
        flame = np.clip(col * (0.9 + 0.25 * (e[..., None] - em[..., None])), 0, 1)
        out = self.base * (1 - a) + flame * a
        out = np.where(self.logs[..., None], self.src, out)
        return out, float(e.mean())


# ---------------------------------------------------------------- flames

RAMP = np.array([                        # intensity -> linear RGB (blackbody-like)
    (0.00, (0.10, 0.006, 0.000)),
    (0.18, (0.42, 0.040, 0.002)),        # dark red tips
    (0.38, (0.85, 0.150, 0.006)),        # red-orange
    (0.58, (1.00, 0.360, 0.030)),        # orange body
    (0.78, (1.00, 0.620, 0.150)),        # yellow
    (1.00, (1.00, 0.860, 0.520)),        # white-yellow core
    (1.30, (1.00, 0.950, 0.780)),
], dtype=object)
_RI = np.array([r[0] for r in RAMP], float)
_RC = np.array([r[1] for r in RAMP], float)


def flame_colour(i):
    return np.stack([np.interp(i, _RI, _RC[:, c]) for c in range(3)], -1)


class FlameModel:
    """Procedural flames, rendered at SCALE x resolution and area-averaged to the
    firebox. Turbulent noise is advected upward through a flame envelope taken from
    the painting (base along the log tops, tip height per column), so tongues rise
    from the logs, stretch, pinch off, flicker and fade into red tips. The painted
    flames are not used as pixels; the logs stay in front."""

    SCALE = 3

    def __init__(self, lin, masks, n=N_FRAMES):
        x0, y0, x1, y1 = sc.FIREBOX
        self.src = lin[y0:y1, x0:x1].copy()
        h, w = self.src.shape[:2]
        self.h, self.w, self.n = h, w, n
        lab = sc.oklab(self.src)
        L = lab[..., 0]
        emis = np.clip((L - 0.42) / 0.5, 0, 1) * (lab[..., 1] > 0.0)
        yy = np.arange(h)[:, None] * np.ones((1, w))
        self.logs = ndimage.binary_opening((L < 0.45) & (yy > h * 0.55), iterations=1)
        # back wall without the painted flames: fill bright pixels from dark surroundings
        dark = np.where(emis[..., None] > 0.03, np.nan, self.src)
        base = self.src.copy()
        for c in range(3):
            ch = dark[..., c]
            num = ndimage.gaussian_filter(np.where(np.isnan(ch), 0, ch), 7)
            den = ndimage.gaussian_filter((~np.isnan(ch)).astype(float), 7) + 1e-6
            base[..., c] = np.where(np.isnan(ch), num / den, ch)
        # warm the wall behind the flames (light from the fire itself)
        glow = ndimage.gaussian_filter(emis, 10)
        # sooty back wall: one warm dark tone, textured by the painting's fine detail
        lum = self.src @ np.array([0.2126, 0.7152, 0.0722])
        detail = np.log(lum + 0.01) - ndimage.gaussian_filter(np.log(lum + 0.01), 3)
        tex = np.clip(1 + 0.6 * detail, 0.6, 1.5)
        rows = np.linspace(0.8, 1.15, h)[:, None]
        soot = np.array([0.030, 0.0105, 0.0035])
        self.base = np.clip(soot * (tex * rows)[..., None] + glow[..., None] * np.array([0.012, 0.003, 0.0003]), 0, 1)
        self.glow = glow
        # envelope: per column the base (log tops) and tip rows of the painted flames
        burning = emis > 0.25
        cols = burning.any(0)
        tip = np.where(cols, np.argmax(burning, 0), h)
        bottom = np.where(cols, h - 1 - np.argmax(burning[::-1], 0), h)
        bottom = np.minimum(bottom, int(h * 0.86))
        fuel = ndimage.gaussian_filter(cols.astype(float), 4)
        tip = ndimage.gaussian_filter(np.where(cols, tip, np.median(tip[cols])).astype(float), 5)
        bottom = ndimage.gaussian_filter(np.where(cols, bottom, np.median(bottom[cols])).astype(float), 5)
        self.fuel = fuel
        self.tip = tip + 2                       # let tongues reach above the painted tips
        self.bottom = bottom
        S = self.SCALE
        self.Y, self.X = np.mgrid[0:h * S, 0:w * S].astype(np.float32) / S
        shape = (n, PERIOD_Y, w)
        kshape = (KEYS * 128, PERIOD_Y, w)
        self.n1 = bridge(periodic_noise(shape, (12, 20, 4.5), 31), periodic_noise(kshape, (12, 20, 4.5), 41))
        self.n2 = bridge(periodic_noise(shape, (7, 9, 3.5), 32), periodic_noise(kshape, (7, 9, 3.5), 42))
        self.nw = bridge(periodic_noise(shape, (24, 26, 12), 33), periodic_noise(kshape, (24, 26, 12), 43))
        self.nb = bridge(periodic_noise((n, 1, w), (10, 1, 10), 34),
                         periodic_noise((KEYS * 128, 1, w), (10, 1, 10), 44))[:, 0]    # per-column height flicker
        self.v1, self.v2, self.vw = 4.0, 6.0, 3.0   # rows per frame; v * SEGMENT = 0 mod PERIOD_Y

    def _sample(self, field, t, y, x, v):
        rows = (y + v * t) % PERIOD_Y
        return ndimage.map_coordinates(field[t], [rows, x % self.w], order=1, mode="grid-wrap")

    def frame(self, t):
        Y, X = self.Y, self.X
        S = self.SCALE
        xi = np.clip(X.astype(int), 0, self.w - 1)
        warp = self._sample(self.nw, t, Y, X, self.vw)
        xs = X + 2.2 * warp
        n1 = self._sample(self.n1, t, Y, xs, self.v1)
        n2 = self._sample(self.n2, t, Y, xs, self.v2)
        flick = np.interp(X[0], np.arange(self.w), self.nb[t])[None, :]
        height = (self.bottom[xi] - self.tip[xi]) * (1.0 + 0.12 * flick)
        hgt = (self.bottom[xi] - Y) / np.maximum(height, 4)            # 0 at the base, 1 at the tip
        hc = np.clip(hgt, 0, 1.6)
        # tongues: a falling mean plus turbulence; thin, separate tongues where n1 peaks
        v = 0.80 - 1.55 * hc + (0.50 + 0.25 * hc) * n1 + 0.30 * n2
        v *= np.clip(self.fuel[xi] * 1.3, 0, 1)
        below = hgt < 0                                               # ember bed between the logs
        v = np.where(below, np.clip(0.45 + 0.18 * n2, 0, 0.7) * np.clip(1 + hgt * 3, 0, 1), v)
        inten = np.clip(v, 0, 1.3)
        alpha = np.clip(inten / 0.35, 0, 1)
        alpha = alpha * alpha * (3 - 2 * alpha)
        col = flame_colour(inten)
        base = np.repeat(np.repeat(self.base, S, 0), S, 1)
        hi = base * (1 - alpha[..., None]) + col * alpha[..., None]
        out = hi.reshape(self.h, S, self.w, S, 3).mean((1, 3))
        out = np.where(self.logs[..., None], self.src, out)
        e = float(inten.mean())
        return np.clip(out, 0, 1), e


class HearthFire(FlameModel):
    """Procedural fire with procedural logs.

    Round logs (two crossed in front, one behind, one low in front) with bark texture,
    charred glowing cracks and ends, rim light from the flames and soft anti-aliased
    edges sit on a glowing ember bed. Flames rise from the log pile and the embers,
    tallest in the centre and low at the sides. Everything is drawn at SCALE x and
    area-averaged. The region ends at the inner floor, so the front hearth stone stays
    in front of the fire base."""

    # logs in firebox-local pixels: (x0, y0, x1, y1, radius, layer) layer 0 = behind the flames
    LOGS = [(22, 59, 140, 58, 6.0, 0),
            (4, 72, 70, 50, 7.0, 1),
            (161, 72, 95, 50, 7.0, 1),
            (40, 76, 122, 75, 5.0, 1)]

    def __init__(self, lin, masks, n=N_FRAMES):
        super().__init__(lin, masks, n)
        S = self.SCALE
        h, w = self.h, self.w
        Y, X = self.Y + 0.5 / S, self.X + 0.5 / S
        rng = np.random.default_rng(77)
        cx = w / 2
        # flame envelope: base on the log pile, height tapered to the sides
        xs = np.arange(w)
        self.bottom = 66 - 9 * np.exp(-((xs - cx) / 45) ** 2)
        height = 10 + 52 * np.exp(-((xs - cx) / 36) ** 2)
        self.tip = self.bottom - height
        self.fuel = np.clip(np.minimum(xs - 6, w - 7 - xs) / 14, 0, 1)
        # logs
        self.log_layers = []
        bark = periodic_noise((1, 64, 256), (1, 1.5, 10), 51)[0]       # streaks along the log
        crack = periodic_noise((1, 64, 256), (1, 1.2, 16), 52)[0]
        for x0, y0, x1, y1, r, layer in self.LOGS:
            dx, dy = x1 - x0, y1 - y0
            length = np.hypot(dx, dy)
            ux, uy = dx / length, dy / length
            px, py = X - x0, Y - y0
            u = px * ux + py * uy                                       # along the axis
            v = -px * uy + py * ux                                      # across, signed
            if uy * 0 + ux < 0:
                v = -v                                                  # v < 0 on the upper side
            uc = np.clip(u, 0, length)
            dist = np.hypot(px - uc * ux, py - uc * uy)                 # capsule: rounded ends
            alpha = np.clip((r - dist) * S + 0.5, 0, 1)
            nv = np.clip(v / r, -1, 1)
            ui = (u / length * 255).astype(int) % 256
            vi = ((nv + 1) * 31.5).astype(int) % 64
            b = bark[vi, ui]
            c = crack[vi, ui]
            shade = np.sqrt(1 - nv ** 2)
            top = np.clip(-nv, 0, 1)                                    # side facing the flames
            under = np.clip(nv, 0, 1)
            char = np.clip((b - 0.4) * 1.2, 0, 1)                       # charred patches
            wood = (np.array([0.030, 0.011, 0.004]) * (1 - char)[..., None]
                    + np.array([0.006, 0.0035, 0.0025]) * char[..., None]) * (0.35 + 0.65 * shade)[..., None] * (0.5 + 0.5 * np.tanh(1.5 * b))[..., None]
            rim = np.clip((top - 0.55) / 0.45, 0, 1) ** 1.5             # thin edge lit by the flames
            glow = np.clip((c - 1.3) * 2.0, 0, 1) * (0.1 + 0.9 * under ** 0.7)   # glowing cracks, mostly below
            endd = np.maximum(-u, u - length)                           # > 0 beyond the axis ends
            ends = np.clip(endd / 1.5 + 0.5, 0, 1) * (alpha > 0)
            ring = np.clip(1 - np.abs(dist - r + 0.9) / 0.8, 0, 1) * ends    # thin glowing ring
            self.log_layers.append(dict(alpha=alpha, wood=wood, rim=rim, glow=glow, ends=ends, ring=ring,
                                        layer=layer))
        # ember bed between and under the logs
        yy = Y
        bed = np.clip((yy - 64) / 5, 0, 1) * np.clip((self.h - 0.5 - yy) * 2, 0, 1)
        bed *= np.clip(np.minimum(X - 8, w - 9 - X) / 10, 0, 1)
        self.bed = bed
        self.bed_tex = periodic_noise((1, h * S, w * S), (1, 2.2, 2.2), 53)[0]
        self.bed_flick = bridge(periodic_noise((n, 8, 16), (9, 2, 3), 54),
                                periodic_noise((KEYS * 128, 8, 16), (9, 2, 3), 55))
        self.level_noise = bridge(periodic_noise((n, 1, 1), (8, 1, 1), 56),
                                  periodic_noise((KEYS * 128, 1, 1), (8, 1, 1), 57))[:, 0, 0]

    def frame(self, t):
        S = self.SCALE
        Y, X = self.Y, self.X
        xi = np.clip(X.astype(int), 0, self.w - 1)
        warp = self._sample(self.nw, t, Y, X, self.vw)
        xw = X + 2.2 * warp
        n1 = self._sample(self.n1, t, Y, xw, self.v1)
        n2 = self._sample(self.n2, t, Y, xw, self.v2)
        flick = np.interp(X[0], np.arange(self.w), self.nb[t])[None, :]
        height = (self.bottom[xi] - self.tip[xi]) * (1.0 + 0.15 * flick)
        hgt = (self.bottom[xi] - Y) / np.maximum(height, 4)
        hc = np.clip(hgt, 0, 1.6)
        v = 0.80 - 1.55 * hc + (0.50 + 0.25 * hc) * n1 + 0.30 * n2
        v *= self.fuel[xi]
        v = np.where(hgt < 0, np.clip(v, 0, 1.1) * np.clip(1 + hgt * 2.5, 0, 1), v)
        inten = np.clip(v, 0, 1.3)
        alpha = np.clip(inten / 0.35, 0, 1)
        alpha = alpha * alpha * (3 - 2 * alpha)
        level = float(np.clip(0.75 + 0.25 * self.level_noise[t] + 0.5 * inten.mean(), 0.4, 1.4))
        base = np.repeat(np.repeat(self.base, S, 0), S, 1) * (0.8 + 0.25 * level)
        img = base
        # embers
        fl = ndimage.zoom(self.bed_flick[t], (self.h * S / 8, self.w * S / 16), order=1)
        e = np.clip(0.55 + 0.35 * self.bed_tex + 0.25 * fl[:img.shape[0], :img.shape[1]], 0, 1.1) * self.bed
        ember = flame_colour(e * 0.85) * (e > 0.05)[..., None]
        img = img * (1 - np.clip(self.bed * 1.2, 0, 1))[..., None] + ember * np.clip(self.bed * 1.2, 0, 1)[..., None]

        def put_log(img, lg):
            a = lg["alpha"][..., None]
            col = lg["wood"] + (lg["rim"] * 0.55 * level)[..., None] * np.array([1.0, 0.20, 0.015])
            col = col + (lg["glow"] * (0.6 + 0.4 * level))[..., None] * np.array([1.0, 0.30, 0.03])
            en = lg["ends"][..., None]
            ring = lg["ring"][..., None] * (0.5 + 0.3 * level)
            col = col * (1 - en) + np.array([0.012, 0.006, 0.003]) * en          # charred end face
            col = col * (1 - ring) + np.array([0.9, 0.18, 0.01]) * ring           # glowing rim of the end
            return img * (1 - a) + col * a

        for lg in self.log_layers:
            if lg["layer"] == 0:
                img = put_log(img, lg)
        flame = flame_colour(inten)
        img = img * (1 - alpha[..., None]) + flame * alpha[..., None]
        for lg in self.log_layers:
            if lg["layer"] == 1:
                img = put_log(img, lg)
        out = img.reshape(self.h, S, self.w, S, 3).mean((1, 3))
        return np.clip(out, 0, 1), float(inten.mean())
