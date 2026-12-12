"""Rise speed of the hearth fire's turbulence layers after 1.0.2 (F0, art/upic_fire.py FlameModel._wobble).

A layer advances v + d/dt _wobble(t, v) rows per frame. Over the 2,048-frame graph the speed must change by at most
0.15 rows per frame from one frame to the next, inside a segment and across every allowed keyframe join (both
successors of each segment), deviate at most 1.5 rows per frame from v, and have at most one faster and one slower
phase per segment. Round 3 (1.0.2) changed the speed by up to 0.26 rows per frame inside a segment and by up to
6 rows per frame across a join."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art"))
import upic_fire as uf  # noqa: E402

N_SEGMENTS = uf.N_FRAMES // uf.SEGMENT
SPEEDS = (*uf.FLAME_SPEEDS, 3.0)                   # the two flame layers and the warp layer


class _Layer:
    legacy = False
    _wobble = uf.FlameModel._wobble


def offsets(v):
    """_wobble at every frame of every segment, plus frame 128 (= frame 0 of the same segment's form)."""
    m = _Layer()
    return np.array([[m._wobble(float(s * uf.SEGMENT + u), v) for u in range(uf.SEGMENT)]
                     for s in range(N_SEGMENTS)])


@pytest.fixture(scope="module", params=SPEEDS)
def layer(request):
    v = request.param
    o = offsets(v)
    return v, o, np.diff(o, axis=1)                # speed deviation from frame u to u + 1 inside each segment


def test_speed_changes_slowly_inside_segments(layer):
    _, _, dev = layer
    assert np.abs(np.diff(dev, axis=1)).max() <= 0.15


def test_speed_changes_slowly_across_every_join(layer):
    _, o, dev = layer
    worst = 0.0
    for s in range(N_SEGMENTS):
        for nxt in uf.successors(s):
            across = o[nxt, 0] - o[s, -1]          # frame 127 of s, then frame 0 of the successor
            worst = max(worst, abs(across - dev[s, -1]), abs(dev[nxt, 0] - across))
    assert worst <= 0.15


def test_speed_stays_within_one_and_a_half_rows_of_the_mean(layer):
    _, _, dev = layer
    assert np.abs(dev).max() <= 1.5


def test_one_faster_and_one_slower_phase_per_segment(layer):
    _, _, dev = layer
    for sp in dev:
        signs = np.sign(np.round(sp, 9))
        signs = signs[signs != 0]
        assert (np.diff(signs) != 0).sum() <= 1


def test_noise_strength_is_even_within_a_segment():
    """After 1.0.2: bridge() made the turbulence about 25 % stronger in the middle of each 2.56 s segment than at its
    keyframes (RMS 1.16 at the ends, 1.46 in the middle, by eighths), so the flames grew busier and calmer again
    every segment. even_strength keeps the RMS within 2 % of the keyframe value at every phase, and the keyframe
    frames unchanged."""
    shape, ks = (uf.N_FRAMES, uf.PERIOD_Y, 40), (uf.KEYS * 128, uf.PERIOD_Y, 40)
    raw = uf.bridge(uf.periodic_noise(shape, uf.FLAME_NOISE, 31), uf.periodic_noise(ks, uf.FLAME_NOISE, 41))
    ev = uf.even_strength(raw)
    rms = np.sqrt((ev.reshape(-1, uf.SEGMENT, raw[0].size).astype(float) ** 2).mean(axis=(0, 2)))
    assert np.abs(rms / rms[0] - 1).max() <= 0.02
    assert (ev[::uf.SEGMENT] == raw[::uf.SEGMENT]).all()
    assert uf.EVEN_BRIDGE
