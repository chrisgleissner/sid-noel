#!/usr/bin/env python3
"""Frame-to-frame fire-region differences in a uPic capture.

For every captured frame, count the fire-region pixels that differ from the previous
frame, and flag spikes (more than median + 6 x MAD). Each frame is also tagged as a
segment join when the engine's fire replay moved from the last frame of one segment to
the first frame of another. The report compares the join frames with the normal frames.
"""

import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art"))
import upic_build as ub  # noqa: E402
import upic_fire as uf  # noqa: E402

ROW0 = 9


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("check", type=Path, help="report.json written by upic_check.py --report")
    parser.add_argument("--scene", type=Path, default=ub.sc.OUT)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    meta = json.loads((args.scene / "scene.json").read_text())
    check = json.loads(args.check.read_text())
    offset = check["alignment"]["offset"]
    work = check.get("work_counters") or [offset + i for i in range(10 ** 7)]
    n_frames = len(meta["levels"])
    replay = ub.fire_sequence([tuple(j) if j else None for j in meta["jumps"]], n_frames, 400000,
                              start=meta.get("fire_start", 0))
    x0, y0, x1, y1 = meta["firebox"]
    files = sorted(args.frames.glob("*.png"))
    prev, diffs = None, []
    for f in files:
        a = np.array(Image.open(f))[ROW0:ROW0 + 256, x0:x1]
        diffs.append(-1 if prev is None else int((a != prev).sum()))
        prev = a
    d = np.array(diffs[1:], float)
    med = float(np.median(d))
    mad = float(np.median(np.abs(d - med))) or 1.0
    limit = med + 6 * mad
    joins, normal, spikes = [], [], []
    for i in range(1, len(files)):
        w = work[i]
        if work[i - 1] != w - 1:
            continue                      # a capture gap: no frame-to-frame difference
        is_join = replay[w - 1] % uf.SEGMENT == uf.SEGMENT - 1 and replay[w] % uf.SEGMENT == 0
        (joins if is_join else normal).append(diffs[i])
        if diffs[i] > limit:
            spikes.append(dict(frame=i, diff=diffs[i], join=bool(is_join), fire=[replay[w - 1], replay[w]]))
    report = dict(frames=len(files), median=med, mad=mad, spike_limit=limit,
                  normal=dict(count=len(normal), p99=float(np.percentile(normal, 99)), max=int(max(normal))),
                  joins=dict(count=len(joins), max=int(max(joins)) if joins else None,
                             mean=float(np.mean(joins)) if joins else None),
                  spikes=len(spikes), first_spikes=spikes[:20])
    print(json.dumps(report, indent=1))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
