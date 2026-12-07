"""Palette leaks in a scene still: needle green (5) outside the tree's foliage, flame entries (8-11) outside the
fire, candle flames and bauble glints, snow grey (3) inside the room, firelight (7) away from the fire."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "art"))
import upic_scene as sc  # noqa: E402

d = Path(sys.argv[1])
idx = np.load(d / "scene.indices.npy")
meta = json.loads((d / "scene.json").read_text())
H, W = idx.shape
yy, xx = np.mgrid[0:H, 0:W]
tree_box = sc.rect_mask(sc.TREE)
throw_chair = sc.rect_mask((0, 150, 60, 256))
fire = sc.rect_mask(sc.FIREBOX)
candles = np.zeros((H, W), bool)
for x0, y0, x1, y1 in meta["candle_rects"]:
    candles[y0:y1, x0:x1] = True
glints = np.zeros((H, W), bool)
for bx, by in sc.BAUBLES:
    glints[by - 3:by + 2, bx:bx + 5] = True
win = sc.rect_mask(sc.WINDOW)
out = {
    "green_outside_tree_box": int(((idx == 5) & ~tree_box).sum()),
    "green_on_throw_or_left_chair": int(((idx == 5) & throw_chair).sum()),
    "flame_outside_fire_candles_glints": int((np.isin(idx, sc.FIRE) & ~fire & ~candles & ~glints).sum()),
    "snow_grey_in_room": int(((idx == 3) & ~win).sum()),
    "firelight_outside_near": int(((idx == 7) & ~fire & ~(np.hypot((xx - 194.5) / 1.3, yy - 167) < 120)).sum()),
}
print(json.dumps(out))
