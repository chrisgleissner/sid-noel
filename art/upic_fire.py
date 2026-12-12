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

N_FRAMES = 2048                  # 16 segments, 41 s of fire (round 3, realism review 2 item 5; 1024 until then)
PERIOD_Y = 128
SEGMENT = 128                    # frames per segment
KEYS = 8                         # keyframe states; each has two outgoing segments
JUMPS = (2, 3)                   # segment 2k+j runs from keyframe k to k + JUMPS[j]; (1, 2) until round 3


def segment_ends(seg):
    """Segment 2k+j runs from keyframe k to keyframe (k + JUMPS[j]) mod KEYS. With 8 keyframes and steps 2 and 3,
    the engine's choice (seg_avoid unchanged) brings a segment back within 15 s in 3 % of the showings (round 2:
    4 keyframes, steps 1 and 2: 26 %); median return 33 s."""
    a = seg // 2
    return a, (a + JUMPS[seg % 2]) % KEYS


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


def even_strength(f):
    """After 1.0.2: bridge() adds to the free noise the correction towards both keyframes, so in the middle of a
    segment the field is the free noise plus about half of two independent differences: its std grows from 1 at
    the keyframes to about 1.45 (1.16 to 1.46 averaged over eighths of the segment), and the flames grew busier and
    calmer again every 2.56 s. Each frame of a segment is divided by the field's RMS at that phase (over all
    segments and positions), relative to the RMS at the keyframe, so the keyframe frames stay exactly the keyframe
    states and the strength is the same throughout the segment."""
    ph = f.reshape(len(f) // SEGMENT, SEGMENT, -1).astype(np.float64)
    rms = np.sqrt((ph ** 2).mean(axis=(0, 2)))
    return (ph / (rms / rms[0])[None, :, None]).reshape(f.shape).astype(f.dtype)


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
    (0.58, (1.00, 0.330, 0.025)),        # orange body
    (0.80, (1.00, 0.500, 0.080)),        # yellow-orange
    (1.00, (1.00, 0.600, 0.140)),        # yellow
    (1.20, (1.00, 0.900, 0.700)),        # pale near-white core
    (1.35, (1.00, 0.950, 0.800)),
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
        rows = (y + v * t + self._wobble(t, v)) % PERIOD_Y
        return ndimage.map_coordinates(field[t], [rows, x % self.w], order=1, mode="grid-wrap")

    def _wobble(self, t, v):
        """Round 2 (realism review item 7): a constant rise speed passes the 128-row periodic field by a column
        an integer number of times per segment, a spectral line in the flame area (0.64 s at 4 rows per frame).
        The rise speed now varies slowly within each segment (the offset is the same at every segment start,
        so the keyframe joins hold), which spreads that line."""
        if getattr(self, "legacy", True):
            return 0.0
        # after 1.0.2 (F0): round 3's half waves changed the rise speed by up to 0.26 rows per frame inside a
        # segment and up to 6 rows per frame across a keyframe join. Now the speed deviation is one full sine
        # per segment and layer, A sin(2 pi u), so it is 0 at both ends and continuous across every join: one
        # faster and one slower phase, |A| = SPEED_DEV * U(0.5, 1) with a sign per segment and layer; the row
        # offset is its integral, 0 at both segment ends
        rng = np.random.default_rng([int(t // SEGMENT), int(v * 10), 61])
        amp = SPEED_DEV * rng.uniform(0.5, 1.0) * rng.choice([-1, 1])
        return amp * SEGMENT / (2 * np.pi) * (1 - np.cos(2 * np.pi * (t % SEGMENT) / SEGMENT))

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


WALL_STEADY = 0.9                   # steady back wall: the top row's soot tone x 0.9, on every row
WALL_GLOW = np.array([0.026, 0.0075, 0.002])   # round 2: firelight on the steady wall at the flame base (linear)
FLAME_NOISE = (18, 22, 4)           # turbulence scale (time, rows, columns): taller, narrower tongues (round 2);
                                    # time 12 -> 18 in round 3 (item 8) so a tongue keeps its shape longer
FLAME_SPEEDS = (5.0, 7.0)           # round 2 rise speeds of the two turbulence layers (rows per frame)
EVEN_BRIDGE = True                  # after 1.0.2: the same noise strength throughout each segment (even_strength)
SPEED_DEV = 0.5                     # F0 (after 1.0.2): largest rise-speed deviation, rows per frame (1.5 in the
                                    # first F0 version; 0.5 with even_strength swings the flicker tempo least)
CORE_TAPER = 0.9                    # round 2: the intensity cap falls by this per tongue height
DETACHED_DIM = 0.40                 # intensity of flame parts not joined to the base (0.55 in round 2)
DETACHED_MIN = 20 * 9               # round 3 (item 8): detached parts smaller than 20 screen pixels are removed
SIDE_FLAMES = (0.55, 71)            # round 3 (item 8): height variation of the small flames left and right of the
                                    # centre (share, seed), so the left log carries no row of equal gas jets
WALL_LIT_ROWS = 20.0                # vertical extent of the lit back wall; round 3 tried 35 (item 7), but with one
                                    # step between entries 1 and 2 the larger glow reads as a hard-edged dome
LOG_TOP_LIGHT = 0.5                 # round 2: flame light on the front logs' tops


class HearthFire(FlameModel):
    """Procedural fire with procedural logs.

    An asymmetric pile of round logs (different diameters, lengths and angles; one
    behind the flames) with bark texture, charred patches, glowing cracks, charred ends
    with an ember ring and uneven flame light, on a slowly pulsing ember bed. Flames
    rise from the pile, tallest in the centre, and wrap over the front logs. Detached
    wisps only form just above a flame tip and fade within a few frames; the upper
    third of the firebox stays mostly dark. Drawn at SCALE x and area-averaged. The
    region ends at the inner floor, so the front hearth stone stays in front."""

    # firebox-local pixels: (x0, y0, x1, y1, radius, layer); layer 0 = behind the flames
    LOGS = [(16, 58, 152, 51, 7.5, 0),       # thick back log, rising to the right
            (1, 75, 92, 57, 6.0, 1),         # long front-left log
            (158, 69, 116, 61, 8.5, 1),      # short thick front-right log, steeper; its end inside the firebox
                                             # since round 3 (it touched the firebox edge, a seam at x = 277)
            (58, 78, 106, 74, 3.2, 1)]       # thin branch low in front

    def __init__(self, lin, masks, n=N_FRAMES, legacy=False):
        """legacy: the fire of 1.0.2 round 1, still used for the palette fit so the palette (and the still) do
        not change. Otherwise the realism review's round 2 (items 4, 5, 7, 14): taller, streakier turbulence, rise
        speeds whose advection does not repeat within a segment (no 0.64 s beat), the white core only in the
        lower third of a tongue, detached blobs dimmed, a steady lit back wall and log tops lit by the flames."""
        super().__init__(lin, masks, n)
        self.legacy = legacy
        S = self.SCALE
        h, w = self.h, self.w
        Y, X = self.Y + 0.5 / S, self.X + 0.5 / S
        shape = (n, PERIOD_Y, w)
        kshape = (KEYS * 128, PERIOD_Y, w)
        # rounder turbulence (less vertical stretch) so wisps are blobs, not strips; round 2: taller and narrower
        # (streaks), and rise speeds 5 and 7 rows per frame: 4 and 6 repeated the advected field every 32 and
        # 64 frames, a measurable 0.64 s beat; odd speeds repeat only after the 128-frame segment
        sc1 = (12, 11, 5) if legacy else FLAME_NOISE
        self.n1 = bridge(periodic_noise(shape, sc1, 31), periodic_noise(kshape, sc1, 41))
        if not legacy:
            self.v1, self.v2 = FLAME_SPEEDS
        cx = w / 2 + 4
        xs = np.arange(w)
        self.bottom = 64 - 8 * np.exp(-((xs - cx) / 45) ** 2)
        height = 8 + 42 * np.exp(-((xs - cx) / 28) ** 2)
        if not legacy:
            side = 1 - np.exp(-((xs - cx) / 30) ** 2)
            vary = ndimage.gaussian_filter(np.random.default_rng(SIDE_FLAMES[1]).standard_normal(w), 4)
            height = height * (1 + SIDE_FLAMES[0] * side * vary / np.abs(vary).max())
        self.tip = self.bottom - height
        self.fuel = np.clip(np.minimum(xs - 6, w - 7 - xs) / 14, 0, 1)
        # plain sooty back wall: procedural texture only (the painting's wall still carries
        # ghosts of the painted flames)
        wall = periodic_noise((1, h, w), (1, 2.0, 3.0), 59)[0]
        rows = np.linspace(0.8, 1.15, h)[:, None]
        self.base = np.array([0.030, 0.0105, 0.0035]) * (rows * (1 + 0.0 * wall))[..., None]
        # steady_wall (user, 1.0.2 final): the back wall is drawn the same in every frame, at the soot tone of the
        # upper wall (WALL_STEADY x the base). Without it the wall follows the fire level and its lower rows cross
        # from the darkest warm entry into a dither with the next brown, a brown patch that switches on and off
        # as the fire rises. The flames and logs carry the fire's light. Off for the palette fit (upic_build).
        self.steady_wall = not legacy
        # round 2 (item 4): the steady wall is lit by the fire, warmest just above the flame base, so the
        # flames burn in a lit cavity instead of on black; it is the same in every frame
        yy = np.arange(h)[:, None]
        lit = np.exp(-((xs[None, :] - cx) / 52.0) ** 2 - ((yy - 56.0) / WALL_LIT_ROWS) ** 2)
        self.wall_lit = lit[..., None] * WALL_GLOW
        self.log_layers = []
        bark = periodic_noise((1, 64, 256), (1, 1.5, 10), 51)[0]
        crack = periodic_noise((1, 64, 256), (1, 1.2, 16), 52)[0]
        light = periodic_noise((1, 64, 256), (1, 6, 40), 58)[0]           # uneven flame light
        for k, (x0, y0, x1, y1, r, layer) in enumerate(self.LOGS):
            dx, dy = x1 - x0, y1 - y0
            length = np.hypot(dx, dy)
            ux, uy = dx / length, dy / length
            px, py = X - x0, Y - y0
            u = px * ux + py * uy
            v = -px * uy + py * ux
            if ux < 0:
                v = -v                                                  # v < 0 on the upper side
            uc = np.clip(u, 0, length)
            dist = np.hypot(px - uc * ux, py - uc * uy)
            alpha = np.clip((r - dist) * S * 0.6 + 0.5, 0, 1)
            nv = np.clip(v / r, -1, 1)
            ui = ((u / length + 0.37 * k) * 255).astype(int) % 256
            vi = ((nv + 1) * 31.5).astype(int) % 64
            b, c, lt = bark[vi, ui], crack[vi, ui], light[vi, ui]
            shade = np.sqrt(1 - nv ** 2)
            top = np.clip(-nv, 0, 1)
            under = np.clip(nv, 0, 1)
            char = np.clip((b - 0.4) * 1.2, 0, 1)
            wood = (np.array([0.030, 0.012, 0.0045]) * (1 - char)[..., None]
                    + np.array([0.007, 0.004, 0.003]) * char[..., None]) \
                * (0.70 + 0.30 * shade)[..., None] * (0.6 + 0.4 * np.tanh(1.5 * b))[..., None]
            rim = top ** 2.5 * np.sqrt(shade) * np.clip(0.45 + 0.7 * lt, 0, 1.3)
            glow = np.clip((c - 1.3) * 2.0, 0, 1) * (0.1 + 0.9 * under ** 0.7) * (1 - under ** 6)
            endd = np.maximum(-u, u - length)
            ends = np.clip(endd / 1.5 + 0.5, 0, 1) * (alpha > 0)
            ring = np.clip(1 - np.abs(dist - r + 0.9) / 0.8, 0, 1) * ends * (layer == 1)
            self.log_layers.append(dict(alpha=alpha, wood=wood, rim=rim, glow=glow, ends=ends, ring=ring,
                                        top=top * (alpha > 0.5), layer=layer, phase=k * 0.21))
        yy = Y
        bed = np.clip((yy - 63) / 5, 0, 1) * np.clip((self.h - 0.5 - yy) * 2, 0, 1)
        bed *= np.clip(np.minimum(X - 8, w - 9 - X) / 10, 0, 1)
        self.bed = bed
        self.bed_tex = periodic_noise((1, h * S, w * S), (1, 4.0, 4.0), 53)[0]
        # slow pulse: long time scale, coarse in space
        self.bed_flick = bridge(periodic_noise((n, 4, 8), (40, 1.5, 2), 54),
                                periodic_noise((KEYS * 128, 4, 8), (40, 1.5, 2), 55))
        self.level_noise = bridge(periodic_noise((n, 1, 1), (8, 1, 1), 56),
                                  periodic_noise((KEYS * 128, 1, 1), (8, 1, 1), 57))[:, 0, 0]
        if not legacy and EVEN_BRIDGE:
            self.n1, self.n2, self.nw, self.nb = (even_strength(f) for f in (self.n1, self.n2, self.nw, self.nb))
            self.bed_flick, self.level_noise = even_strength(self.bed_flick), even_strength(self.level_noise)

    def frame(self, t):
        S = self.SCALE
        Y, X = self.Y, self.X
        xi = np.clip(X.astype(int), 0, self.w - 1)
        warp = self._sample(self.nw, t, Y, X, self.vw)
        xw = X + 2.0 * warp
        n1 = self._sample(self.n1, t, Y, xw, self.v1)
        n2 = self._sample(self.n2, t, Y, xw, self.v2)
        flick = np.interp(X[0], np.arange(self.w), self.nb[t])[None, :]
        height = (self.bottom[xi] - self.tip[xi]) * (1.0 + 0.15 * flick)
        hgt = (self.bottom[xi] - Y) / np.maximum(height, 4)
        hc = np.clip(hgt, 0, 2)
        v = 0.72 - 1.30 * hc + (0.50 + 0.15 * np.minimum(hc, 1)) * n1 + 0.25 * n2
        v -= 5.0 * np.clip(hgt - 0.80, 0, None) ** 2                   # wisps die just above the tips
        v *= self.fuel[xi]
        v = np.where(hgt < 0, np.clip(v, 0, 1.1) * np.clip(1 + hgt * 2.5, 0, 1), v)
        inten = np.clip(v, 0, 1.35)
        if not self.legacy:
            # the white-yellow core stays in the lower third of a tongue; above it the tongue tapers through
            # yellow and orange to dark red tips
            inten = np.minimum(inten, 1.35 - CORE_TAPER * np.clip(hgt, 0, 1.5))
            # wisps and droplets that are not joined to the burning base are dimmed to dark red
            lab, nlab = ndimage.label(inten > 0.35)
            if nlab:
                joined = np.zeros(nlab + 1, bool)
                joined[np.unique(lab[(hgt < 0.3) & (lab > 0)])] = True
                joined[0] = True
                small = np.bincount(lab.ravel(), minlength=nlab + 1) < DETACHED_MIN
                gain = np.where(joined, 1.0, np.where(small, 0.0, DETACHED_DIM))
                gain[0] = 1.0
                inten = inten * gain[lab]
        alpha = np.clip(inten / 0.35, 0, 1)
        alpha = alpha * alpha * (3 - 2 * alpha)
        level = float(np.clip(0.75 + 0.25 * self.level_noise[t] + 0.5 * inten.mean(), 0.4, 1.4))
        if self.steady_wall:
            wall = np.minimum(self.base, self.base[0] * WALL_STEADY) + (0 if self.legacy else self.wall_lit)
            img = np.repeat(np.repeat(wall, S, 0), S, 1)
        else:
            img = np.repeat(np.repeat(self.base, S, 0), S, 1) * (0.8 + 0.25 * level)
        fl = ndimage.zoom(self.bed_flick[t], (self.h * S / 4, self.w * S / 8), order=1)[:img.shape[0], :img.shape[1]]
        e = np.clip(0.58 + 0.22 * self.bed_tex + 0.12 * fl, 0, 1.0) * self.bed
        ember = flame_colour(e * 0.85)
        bw = np.clip(self.bed * 1.2, 0, 1)[..., None]
        img = img * (1 - bw) + ember * bw
        flame = flame_colour(inten)
        # round 2 (item 14): flame light on the log tops just below a tongue
        above = np.zeros_like(alpha)
        if not self.legacy:
            above[2 * S:] = ndimage.maximum_filter(alpha, size=(3 * S, S))[:-2 * S]

        def put_log(img, lg):
            a = lg["alpha"][..., None]
            lv = level * (1 + 0.15 * np.sin(2 * np.pi * (3 * (t % SEGMENT) / SEGMENT + lg["phase"])))   # periodic per segment: seamless joins
            col = lg["wood"] + (lg["rim"] * 0.35 * lv)[..., None] * np.array([1.0, 0.24, 0.025])
            col = col + (lg["glow"] * (0.6 + 0.4 * lv))[..., None] * np.array([1.0, 0.30, 0.03])
            if lg["layer"] == 1:
                col = col + (lg["top"] * above * LOG_TOP_LIGHT)[..., None] * np.array([1.0, 0.34, 0.05])
            en = lg["ends"][..., None]
            ring = lg["ring"][..., None] * (0.25 + 0.2 * lv)
            col = col * (1 - en) + np.array([0.012, 0.006, 0.003]) * en
            col = col * (1 - ring) + np.array([0.9, 0.18, 0.01]) * ring
            return img * (1 - a) + col * a

        for lg in self.log_layers:
            if lg["layer"] == 0:
                img = put_log(img, lg)
        img = img * (1 - alpha[..., None]) + flame * alpha[..., None]
        for lg in self.log_layers:
            if lg["layer"] == 1:
                img = put_log(img, lg)
                wrap = (alpha * np.clip(lg["top"] * 1.6 - 0.5, 0, 1) * 0.6)[..., None]   # flames over the log
                img = img * (1 - wrap) + flame_colour(inten * 0.75) * wrap
        out = img.reshape(self.h, S, self.w, S, 3).mean((1, 3))
        return np.clip(out, 0, 1), float(inten.mean())
