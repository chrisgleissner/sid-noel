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


def test_shade_wax_changes_only_the_bodies_and_uses_the_wax_tones():
    idx = flat_scene()
    out, bodies = ub.shade_wax(idx)
    inside = np.zeros(idx.shape, bool)
    for (cx, cy), (x0, y0, x1, y1) in zip(ub.CANDLE_CENTRES, bodies):
        assert x1 - x0 == 16 and y1 - y0 == 18
        inside[cy + 5:y1, x0:x1] = True                                    # from the row under the wick
    assert (out[~inside] == idx[~inside]).all()
    assert set(np.unique(out[inside])) <= set(ub.WAX_RAMP) | set(ub.WAX_POOL) | {2}   # 2: the outline


def test_shade_wax_is_a_lit_cylinder():
    """Round 3 (realism review 2, item 1): bands across the body, a lit top, a darker foot, an outline."""
    out, bodies = ub.shade_wax(flat_scene())
    # lightness of the wax tones as the C64U shows them at a middle fire level: lit, mid, shade, outline (entry 2)
    L = sc.oklab(sc.srgb_to_linear(np.array([[248, 137, 35], [218, 103, 36], [131, 56, 12], [41, 28, 16]]) / 255.0))[:, 0]
    tone = {e: L[k] for k, e in enumerate(ub.WAX_RAMP + [2])}
    light = np.vectorize(tone.get)
    fire_x = (sc.FIREBOX[0] + sc.FIREBOX[2]) / 2
    for (cx, cy), (x0, y0, x1, y1) in zip(ub.CANDLE_CENTRES, bodies):
        top = cy + 5
        body = light(out[top + 2:y1, x0:x1])
        mid = out[(top + y1) // 2, x0:x1]
        assert (out[top + 2:y1, [x0, x1 - 1]] == 2).all()                 # outline on both sides
        assert {2, ub.WAX_RAMP[1], ub.WAX_RAMP[0]} <= set(mid.tolist())   # three tones across at mid height
        assert (mid == ub.WAX_RAMP[1]).sum() >= 3                          # a wide mid-tone band
        assert body[:4].mean() > body[-3:].mean() + 0.05                   # lit top, darker foot
        assert (out[top, x0 + 2:x1 - 2] != 2).all() and (out[top, [x0, x1 - 1]] == 2).all()   # lit rim, cut corners
        assert list(out[top, cx - 1:cx + 2]) == ub.WAX_POOL                # molten pool under the wick
        cols = body.mean(0)
        half = (x1 - x0) // 2
        near, far = (cols[half:], cols[:half]) if fire_x > cx + 10 else (cols[:half], cols[half:])
        if abs(fire_x - cx) > 10:
            assert near.mean() > far.mean() + 0.03                         # lit from the fire's side


def test_candle_frames_join_the_still_without_a_seam():
    """Every stored candle frame equals the still on the rectangle's border ring and on the wax (wick row and
    below), so neither the stamped rectangle nor the wax flickers (art/out/upic from art/upic_build.py)."""
    import json
    out = ROOT / "art/out/upic"
    still = np.load(out / "scene.indices.npy")
    frames = np.load(out / "candles.npy")
    rects = json.loads((out / "scene.json").read_text())["candle_rects"]
    for (cx, cy), (x0, y0, x1, y1), fr in zip(ub.CANDLE_CENTRES, rects, frames):
        # the mask and the border ring belong to the full candle rectangle; fix C stores only the rows and byte
        # columns of it that change, so cut them to the stored rectangle
        fx0 = (cx + ub.CANDLE_RECT[0]) & ~1
        fx1, fy0, fy1 = fx0 + ub.CANDLE_RECT[2] - ub.CANDLE_RECT[0], cy + ub.CANDLE_RECT[1], cy + ub.CANDLE_RECT[3]
        assert fx0 <= x0 and fy0 <= y0 and x1 <= fx1 and y1 <= fy1
        cut = (slice(y0 - fy0, y1 - fy0), slice(x0 - fx0, x1 - fx0))
        s = still[y0:y1, x0:x1]
        ring = np.ones((fy1 - fy0, fx1 - fx0), bool)
        ring[1:-1, 1:-1] = False
        ring[cy + 5 - fy0:] = True
        ring = ring[cut]
        assert (fr[:, ring] == s[ring]).all()
        mask = ub.candle_mask(fy1 - fy0, fx1 - fx0, cx - fx0, cy + 5 - fy0)[cut]
        assert (fr[:, mask == 0] == s[mask == 0]).all()
