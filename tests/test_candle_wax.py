"""Candle wax shading (art/upic_build.py shade_wax): a lit cylinder on the static wax tones, inside the bodies only."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art"))
import upic_build as ub  # noqa: E402
import upic_scene as sc  # noqa: E402


def flat_scene():
    """Dark wall (2) with flat light-neutral wax under each flame patch, 16 px wide and 18 rows tall."""
    idx = np.full((sc.H, sc.W), 2, np.uint8)
    for (cx, _), (_, _, _, py1) in zip(ub.CANDLE_CENTRES, sc.CANDLE_PATCHES):
        idx[py1:py1 + 18, cx - 8:cx + 8] = sc.LIGHT
    return idx


def test_shade_wax_changes_only_the_bodies_and_uses_the_wax_ramp():
    idx = flat_scene()
    out, bodies = ub.shade_wax(idx)
    inside = np.zeros(idx.shape, bool)
    for x0, y0, x1, y1 in bodies:
        assert x1 - x0 == 16 and y1 - y0 == 18
        inside[y0:y1, x0:x1] = True
    assert (out[~inside] == idx[~inside]).all()
    assert set(np.unique(out[inside])) <= set(ub.WAX_RAMP)


def test_shade_wax_is_a_lit_cylinder():
    out, bodies = ub.shade_wax(flat_scene())
    L = sc.oklab(sc.srgb_to_linear(np.array([[176, 113, 68], [129, 71, 34], [70, 37, 18]]) / 255.0))[:, 0]
    tone = {e: L[k] for k, e in enumerate(ub.WAX_RAMP)}
    light = np.vectorize(tone.get)
    for x0, y0, x1, y1 in bodies:
        body = light(out[y0:y1, x0:x1])
        cols = body.mean(0)
        mid = (x1 - x0) // 2
        lit, left, right = cols[mid - 2:mid + 2].mean(), cols[:2].mean(), cols[-2:].mean()
        assert lit > max(left, right) + 0.02                               # both edges darker than the lit stripe
        assert lit > min(left, right) + 0.08                               # the side away from the fire darker still
        assert (out[y0, x0 + 2:x1 - 2] == sc.LIGHT).all()                 # glowing rim under the flame
        assert body[:3].mean() > body[-3:].mean()                          # darker foot


def test_candle_frames_join_the_still_without_a_seam():
    """Every stored candle frame equals the still on the rectangle's border ring and on the wax (wick row and
    below), so neither the stamped rectangle nor the wax flickers (art/out/upic from art/upic_build.py)."""
    import json
    out = ROOT / "art/out/upic"
    still = np.load(out / "scene.indices.npy")
    frames = np.load(out / "candles.npy")
    rects = json.loads((out / "scene.json").read_text())["candle_rects"]
    for (cx, cy), (x0, y0, x1, y1), fr in zip(ub.CANDLE_CENTRES, rects, frames):
        s = still[y0:y1, x0:x1]
        ring = np.ones(s.shape, bool)
        ring[1:-1, 1:-1] = False
        ring[cy + 5 - y0:] = True
        assert (fr[:, ring] == s[ring]).all()
        mask = ub.candle_mask(y1 - y0, x1 - x0, cx - x0, cy + 5 - y0)
        assert (fr[:, mask == 0] == s[mask == 0]).all()
