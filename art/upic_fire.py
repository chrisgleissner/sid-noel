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
        self.nx = periodic_noise(shape, (70, 40, 26), 11)
        self.ny = periodic_noise(shape, (70, 44, 34), 12)
        self.ne = periodic_noise(shape, (36, 26, 14), 13)
        self.nf = periodic_noise((n, 1, w), (60, 1, 18), 14)[:, 0]   # per-column flicker
        self.v = 24 * PERIOD_Y / n                                   # rows per frame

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
        dx = sample(self.nx) * (0.5 + 4.5 * hgt)
        dy = sample(self.ny) * (0.5 + 4.5 * hgt) + 2.0 * hgt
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
