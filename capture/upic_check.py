#!/usr/bin/env python3
"""Verify a uPic scene capture frame by frame and reconstruct each frame's palette.

The VIC stream carries colour indices, so the check is exact:
  - every pixel outside the animated areas equals the packaged still;
  - the fire columns equal one of the packaged fire frames (no torn update);
  - each candle patch equals one of its packaged frames;
  - lamp pixels hold a lamp, off or glint index;
  - window pixels equal the still, or the snow index where the still shows the outdoor scene;
  - the fire frame sequence matches a replay of the engine's PRNG (no dropped or repeated
    work frame), which also gives each frame's work counter for the palette.
"""

import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art"))
import upic_build as ub  # noqa: E402

ROW0 = 9


def load_frames(directory, limit=None):
    files = sorted(Path(directory).glob("*.png"))
    if limit:
        files = files[:limit]
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("--scene", type=Path, default=ub.sc.OUT)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--palettes", type=Path, help="write per-frame palettes (.npy, frames x 16 x 3)")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    meta = json.loads((args.scene / "scene.json").read_text())
    still = np.load(args.scene / "scene.indices.npy")
    fire = np.load(args.scene / "fire.indices.npy")
    bx0, fy0, bx1, fy1 = meta["firebox"]
    n_frames = len(fire)
    # fire region mask from the column table
    fire_mask = np.zeros_like(still, bool)
    for col, y, n in meta["fire_columns"]:
        fire_mask[y:y + n, 2 * col:2 * col + 2] = True
    fm_local = fire_mask[fy0:fy1, bx0:bx1]
    fire_keys = {}
    canon = np.zeros(n_frames, int)          # identical packaged frames share one id
    for t in range(n_frames):
        canon[t] = fire_keys.setdefault(fire[t][fm_local].tobytes(), t)
    # candles: recompute packaged frames from the REU? keep the set of observed-legal patches
    candle_masks = []
    for x0, y0, x1, y1 in meta["candle_rects"]:
        m = np.zeros_like(still, bool)
        m[y0:y1, x0:x1] = True
        candle_masks.append((m, (x0, y0, x1, y1)))
    candle_sets = load_candle_frames(args.scene, meta)
    lamp_mask = np.zeros_like(still, bool)
    for y, x in meta["lamps"]:
        lamp_mask[y, x] = True
    wx0, wy0, wx1, wy1 = meta["window"]
    win_mask = np.zeros_like(still, bool)
    win_mask[wy0:wy1, wx0:wx1] = True
    static = ~(fire_mask | lamp_mask | win_mask)
    for m, _ in candle_masks:
        static &= ~m
    lamp_ok = {12, 13, meta_lamp_dim(meta), 11}
    outdoor = np.isin(still, [14, 15])

    files = load_frames(args.frames, args.limit)
    seq, bad = [], []
    snow_pixels = []
    for i, f in enumerate(files):
        a = np.array(Image.open(f))
        pic = a[ROW0:ROW0 + 256]
        problems = {}
        if a[:ROW0].any() or a[ROW0 + 256:].any():
            problems["outside"] = 1
        d = int((pic[static] != still[static]).sum())
        if d:
            problems["static"] = d
        key = pic[fy0:fy1, bx0:bx1][fm_local].tobytes()
        fid = fire_keys.get(key, -1)
        if fid < 0:
            problems["fire"] = 1
        seq.append(fid)
        for k, (m, (x0, y0, x1, y1)) in enumerate(candle_masks):
            if pic[y0:y1, x0:x1].tobytes() not in candle_sets[k]:
                problems[f"candle{k}"] = 1
        lv = set(np.unique(pic[lamp_mask]).tolist())
        if not lv <= lamp_ok:
            problems["lamps"] = sorted(lv - lamp_ok)
        w = pic[win_mask]
        sw = still[win_mask]
        ok = (w == sw) | ((w == 15) & np.isin(sw, [14, 15]))
        if not ok.all():
            problems["window"] = int((~ok).sum())
        snow_pixels.append(int(((pic != still) & win_mask & outdoor).sum()))
        if problems:
            bad.append(dict(frame=i, **problems))
    # align with the engine's fire replay
    replay = ub.fire_sequence([tuple(j) if j else None for j in meta["jumps"]], n_frames, 400000,
                              start=meta.get("fire_start", 0))
    align = align_sequence(seq, [int(canon[r]) for r in replay])
    report = dict(frames=len(files), bad_frames=len(bad), first_bad=bad[:30],
                  fire_unmatched=sum(1 for s in seq if s < 0), alignment=align,
                  snow_changed_pixels_mean=float(np.mean(snow_pixels)) if snow_pixels else 0,
                  distinct_fire_frames=len(set(s for s in seq if s >= 0)))
    if align.get("offset") is not None and args.palettes:
        pals = frame_palettes(meta, align["offset"], len(files), replay)
        np.save(args.palettes, pals)
        report["palettes"] = str(args.palettes)
    print(json.dumps(report, indent=1))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")


def meta_lamp_dim(meta):
    import upic_scene as sc
    return sc.ROOM[2]


def load_candle_frames(scene, meta):
    """Candle patches as packed in the REU image, unpacked back to index arrays."""
    data = np.load(scene / "candles.npy") if (scene / "candles.npy").exists() else None
    sets = []
    for k in range(len(meta["candle_rects"])):
        sets.append({fr.tobytes() for fr in data[k]} if data is not None else set())
    return sets


def align_sequence(seq, replay):
    """Find the work counter of the first captured frame; count disagreements."""
    good = [(i, s) for i, s in enumerate(seq) if s >= 0]
    if len(good) < 50:
        return dict(offset=None)
    probe = [s for _, s in good[:40]]
    first_i = good[0][0]
    starts = [k for k in range(len(replay) - len(seq)) if replay[k] == probe[0]]
    best = None
    for k in starts:
        base = k - first_i
        if base < 0:
            continue
        if all(replay[base + i] == s for i, s in good[:40]):
            mism = sum(1 for i, s in good if replay[base + i] != s)
            if best is None or mism < best[1]:
                best = (base, mism)
                if mism == 0:
                    break
    if best is None:
        return dict(offset=None)
    return dict(offset=best[0], mismatches=best[1], compared=len(good))


def frame_palettes(meta, offset, count, replay):
    base = np.array(meta["base_palette"], np.uint8)
    fire_pal = np.array(meta["fire_palette"], np.uint8)
    lamp_pal = np.array(meta["lamp_palette"], np.uint8)
    out_pal = np.array(meta["outdoor_palette"], np.uint8)
    levels = np.array(meta["levels"])
    pals = np.repeat(base[None], count, 0)
    for i in range(count):
        w = offset + i
        pals[i, 7:12] = fire_pal[levels[replay[w]]]
        pals[i, 12:14] = lamp_pal[(2 * (w + 1)) & 255]
        pals[i, 14:16] = out_pal[((w + 1) >> 8) & 255]
    return pals


if __name__ == "__main__":
    main()
