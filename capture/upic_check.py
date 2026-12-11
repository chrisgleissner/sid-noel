#!/usr/bin/env python3
"""Verify a uPic scene capture frame by frame and reconstruct each frame's palette.

The VIC stream carries colour indices, so the check is exact:
  - every pixel outside the animated areas equals the packaged still;
  - the fire columns equal one of the packaged fire frames (no torn update);
  - each candle patch equals one of its packaged frames;
  - lamp pixels hold a lamp or the off index (the glint index is still accepted);
  - window pixels equal the still, or the snow index where the still shows the outdoor scene (the sky,
    or the firs, which mid and near flakes pass in front of), or the dim haze index (3) of distant flakes
    and near-flake tails over the sky or the firs;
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
    parser.add_argument("--strict", action="store_true",
                        help="fail unless every frame passes the pixel checks and fire replay without gaps")
    args = parser.parse_args()
    if args.strict and args.limit is not None:
        parser.error("--strict requires checking the entire capture")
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
    outdoor = np.isin(still, [0, 14, 15]) & win_mask           # sky (14, 15) and firs (0) behind the glass
    firs = (still == 0) & win_mask

    files = load_frames(args.frames, args.limit)
    seq, bad = [], []
    snow_pixels = []
    fir_snow = []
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
        ok = window_ok(w, sw)
        if not ok.all():
            problems["window"] = int((~ok).sum())
        snow_pixels.append(int(((pic != still) & outdoor).sum()))
        fir_snow.append(int(((pic == 15) & firs).sum()))
        if problems:
            bad.append(dict(frame=i, **problems))
    # align with the engine's fire replay
    replay = ub.fire_sequence([tuple(j) if j else None for j in meta["jumps"]], n_frames, 400000,
                              start=meta.get("fire_start", 0))
    align = align_sequence(seq, [int(canon[r]) for r in replay])
    work = align.pop("work", None)
    report = dict(frames=len(files), bad_frames=len(bad), first_bad=bad[:30],
                  fire_unmatched=sum(1 for s in seq if s < 0), alignment=align, work_counters=work,
                  snow_changed_pixels_mean=float(np.mean(snow_pixels)) if snow_pixels else 0,
                  snow_on_firs_pixels_mean=float(np.mean(fir_snow)) if fir_snow else 0,
                  distinct_fire_frames=len(set(s for s in seq if s >= 0)))
    clean = (work is not None and not (bad or align["mismatches"] or align["gaps"])
             and align["compared"] == len(files))
    if work is not None and args.palettes and (clean or not args.strict):
        pals = frame_palettes(meta, work, replay)
        np.save(args.palettes, pals)
        report["palettes"] = str(args.palettes)
    print(json.dumps({k: v for k, v in report.items() if k != "work_counters"}, indent=1))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n")
    return int(args.strict and not clean)


def meta_lamp_dim(meta):
    import upic_scene as sc
    return meta.get("led_off", sc.LAMP_OFF)


def load_candle_frames(scene, meta):
    """Candle patches as packed in the REU image, unpacked back to index arrays."""
    data = np.load(scene / "candles.npy") if (scene / "candles.npy").exists() else None
    sets = []
    for k in range(len(meta["candle_rects"])):
        sets.append({fr.tobytes() for fr in data[k]} if data is not None else set())
    return sets


def align_sequence(seq, replay, max_gap=400):
    """Work counter of every captured frame. The capture can drop whole frames (UDP
    gaps), so after a mismatch the counter may advance by up to max_gap. Returns the
    first offset, the number of frames that fit the replay exactly, the gaps found and
    the per-frame work counters."""
    good = [(i, s) for i, s in enumerate(seq) if s >= 0]
    if len(good) < 50:
        return dict(offset=None)
    first_i = good[0][0]
    probe = [s for _, s in good[:40]]
    base = None
    for k in range(len(replay) - len(seq) - max_gap):
        if replay[k] == probe[0] and k - first_i >= 0 and all(
                replay[k - first_i + i] == s for i, s in good[:40]):
            base = k - first_i
            break
    if base is None:
        return dict(offset=None)
    work = [None] * len(seq)
    shift, gaps, mism = 0, [], 0
    for i, s in enumerate(seq):
        if s < 0:
            work[i] = base + shift + i
            continue
        if replay[base + shift + i] != s:
            for g in range(1, max_gap):
                ahead = [(j, t) for j, t in enumerate(seq[i:i + 8], i) if t >= 0]
                if all(replay[base + shift + g + j] == t for j, t in ahead):
                    gaps.append(dict(frame=i, skipped=g))
                    shift += g
                    break
            else:
                mism += 1
        work[i] = base + shift + i
    return dict(offset=base, mismatches=mism, compared=len(good), gaps=gaps,
                skipped_frames=shift, work=work)


def window_ok(w, sw):
    """Per window pixel: the captured index w is the still's sw, snow (15) over the firs, the sky or other
    snow, or dim haze and near-flake tails (3) over the sky or the firs (art/snow_model.py MAY)."""
    return (w == sw) | ((w == 15) & np.isin(sw, [0, 14, 15])) | ((w == 3) & np.isin(sw, [0, 14]))


def frame_palettes(meta, work, replay):
    base = np.array(meta["base_palette"], np.uint8)
    fire_pal = np.array(meta["fire_palette"], np.uint8)
    lamp_pal = np.array(meta["lamp_palette"], np.uint8)
    out_pal = np.array(meta["outdoor_palette"], np.uint8)
    levels = np.array(meta["levels"])
    room_pal = np.array(meta["room_palette"], np.uint8) if "room_palette" in meta else None
    room_levels = np.array(meta.get("room_levels", meta["levels"]))
    burn = np.array(meta.get("fire_burn", [0] * 128))
    span = meta.get("fire_burn_span", 0)
    pals = np.repeat(base[None], len(work), 0)
    for i in range(len(work)):
        w = work[i]
        level = min(63, max(0, levels[replay[w]] + burn[(w >> 9) & 127] - span))
        pals[i, 7:12] = fire_pal[level]
        if room_pal is not None:                                   # entries 4-7 from the smoothed level (1.0.2)
            rl = min(63, max(0, room_levels[replay[w]] + burn[(w >> 9) & 127] - span))
            pals[i, 4:8] = room_pal[rl]
        pals[i, 12:14] = lamp_pal[(w + 1) % len(lamp_pal)]          # one LED step every frame (1.0.2)
        pals[i, 14:16] = out_pal[((w + 1) >> 8) & 255]
    return pals


if __name__ == "__main__":
    sys.exit(main())
