#!/usr/bin/env python3
"""Check captured uPic frames against expected picture indices.

Static mode: every frame must equal one expected 384x256 picture at stream rows 9-264,
with the rest of the 384x272 stream black. Reports per-frame mismatches and edge checks.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROW0 = 9


def load(path):
    return np.array(Image.open(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("expected", type=Path, help=".npy of 256x384 indices")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    exp = np.load(args.expected)
    files = sorted(args.frames.glob("*.png"))
    bad = []
    outside = 0
    for i, f in enumerate(files):
        a = load(f)
        pic = a[ROW0:ROW0 + 256]
        diff = int((pic != exp).sum())
        rest = int(a[:ROW0].any() or a[ROW0 + 256:].any())
        outside += rest
        if diff or rest:
            bad.append(dict(frame=i, file=f.name, pixels=diff, outside=rest))
    a = load(files[0])[ROW0:ROW0 + 256]
    edges = dict(left_column_equal=bool((a[:, 0] == exp[:, 0]).all()),
                 right_column_equal=bool((a[:, 383] == exp[:, 383]).all()),
                 top_row_equal=bool((a[0] == exp[0]).all()),
                 bottom_row_equal=bool((a[255] == exp[255]).all()),
                 left_stripes=a[1:4, 0:8].tolist(), right_stripes=a[1:4, 376:384].tolist())
    report = dict(frames=len(files), mismatched_frames=len(bad), first_bad=bad[:20],
                  frames_with_nonblack_outside=outside, edges=edges)
    print(json.dumps(report, indent=1))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
