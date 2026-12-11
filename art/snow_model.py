#!/usr/bin/env python3
"""Reference model of the window snow in native/upic/effects.s, in the engine's integer arithmetic.

The 6502 routine and this model must agree bit for bit (tests/test_snow_model.py runs both). The model also
renders previews of the window, so the motion can be judged before a hardware capture.

Physics, in screen units (pixels of the near layer, frames of 1/50 s):
  - Snowflakes reach their terminal velocity within a fraction of a second and have a very small Stokes
    number, so they follow the air: a flake's horizontal velocity is the local wind plus its own flutter,
    and its fall speed is constant per flake (about 1 m/s, varied by up to 50 % for size and shape).
  - The wind is a slowly varying mean (a new target every 2 to 4.5 s, approached with a 1.3 s time constant)
    plus eddies: a travelling sine field over the window that the mean wind carries along (Taylor's frozen
    turbulence) and that also evolves by itself at a speed that changes at every gust, so the motion has no
    period. In gusty weather the eddies also push the flakes up and down a little (swirls); in calm weather
    the eddies are halved.
  - Each flake flutters (tumbling plates and aggregates swing from side to side) with its own phase and a
    period of 0.9 to 1.7 s.
  - Weather changes over minutes: every 82-245 s new targets for the snow density (25-92 % of the flakes),
    the mean breeze (-7..15) and the gustiness (gust spread 6..31), approached with an 82 s time constant.
    Flakes join or leave only at the top and the bottom of the window, so heavier and lighter spells come and
    go gradually. The music biases the density target a little: art/snow_weather.py derives a mood value
    (0-15) per 1,024 frames of the cycle from the music's loudness and activity, smoothed over minutes, and
    it adds 0-60 to the target while chance adds 0-111.
  - Four depth layers. Haze and far flakes, which move less than half a pixel per frame, are stepped every
    other frame (alternate flakes on alternate frames) by two frames' worth, which looks the same and halves
    their cost. Apparent motion scales with 1/distance, so fall speed, wind drift, eddy drift and
    flutter are scaled by the same factor per layer (haze 1/8, far 1/4, mid 1/2, near 1), and an eddy of a
    given physical size looks smaller further away. Distant flakes land on the ground behind the firs, higher in the picture (LAND_BASE). Haze flakes are single pixels in a dim colour (palette
    entry 3) and, like far flakes, fall behind the firs; mid (1x2) and near flakes fall in front of them.
    Near flakes are 2x2 with a dim one-row tail above (motion blur of the fastest flakes).
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np

WIN_X0, WIN_Y0, WIN_W, WIN_H = 318, 12, 66, 148
FLAKES = 104
LAYER_FIRST = (0, 44, 76, 92)          # haze 0-43, far 44-75, mid 76-91, near 92-103: more in the distance
DEPTH_SHIFT = (3, 2, 1, 0)             # apparent motion: haze 1/8, far 1/4, mid 1/2, near 1
HALF_RATE = (True, True, False, False)  # haze and far flakes move every other frame, by two frames' worth
STEP_SHIFT = (2, 1, 1, 0)              # DEPTH_SHIFT less one for the half-rate layers
EDDY_SHIFT = (4, 3, 2, 1)              # eddy field wavenumber in each layer
SPEED_BASE = (0x40, 0x80, 0x80, 0x100)  # fall speed in 1/256 px per step (two frames for haze and far)
SPEED_MASK = (0x1F, 0x3F, 0x3F, 0x7F)   # + random 0..mask
# Landing row in the window: the ground behind the firs projects higher in the picture than the ground in
# front of them (the tree bases are at about row 122), so distant flakes land among the trees and never
# reappear below the trunks; flakes in front of the trees land anywhere on the visible ground (122-147).
# Row = base + (r & 15) + (r >> 5 if mid) for a random byte r: haze 100-115, far 106-121, mid 122-144.
LAND_BASE = (100, 106, 122, 148)
LAND_LOW = (15, 15, 15, 0)
LAND_HIGH = (0, 0, 7, 0)
AMPLITUDE = 12                         # sine table: wind units (1/64 px per frame, near layer)
GLASS_LO, FIR, HAZE, SNOW = 14, 0, 3, 15
CALM_BELOW, SWIRL_FROM = 14, 18        # gustiness thresholds
CYCLE_FRAMES = 137292                  # frames of build/cycle.reu (release 1.0.2, 2026-12-10)
SAVE_MAX = 180


def layer_of(i):
    return 3 if i >= LAYER_FIRST[3] else 2 if i >= LAYER_FIRST[2] else 1 if i >= LAYER_FIRST[1] else 0


RANK = [((i - LAYER_FIRST[layer_of(i)]) * 157) & 0xFF for i in range(FLAKES)]   # active while rank < density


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


class Snow:
    def __init__(self, weather=None, frames_left=CYCLE_FRAMES, seed=(0xC5, 0x37, 0x91, 0x5E)):
        self.lx = int.from_bytes(bytes(seed), "little")
        self.lx_out = 0
        self.sin = sine_table()
        self.mood = list(weather) if weather is not None else [8] * 131
        self.frames_left = frames_left
        self.x = [0] * FLAKES          # 8.8, high byte 0..WIN_W-1
        self.y = [0] * FLAKES          # 8.8, high byte 0..WIN_H-1; WIN_H = parked below the window
        self.vy = [0] * FLAKES
        self.land = [0] * FLAKES
        self.ph = [0] * FLAKES
        self.dph = [0] * FLAKES
        self.wind = 0                  # 16-bit two's complement, high byte in 1/64 px per frame
        self.wind_t = 0
        self.gust_timer = 100
        self.eddy = 0
        self.tick = 0
        self.eddy_t = 0
        self.eddy_rate = 0x80
        self.den, self.den_t = 160 << 8, 160          # weather: 8.8 values and 8-bit targets (two's complement)
        self.wb, self.wb_t = 5 << 8, 5
        self.gu, self.gu_t = 14 << 8, 14
        self.weather_timer = 1500
        self.parity = 0
        for i in reversed(range(FLAKES)):
            self.spawn(i)
            self.y[i] = (self.scale(self.rand(), self.land[i]) << 8) | (self.y[i] & 0xFF)
        for i in range(FLAKES):
            if RANK[i] >= self.den >> 8:
                self.y[i] = (WIN_H << 8) | (self.y[i] & 0xFF)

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
        r2 = self.rand()
        self.land[i] = LAND_BASE[lay] + (r2 & LAND_LOW[lay]) + ((r2 >> 5) & LAND_HIGH[lay])
        self.dph[i] = (3 + (r >> 6)) << HALF_RATE[lay]

    @staticmethod
    def ease(v, target, signed_values=False):
        """v (16-bit 8.8) += (target * 256 - v) >> 8, applied every 16th frame (time constant 82 s). Density
        and gustiness are unsigned (the difference needs 9 bits); the breeze is signed."""
        if signed_values:
            v_s = v - 0x10000 if v & 0x8000 else v
            d = ((signed(target) << 8) - v_s) >> 8
        else:
            d = ((target << 8) - v) >> 8
        return (v + d) & 0xFFFF

    def step(self):
        """One frame: weather, wind, eddies, every flake. Returns the drawn pixels as (x, y, colour, mode)."""
        self.frames_left = self.frames_left - 1 if self.frames_left > 1 else CYCLE_FRAMES
        self.weather_timer = (self.weather_timer - 1) & 0xFFFF
        if self.weather_timer == 0:
            self.weather_timer = 4096 + (self.rand() << 5)
            self.den_t = 64 + 4 * self.mood[self.frames_left >> 10] + self.scale(self.rand(), 112)
            self.wb_t = (self.scale(self.rand(), 23) - 7) & 0xFF
            self.gu_t = 6 + self.scale(self.rand(), 26)
        if self.weather_timer & 15 == 0:
            self.den = self.ease(self.den, self.den_t)
            self.wb = self.ease(self.wb, self.wb_t, signed_values=True)
            self.gu = self.ease(self.gu, self.gu_t)
        gu = self.gu >> 8
        self.gust_timer = (self.gust_timer - 1) & 0xFF
        if self.gust_timer == 0:
            self.gust_timer = (self.rand() >> 1) + 100
            self.wind_t = ((self.wb >> 8) + self.scale(self.rand(), gu) - (gu >> 1)) & 0xFF
            self.eddy_rate = 0x40 + (self.rand() & 0x7F)
            if (self.rand() & 63) == 0 and -64 <= signed(self.wind_t) < 64:   # 1 gust in 64: twice the target
                self.wind_t = (self.wind_t << 1) & 0xFF
        d = ((self.wind_t << 8) - self.wind) & 0xFFFF
        d = (d - 0x10000 if d & 0x8000 else d) >> 6
        self.wind = (self.wind + d) & 0xFFFF
        w = signed(self.wind >> 8)
        self.eddy = (self.eddy + w) & 0xFFFF
        self.tick += self.eddy_rate
        if self.tick > 0xFF:
            self.tick &= 0xFF
            self.eddy_t = (self.eddy_t + 1) & 0xFF
        e = self.eddy
        off = (e >> 8, e >> 8, (e >> 7) & 0xFF, (e >> 6) & 0xFF)
        den = self.den >> 8
        self.parity ^= 1
        pixels = []
        for i in reversed(range(FLAKES)):
            lay = layer_of(i)
            if HALF_RATE[lay] and (i ^ self.parity) & 1:   # not this flake's frame: drawn where it is
                if self.y[i] >> 8 < WIN_H:
                    pixels += flake_pixels(self.x[i] >> 8, self.y[i] >> 8, lay)
                continue
            if self.y[i] >> 8 >= WIN_H:                  # parked: rejoin at the top when the density allows
                if RANK[i] < den:
                    self.spawn(i)
                continue
            ds = STEP_SHIFT[lay]
            xh, yh = self.x[i] >> 8, self.y[i] >> 8
            k = (xh + (yh >> 1) - off[lay]) & 0xFF
            k = ((k << EDDY_SHIFT[lay]) + self.eddy_t) & 0xFF
            self.ph[i] = (self.ph[i] + self.dph[i]) & 0xFF
            g = self.sin[k] if gu >= CALM_BELOW else (signed(self.sin[k]) >> 1) & 0xFF
            h = signed((self.wind >> 8) + g + self.sin[self.ph[i]] & 0xFF) >> ds
            v = self.vy[i]
            if gu >= SWIRL_FROM:
                v += 4 * (signed(self.sin[(k + 64) & 0xFF]) >> ds)
            y = (self.y[i] + v) & 0xFFFF
            if y >> 8 >= self.land[i]:                   # landed (or lifted above the window)
                if RANK[i] < den:
                    self.spawn(i)
                else:
                    self.y[i] = (WIN_H << 8) | (y & 0xFF)
                continue
            self.y[i] = y
            x = (self.x[i] + 4 * h) & 0xFFFF
            if x >> 8 >= WIN_W:
                x = (x + (WIN_W << 8 if x & 0x8000 else -(WIN_W << 8))) & 0xFFFF
            self.x[i] = x
            pixels += flake_pixels(x >> 8, y >> 8, lay)
        return pixels


# Draw modes: which picture entries a pixel may replace.
MAY = {"haze": {GLASS_LO}, "back": {GLASS_LO, SNOW}, "front": {FIR, GLASS_LO, SNOW}, "tail": {FIR, GLASS_LO}}


def flake_pixels(xh, yh, lay):
    """(x, y, colour, mode) of one flake, in drawing order."""
    if lay == 0:
        return [(xh, yh, HAZE, "haze")]
    if lay == 1:
        return [(xh, yh, SNOW, "back")]
    if lay == 2:
        return [(xh, yh, SNOW, "front"), (xh, yh + 1, SNOW, "front")]
    return [(xh, yh - 1, HAZE, "tail"), (xh + 1, yh - 1, HAZE, "tail"),
            (xh, yh, SNOW, "front"), (xh + 1, yh, SNOW, "front"),
            (xh + 1, yh + 1, SNOW, "front"), (xh, yh + 1, SNOW, "front")]


def low_tables(mood):
    """The snow's tables for the REU low block ($0c00-$0fff): offset -> bytes (native/upic/effects.s)."""
    mood = bytes(mood)
    assert len(mood) == CYCLE_FRAMES // 1024 + 1 and max(mood) <= 15
    return {0x100: bytes(sine_table()), 0x200: mood, 0x290: bytes(RANK)}


def draw(still, pixels):
    """Apply one frame's flake pixels to a copy of the 384x256 index picture, as plot_snow does."""
    pic = still.copy()
    for x, y, colour, mode in pixels:
        row, col = WIN_Y0 + y, WIN_X0 + x
        if not WIN_Y0 <= row < WIN_Y0 + WIN_H or col >= 384:
            continue
        if pic[row, col] in MAY[mode]:
            pic[row, col] = colour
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
    lut[HAZE] = np.array([39, 45, 62])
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
