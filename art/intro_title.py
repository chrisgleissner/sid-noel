#!/usr/bin/env python3
"""Render the opening title into a 384x256 index bitmap at C64 resolution (art/out/intro/title.png).

The title is set in EB Garamond (SIL Open Font License), rasterised at 8x and reduced to pixel coverage.
Each line uses two colours, as a C64 picture would: the full colour where a pixel is mostly covered and a
darker edge colour where it is partly covered. capture/intro.py composites the bitmap during the fade-in.
Index 0 is transparent; 1-2 are the title's edge and body, 3-4 the subtitle's.
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, SS = 384, 256, 8
FONT_DIR = Path("/usr/share/fonts/truetype/ebgaramond")
TITLE = ("SID Noël", "EBGaramond12-Regular.ttf", 30, 0)
SUBTITLE = ("CHRISTMAS AFTER DARK", "EBGaramond08-Regular.ttf", 9, 2.6)
OUT = Path(__file__).resolve().parent / "out/intro/title.png"


def coverage(text, font_file, px, tracking, path=FONT_DIR):
    """Coverage 0..1 of one line at C64 resolution, cropped to its ink."""
    font = ImageFont.truetype(str(path / font_file), px * SS)
    widths = [font.getlength(c) for c in text]
    width = int(sum(widths) + tracking * SS * (len(text) - 1)) + 4 * SS
    img = Image.new("L", (width + (-width) % SS, 3 * px * SS), 0)
    d = ImageDraw.Draw(img)
    x = 2 * SS
    for c, w in zip(text, widths):
        d.text((x, px * SS), c, fill=255, font=font, anchor="ls")
        x += w + tracking * SS
    a = np.asarray(img, np.float32) / 255
    a = a[: a.shape[0] // SS * SS].reshape(a.shape[0] // SS, SS, a.shape[1] // SS, SS).mean(axis=(1, 3))
    ys, xs = np.nonzero(a > 0.02)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def levels(cov, body, edge):
    out = np.zeros(cov.shape, np.uint8)
    out[cov >= 0.22] = edge
    out[cov >= 0.55] = body
    return out


def build(path=FONT_DIR):
    pic = np.zeros((H, W), np.uint8)
    t = levels(coverage(*TITLE, path=path), 2, 1)
    s = levels(coverage(*SUBTITLE, path=path), 4, 3)
    gap = 9
    top = (H - (t.shape[0] + gap + s.shape[0])) // 2 - 10
    for img, y in ((t, top), (s, top + t.shape[0] + gap)):
        x = (W - img.shape[1]) // 2
        pic[y:y + img.shape[0], x:x + img.shape[1]] = img
    return pic


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    pic = build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    img = Image.fromarray(pic, "P")
    img.putpalette([4, 3, 3, 104, 53, 24, 253, 211, 118, 69, 39, 17, 146, 76, 34] + [0] * (3 * 251))
    img.save(args.out)
    print(args.out, int((pic > 0).sum()), "pixels")


if __name__ == "__main__":
    main()
