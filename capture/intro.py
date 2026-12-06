"""The opening of both video editions: a title card that gives way to the room, timed to the music.

Everything is drawn on the 384x256 C64 pixel grid, before the 8x scale-up or the CRT filter, so the intro
looks like the rest of the picture. From INTRO_FRAMES on the video is the unaltered capture.

Script (seconds from the start of the cycle; the music's first phrase enters at 7.02 s):
  0.0  black. A few distant snowflakes are already drifting down through the dark (fading in to 2.0).
  1.4  "SID Noël" and "CHRISTMAS AFTER DARK" fade in, gilt on black (to 4.0).
  3.6  a glint of candle light passes once across the gilt letters, as colour cycling would (to 5.6).
  5.8  the title and the dark snow fade out (to 7.8).
  6.6  the room's light comes up from the hearth outward: embers first, then the fireplace, the candles
       and the walls, each pixel 3 s after the light front reaches it (the front moves 120 px per second).
  8.4  the moonlit window follows (3 s).
 12.0  the picture is the capture; the intro ends.
Fades run in linear light (a fire brightening, not a video dissolve) with a smootherstep ease.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

W, H = 384, 256
FPS = 985248 / 19656
INTRO_SECONDS = 12.0
INTRO_FRAMES = round(INTRO_SECONDS * FPS)
ROOT = Path(__file__).resolve().parents[1]
TITLE = ROOT / "art/out/intro/title.png"

HEARTH = (195.0, 150.0)          # light origin: the embers (scene.json firebox 112,97-278,177)
WINDOW = (318, 12, 384, 160)
# Every colour is an entry of the scene's own palette (art/out/upic/scene.json base_palette), so the title
# card and the room are lit by the same light: lamp gold for the letters, the flame core for the glint,
# firelit wood for the letter edges and the subtitle, the moonlit snow and the dusk blue for the flakes.
# Entries of art/out/upic/scene.json base_palette (upic_scene.py: 3 dusk grey, 4-6 room wood tones,
# 7 flame core, 11 fire gold, 15 snow light). Read from the scene, so the intro follows its colour grade.
PALETTE_ENTRIES = {"lamp_gold": 11, "flame_core": 7, "wood_glow": 6, "wood_lit": 5, "wood": 4, "snow": 15, "dusk": 3}


def scene_palette(path=ROOT / "art/out/upic/scene.json"):
    import json
    base = json.loads(Path(path).read_text())["base_palette"]
    return {name: tuple(base[entry]) for name, entry in PALETTE_ENTRIES.items()}


PALETTE = scene_palette()
TITLE_RGB = {1: PALETTE["wood_lit"], 2: PALETTE["lamp_gold"], 3: PALETTE["wood"], 4: PALETTE["wood_glow"]}
GLINT_RGB = PALETTE["flame_core"]


def smoother(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def ramp(t, t0, t1):
    return float(smoother((t - t0) / (t1 - t0)))


def to_linear(c):
    c = np.asarray(c, np.float32) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(lin):
    lin = np.clip(lin, 0, 1)
    c = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return np.round(c * 255).astype(np.uint8)


@lru_cache(maxsize=1)
def title():
    from PIL import Image
    return np.asarray(Image.open(TITLE))


@lru_cache(maxsize=1)
def light_delay():
    """Seconds after 6.6 s at which each pixel's light starts to rise."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(x - HEARTH[0], y - HEARTH[1]) / 120.0
    x0, y0, x1, y1 = WINDOW
    d[y0:y1, x0:x1] = 8.4 - 6.6
    return d


@lru_cache(maxsize=1)
def dark_snow():
    """Deterministic flakes for the title card: x, y at t = 0, fall speed (px/s), sway amplitude, phase, rate."""
    rng = np.random.default_rng(20261224)
    n = 26
    depth = rng.uniform(0.35, 1.0, n)
    return dict(x=rng.uniform(0, W, n), y=rng.uniform(-40, H, n), v=10 + 14 * depth, sway=1.5 + 2.5 * depth,
                phase=rng.uniform(0, 2 * np.pi, n), rate=rng.uniform(0.6, 1.1, n), near=depth > 0.65)


def snow_layer(t):
    """(y, x, near) of the title-card flakes at time t."""
    s = dark_snow()
    y = (s["y"] + s["v"] * t) % (H + 40) - 20
    drift = 4.0 * t                                    # a faint breeze to the right
    x = (s["x"] + drift + s["sway"] * np.sin(s["phase"] + 2 * np.pi * s["rate"] * t / 1.6)) % W
    keep = (y >= 0) & (y < H)
    return y[keep].astype(int), x[keep].astype(int), s["near"][keep]


def intro_frame(rgb, k):
    """The intro applied to captured RGB frame k (0-based from the cycle start); later frames unchanged."""
    if k >= INTRO_FRAMES:
        return rgb
    t = k / FPS
    lin = to_linear(rgb)
    gain = smoother((t - 6.6 - light_delay()) / 3.0)
    out = lin * gain[..., None]
    a = ramp(t, 0.4, 2.0) * (1 - ramp(t, 5.8, 7.8))
    if a > 0:
        y, x, near = snow_layer(t)
        col = np.where(near[:, None], to_linear(PALETTE["snow"]), to_linear(PALETTE["dusk"]))
        out[y, x] = out[y, x] * (1 - a) + col * a
    a = ramp(t, 1.4, 4.0) * (1 - ramp(t, 5.8, 7.8))
    if a > 0:
        idx = title()
        ys, xs = np.nonzero(idx)
        cols = np.array([TITLE_RGB[i] for i in range(1, 5)], np.float32)[idx[ys, xs] - 1]
        g = (t - 3.6) / 2.0                            # glint front, a diagonal from left to right
        if 0 <= g <= 1:
            x0, x1 = xs.min() - 12, xs.max() + 12
            pos = x0 + (x1 - x0) * float(smoother(g))
            w = 1 - np.abs(xs + 0.5 * (ys - ys.mean()) - pos) / 7.0
            body = np.isin(idx[ys, xs], (2, 4))
            cols[(w > 0.5) & body] = GLINT_RGB
            cols[(w > 0.5) & ~body] = np.array(TITLE_RGB[2], np.float32)
        out[ys, xs] = out[ys, xs] * (1 - a) + to_linear(cols) * a
    return to_srgb(out)
