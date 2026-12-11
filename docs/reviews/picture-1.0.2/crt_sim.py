"""Offline model of the c64stream 1.2.1 C64 Stream Effects shader (crt_effect.effect) for a still frame.

Point-sampled source texture, wide scanlines (2 bright + 2 gap rows per C64 line at a 4x virtual size),
9-tap blur, bloom with the (1.2, 1.0, 0.8) phosphor weighting and c / (1 + 0.3 c) tone map. Values are the
encoded (gamma) values the shader works on."""
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "art"))
import upic_scene as sc  # noqa: E402


def sample(img, u, v):
    h, w = img.shape[:2]
    x = np.clip((u * w).astype(int), 0, w - 1)
    y = np.clip((v * h).astype(int), 0, h - 1)
    return img[y, x]


def crt(src, strength=0.2, blur=0.25, bloom=0.4, factor=4, bright_rows=2, pre=None):
    img = src.astype(np.float64) / 255
    if pre is not None:
        img = pre(img)
    h, w = img.shape[:2]
    H, W = h * factor, w * factor
    v, u = (np.mgrid[0:H, 0:W] + 0.5)
    u, v = u / W, v / H
    if blur > 0:
        r = blur * 0.003
        taps = [(0, 0, .25), (r, 0, .125), (-r, 0, .125), (0, r, .125), (0, -r, .125),
                (r, r, .0625), (-r, -r, .0625), (-r, r, .0625), (r, -r, .0625)]
        col = sum(wt * sample(img, np.clip(u + du, 0, 1), np.clip(v + dv, 0, 1)) for du, dv, wt in taps)
    else:
        col = sample(img, u, v)
    if strength > 0:
        row = (v * H).astype(int) % factor
        col = np.where((row >= bright_rows)[..., None], col * (1 - strength), col)
    if bloom > 0:
        r = bloom * 0.003
        d = r * 0.707
        taps = [(r, 0, .12), (-r, 0, .12), (0, r, .12), (0, -r, .12), (d, d, .07), (-d, d, .07), (d, -d, .07), (-d, -d, .07)]
        b = col * 0.20 + sum(wt * sample(img, np.clip(u + du, 0, 1), np.clip(v + dv, 0, 1)) for du, dv, wt in taps)
        b = b * np.array([1.2, 1.0, 0.8])
        luma = col @ np.array([0.299, 0.587, 0.114])
        t = np.clip(luma, 0, 1)
        inten = t * t * (3 - 2 * t) * bloom * 2.0
        col = col + b * inten[..., None]
        col = col / (1 + col * 0.3)
        col = col + (b * bloom * 0.15) * (bloom * 0.2)      # lerp(c, c + b*s*0.15, s*0.2)
    return np.clip(col, 0, 1)


def perceived(out, factor=4):
    """Area average back to the C64 grid (what the eye integrates at viewing distance), linear light."""
    lin = sc.srgb_to_linear(out)
    h, w = lin.shape[0] // factor, lin.shape[1] // factor
    return lin.reshape(h, factor, w, factor, 3).mean((1, 3))


def report(src, out, masks=None):
    a = sc.oklab(sc.srgb_to_linear(src.astype(float) / 255))
    b = sc.oklab(perceived(out))
    Y = np.array([0.2126, 0.7152, 0.0722])
    ya = (sc.srgb_to_linear(src.astype(float) / 255) @ Y).mean()
    yb = (perceived(out) @ Y).mean()
    clip = float((out >= 0.999).any(-1).mean())
    res = dict(L_src=round(float(a[..., 0].mean()), 3), L_crt=round(float(b[..., 0].mean()), 3),
               Y_ratio=round(float(yb / ya), 3), da=round(float((b[..., 1] - a[..., 1]).mean()), 4),
               db=round(float((b[..., 2] - a[..., 2]).mean()), 4), clipped=round(clip, 4))
    if masks:
        for k, m in masks.items():
            res[k + "_dL"] = round(float((b[..., 0] - a[..., 0])[m].mean()), 3)
            res[k + "_dab"] = (round(float((b[..., 1] - a[..., 1])[m].mean()), 4), round(float((b[..., 2] - a[..., 2])[m].mean()), 4))
    return res


if __name__ == "__main__":
    import json
    src = np.array(Image.open(sys.argv[1]).convert("RGB"))
    for name, kw in json.loads(sys.argv[2]).items():
        print(name, report(src, crt(src, **kw)))
