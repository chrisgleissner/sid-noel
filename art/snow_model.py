#!/usr/bin/env python3
"""Reference model of the window snow in native/upic/effects.s, in the engine's integer arithmetic.

The 6502 routine and this model must agree bit for bit (tests/test_snow_model.py runs both). The model also
renders previews of the window, so the motion can be judged before a hardware capture.

Physics, in screen units (pixels of the near layer, frames of 1/50 s):
  - Snowflakes reach their terminal velocity within a fraction of a second and have a very small Stokes
    number, so they follow the air: a flake's horizontal velocity is the local wind plus its own flutter,
    and its fall speed is constant per flake (about 1 m/s, varied by +-25 % for size and shape).
  - The wind is a slowly varying mean (a new target every 2 to 4.5 s, approached with a 1.3 s time constant,
    mostly a light breeze to the right with calms and brief reversals) plus eddies: a travelling sine
    field over the window that the mean wind carries along (Taylor's frozen turbulence) and that also
    evolves slowly on its own. Neighbouring flakes therefore move together, distant ones differently.
  - Each flake flutters (tumbling plates and aggregates swing from side to side) with its own phase and a
    period of 0.9 to 1.7 s.
  - Three depth layers. Apparent motion scales with 1/distance, so fall speed, wind drift, eddy drift and
    flutter are all scaled by the same factor per layer (far 1/4, mid 1/2, near 1), and an eddy of a given
    physical size looks 2x and 4x smaller in the mid and far layers. Far flakes are single pixels behind the
    firs; mid (1x2) and near (2x2) flakes fall in front of them.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np

WIN_X0, WIN_Y0, WIN_W, WIN_H = 318, 12, 66, 148
FLAKES = 64
LAYER_FIRST = (0, 32, 52)              # far 0-31, mid 32-51, near 52-63
SPEED_BASE = (0x40, 0x80, 0x100)       # fall speed in 1/256 px per frame
SPEED_MASK = (0x1F, 0x3F, 0x7F)        # + random 0..mask
AMPLITUDE = 12                         # sine table: wind units (1/64 px per frame, near layer)
GLASS_LO, FIR, SNOW = 14, 0, 15
SAVE_MAX = 160


def quarter_sine():
    return [round(AMPLITUDE * math.sin(2 * math.pi * i / 256)) for i in range(65)]


def sine_table():
    q = quarter_sine()
    t = [0] * 256
    for i in range(64):
        t[i], t[64 + i], t[128 + i], t[192 + i] = q[i], q[64 - i], -q[i], -q[64 - i]
    return [v & 0xFF for v in t]


def signed(b):
    return b - 256 if b & 0x80 else b


def layer_of(i):
    return 2 if i >= LAYER_FIRST[2] else 1 if i >= LAYER_FIRST[1] else 0


class Snow:
    def __init__(self, seed=(0xC5, 0x37, 0x91, 0x5E)):
        self.lx = int.from_bytes(bytes(seed), "little")
        self.lx_out = 0
        self.sin = sine_table()
        self.x = [0] * FLAKES          # 8.8, high byte 0..WIN_W-1
        self.y = [0] * FLAKES          # 8.8, high byte 0..WIN_H-1
        self.vy = [0] * FLAKES
        self.ph = [0] * FLAKES
        self.dph = [0] * FLAKES
        self.wind = 0                  # 16-bit two's complement, high byte in 1/64 px per frame
        self.wind_t = 0
        self.gust_timer = 100
        self.eddy = 0
        self.tick = 0
        self.eddy_t = 0
        for i in reversed(range(FLAKES)):
            self.spawn(i)
            self.y[i] = (self.scale(self.rand(), WIN_H) << 8) | (self.y[i] & 0xFF)

    def rand(self):
        for _ in range(8):
            c = self.lx & 1
            self.lx >>= 1
            if c:
                self.lx ^= 0xA3 << 24
            self.lx_out = ((self.lx_out << 1) | c) & 0xFF
        return self.lx_out

    @staticmethod
    def scale(a, y):
        return (a * y) >> 8

    def spawn(self, i):
        lay = layer_of(i)
        x_hi = self.scale(self.rand(), WIN_W)
        r = self.rand()
        self.x[i] = (x_hi << 8) | r
        self.y[i] = r
        r = self.rand()
        self.vy[i] = SPEED_BASE[lay] + (r & SPEED_MASK[lay])
        r = self.rand()
        self.ph[i] = r
        self.dph[i] = 3 + (r >> 6)

    def step(self):
        """One frame: wind, eddies, every flake. Returns the flakes drawn as (x_hi, y_hi, layer)."""
        self.gust_timer = (self.gust_timer - 1) & 0xFF
        if self.gust_timer == 0:
            self.gust_timer = (self.rand() >> 1) + 100
            self.wind_t = ((self.rand() & 31) - 10) & 0xFF
        d = ((self.wind_t << 8) - self.wind) & 0xFFFF
        d = (d - 0x10000 if d & 0x8000 else d) >> 6
        self.wind = (self.wind + d) & 0xFFFF
        w = signed(self.wind >> 8)
        self.eddy = (self.eddy + w) & 0xFFFF
        self.tick += 0x80
        if self.tick > 0xFF:
            self.tick &= 0xFF
            self.eddy_t = (self.eddy_t + 1) & 0xFF
        off = (self.eddy >> 8, (self.eddy >> 7) & 0xFF, (self.eddy >> 6) & 0xFF)
        drawn = []
        for i in reversed(range(FLAKES)):
            self.y[i] += self.vy[i]
            if self.y[i] >> 8 >= WIN_H:
                self.spawn(i)
                continue
            lay = layer_of(i)
            xh, yh = self.x[i] >> 8, self.y[i] >> 8
            k = (xh + (yh >> 1) - off[lay]) & 0xFF
            k = ((k << (3 - lay)) + self.eddy_t) & 0xFF
            self.ph[i] = (self.ph[i] + self.dph[i]) & 0xFF
            h = signed((self.wind >> 8) + self.sin[k] + self.sin[self.ph[i]] & 0xFF) >> (2 - lay)
            x = (self.x[i] + 4 * h) & 0xFFFF
            if x >> 8 >= WIN_W:
                x = (x + (WIN_W << 8 if x & 0x8000 else -(WIN_W << 8))) & 0xFFFF
            self.x[i] = x
            drawn.append((x >> 8, self.y[i] >> 8, lay))
        return drawn


def flake_pixels(xh, yh, lay):
    px = [(xh, yh)]
    if lay:
        px.append((xh, yh + 1))
    if lay == 2:
        px += [(xh + 1, yh + 1), (xh + 1, yh)]
    return px


def draw(still, drawn):
    """Apply one frame's flakes to a copy of the 384x256 index picture, as plot_snow does."""
    pic = still.copy()
    saved = 0
    for xh, yh, lay in drawn:
        for x, y in flake_pixels(xh, yh, lay):
            row, col = WIN_Y0 + y, WIN_X0 + x
            if row >= WIN_Y0 + WIN_H or col - 256 >= 128 or saved >= SAVE_MAX:
                continue
            saved += 1
            v = pic[row, col]
            if v >= GLASS_LO or (v == FIR and lay):
                pic[row, col] = SNOW
    return pic


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out", type=Path, help="output directory for preview PNGs and an MP4")
    ap.add_argument("--seconds", type=float, default=20)
    ap.add_argument("--scale", type=int, default=6)
    args = ap.parse_args()
    from PIL import Image
    import subprocess
    root = Path(__file__).resolve().parent
    still = np.load(root / "out/upic/scene.indices.npy")
    rgb_still = np.asarray(Image.open(root / "out/upic/scene-still-x4.png").convert("RGB"))[::4, ::4]
    lut = {}
    for v in np.unique(still):
        lut[int(v)] = rgb_still[still == v][0]
    lut[SNOW] = np.array([78, 92, 128])
    pal = np.zeros((16, 3), np.uint8)
    for k, c in lut.items():
        pal[k] = c
    args.out.mkdir(parents=True, exist_ok=True)
    s = Snow()
    n = int(args.seconds * 50)
    x0, y0 = WIN_X0 - 30, WIN_Y0 - 4
    crop = (slice(y0, WIN_Y0 + WIN_H + 4), slice(x0, 384))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           f"{(384 - x0) * args.scale}x{(WIN_H + 8) * args.scale}", "-r", "50", "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(args.out / "snow.mp4")],
                          stdin=subprocess.PIPE)
    trail = None
    for f in range(n):
        pic = draw(still, s.step())[crop]
        img = pal[pic].repeat(args.scale, 0).repeat(args.scale, 1)
        ff.stdin.write(img.tobytes())
        if f in (100, 600):
            Image.fromarray(img).save(args.out / f"frame-{f}.png")
        if 300 <= f < 350:
            trail = img if trail is None else np.maximum(trail, img)
    ff.stdin.close()
    ff.wait()
    Image.fromarray(trail).save(args.out / "trail-1s.png")


if __name__ == "__main__":
    main()
