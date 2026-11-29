#!/usr/bin/env python3
"""Export a verified uPic capture: lossless 50 fps clip (FFV1, RGB), an MP4 at 384x256
scaled x4 with nearest-neighbour pixels, a still, a contact sheet and zoom crops.

Each frame's colours come from the per-frame palette reconstructed by upic_check.py
(the VIC stream itself carries only palette indices).
"""

import argparse
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

ROW0 = 9
ZOOMS = {"fire": (112, 96, 280, 184), "window": (316, 10, 384, 162), "tree": (0, 0, 100, 180),
         "candles": (120, 26, 268, 64)}


def frames_rgb(files, palettes):
    for f, pal in zip(files, palettes):
        idx = np.array(Image.open(f))[ROW0:ROW0 + 256]
        yield pal[idx]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("palettes", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--still", type=int, default=1500, help="frame index for the still")
    parser.add_argument("--mp4-seconds", type=float, default=0, help="0 = whole capture")
    args = parser.parse_args()
    files = sorted(args.frames.glob("*.png"))
    pals = np.load(args.palettes)
    n = min(len(files), len(pals))
    files, pals = files[:n], pals[:n]
    args.output.mkdir(parents=True, exist_ok=True)
    w, h = 384, 256
    lossless = args.output / "fireplace-lossless.mkv"
    mp4 = args.output / "fireplace-x4.mp4"
    ff = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
          "-r", "50", "-i", "-"]
    p1 = subprocess.Popen(ff + ["-c:v", "ffv1", "-level", "3", "-pix_fmt", "bgr0", str(lossless)],
                          stdin=subprocess.PIPE)
    limit = n if not args.mp4_seconds else min(n, int(args.mp4_seconds * 50))
    p2 = subprocess.Popen(ff + ["-vf", "scale=1536:1024:flags=neighbor", "-c:v", "libx264", "-crf", "14",
                                "-preset", "slow", "-pix_fmt", "yuv444p", "-movflags", "+faststart",
                                str(mp4)], stdin=subprocess.PIPE)
    sheet = []
    for i, rgb in enumerate(frames_rgb(files, pals)):
        data = np.ascontiguousarray(rgb).tobytes()
        p1.stdin.write(data)
        if i < limit:
            p2.stdin.write(data)
        if i == min(args.still, n - 1):
            Image.fromarray(rgb).save(args.output / "still.png")
            Image.fromarray(rgb).resize((w * 4, h * 4), Image.NEAREST).save(args.output / "still-x4.png")
            for name, (x0, y0, x1, y1) in ZOOMS.items():
                Image.fromarray(rgb[y0:y1, x0:x1]).resize(((x1 - x0) * 6, (y1 - y0) * 6), Image.NEAREST).save(
                    args.output / f"zoom-{name}.png")
        if i % max(1, n // 16) == 0 and len(sheet) < 16:
            sheet.append(rgb)
    for p in (p1, p2):
        p.stdin.close()
        if p.wait():
            raise RuntimeError("ffmpeg failed")
    rows = [np.concatenate(sheet[r * 4:r * 4 + 4], 1) for r in range(len(sheet) // 4)]
    if rows:
        Image.fromarray(np.concatenate(rows, 0)).save(args.output / "contact.png")
    # 8 consecutive frames of the fire at x4, to show the motion
    seq = [pals[i][np.array(Image.open(files[i]))[ROW0:ROW0 + 256]][96:184, 112:280]
           for i in range(min(args.still, n - 8), min(args.still, n - 8) + 8)]
    strip = np.concatenate([np.concatenate(seq[:4], 1), np.concatenate(seq[4:], 1)], 0)
    Image.fromarray(strip).resize((strip.shape[1] * 3, strip.shape[0] * 3), Image.NEAREST).save(
        args.output / "zoom-fire-8frames.png")
    print(json.dumps(dict(frames=n, lossless=str(lossless), mp4=str(mp4), still=str(args.output / "still.png"))))


if __name__ == "__main__":
    main()
