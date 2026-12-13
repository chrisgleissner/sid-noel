"""Candle motion after 1.0.2 (fix C, art/candle_model.py; native/upic/candles.s matches it frame for frame:
tests/test_frame_budget.py). The flames answer the air the snow shows at the window frame: over 3,000 frames of
the snow model (a gusty stretch, frames 6,000-9,000) and the fire's smoothed level along the played sequence."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art"))
import candle_model as cm  # noqa: E402
import snow_model  # noqa: E402
import upic_build as ub  # noqa: E402

FRAMES = 3000
SKIP = 6000            # the first 2 minutes of the snow model are calm; from frame 6,000 it is gusty


def snow_states(skip=SKIP, n=FRAMES):
    """(wind high byte, near-layer eddy offset, eddy phase) per frame, as the engine leaves them for the candles."""
    snow = snow_model.Snow(list((ROOT / "art/out/upic/snow-mood.bin").read_bytes()))
    for _ in range(skip):
        snow.step()
    out = []
    for _ in range(n):
        snow.step()
        out.append((snow_model.signed(snow.wind >> 8), (snow.eddy >> 6) & 0xFF, snow.eddy_t))
    return np.array(out)


def fire_levels(n=FRAMES):
    meta = json.loads((ROOT / "art/out/upic/scene.json").read_text())
    rl = meta["room_levels"]
    return np.array([rl[t] for t in ub.fire_sequence(ub.segment_jumps(len(rl)), len(rl), n)])


@pytest.fixture(scope="module")
def states():
    return snow_states()


@pytest.fixture(scope="module")
def levels():
    return fire_levels()


def run(states, levels):
    c = cm.Candles()
    img, air, inten = [], [], []
    for (w, off, t), lv in zip(states, levels):
        img.append(c.step(int(w), int(lv), int(off), int(t)))
        air.append(c.air)
        inten.append(list(c.intensity))
    img = np.array(img)
    return img % cm.LEANS, img // cm.LEANS, img, np.array(air), np.array(inten)


def test_lean_and_height_move_at_most_one_step_per_frame(states, levels):
    lean, height, _, _, _ = run(states, levels)
    assert np.abs(np.diff(lean, axis=0)).max() <= 1
    assert np.abs(np.diff(height, axis=0)).max() <= 1
    assert lean.min() >= 0 and lean.max() < cm.LEANS and height.min() >= 0 and height.max() < cm.HEIGHTS


CANDLES = ROOT / "art/out/upic/candles.npy"


def test_the_candles_are_calm_in_still_air_and_busier_in_a_draught(states, levels):
    """After the user's review of the candle video: a frame-by-frame jitter looked like turbulent air or a badly
    burning candle. In still air each candle's pixels change on 3-20 % of frames (a slow sway and a rare flicker),
    in the gusty stretch more often than in still air; every image change changes pixels (packaged images)."""
    _, _, calm, _, _ = run(np.zeros_like(states), levels)
    _, _, gusty, _, _ = run(states, levels)
    images = np.load(CANDLES)
    for k in range(3):
        quiet = (np.diff(calm[:, k]) != 0).mean()
        busy = (np.diff(gusty[:, k]) != 0).mean()
        assert 0.03 <= quiet <= 0.20, (k, quiet)
        assert busy > quiet, (k, busy, quiet)
        seq = gusty[:, k]
        assert all((images[k, a] != images[k, b]).any() for a, b in zip(seq[:-1], seq[1:]) if a != b)


def test_images_one_step_apart_differ():
    """Lean and height move one step per frame, so no image may equal one a lean step, a height step or both
    away (art/upic_build.py candle_frames nudges such an image by a fraction of a pixel)."""
    images = np.load(CANDLES)
    for k in range(3):
        for n in range(cm.LEANS * cm.HEIGHTS):
            li, hi = n % cm.LEANS, n // cm.LEANS
            for dh, dl in ((0, 1), (1, -1), (1, 0), (1, 1)):
                if hi + dh < cm.HEIGHTS and 0 <= li + dl < cm.LEANS:
                    assert not (images[k, n] == images[k, (hi + dh) * cm.LEANS + li + dl]).all(), (k, n, dh, dl)


def smooth(x, n=256):
    """Moving average over n frames along axis 0 (256 frames: one period of the slow sway, which it removes)."""
    k = np.ones(n) / n
    return np.stack([np.convolve(x[:, j], k, mode="valid") for j in range(x.shape[1])], 1)


def test_the_candles_lean_together_but_not_in_lockstep(states, levels):
    """The draught leans all three flames towards the window together (their averages over one sway period
    correlate), while each flame sways on its own phase (the frame-by-frame leans do not move in lockstep)."""
    lean, _, _, _, _ = run(states, levels)
    slow = np.corrcoef(smooth(lean.astype(float)).T)
    raw = np.corrcoef(lean.T)
    for a, b in ((0, 1), (1, 2), (0, 2)):
        assert 0.4 <= slow[a, b], (a, b, slow[a, b])
        assert raw[a, b] <= 0.8, (a, b, raw[a, b])


def test_the_flames_sway_gently_in_still_air():
    """With no wind each flame sways slowly (lean over at least 4 steps, 2 px at the tip, one sway in about 5 s),
    keeps its height within one step, changes its image on at most a fifth of the frames, and the three sway out
    of step (after the user's reviews: "the candles barely move", then "too hectic")."""
    c = cm.Candles()
    img = np.array([c.step(0, 32) for _ in range(FRAMES)])
    lean, height = img % cm.LEANS, img // cm.LEANS
    for k in range(3):
        assert lean[:, k].max() - lean[:, k].min() >= 4, k
        assert height[:, k].max() - height[:, k].min() <= 1, k
        assert (np.diff(img[:, k]) != 0).mean() <= 0.2, k
    assert np.abs(np.corrcoef(lean.T)[np.triu_indices(3, 1)]).max() < 0.8


def lags(series, lean, max_lag=150):
    x = series - series.mean()
    return [int(np.argmax([np.dot(x[:len(x) - d], (lean[:, k] - lean[:, k].mean())[d:]) for d in range(max_lag)]))
            for k in range(3)]


def test_the_lean_follows_the_air_at_the_window_from_the_nearest_candle_inwards(states, levels):
    """The draught passes the window frame and then candle 2 (nearest the window), 1 and 0, 8 frames per stage:
    the cross-correlation of the mean wind with each lean peaks first for candle 2, then for candle 1 and
    candle 0. The mean wind changes over seconds, so this is a slow lean in windy spells, not a reply to a gust."""
    lean, _, _, air, _ = run(states, levels)
    sl = smooth(lean.astype(float))                # the lean averaged over one sway period is the draught, not the
    sa = smooth(air[:, None].astype(float))[:, 0]  # sway and the flicker
    peaks = lags(sa, sl)
    assert peaks[2] < peaks[1] < peaks[0], peaks
    assert 10 <= peaks[2] <= 30 and peaks[0] <= 80, peaks
    for k in range(3):
        d = peaks[k]
        assert np.corrcoef(sa[:len(sa) - d], sl[d:, k])[0, 1] >= 0.6


def test_a_draught_makes_the_flame_flicker_more(states, levels):
    """Frames with turbulence intensity 1 or 2 shake the height by more per frame than frames in still air."""
    _, height, _, _, inten = run(states, levels)
    dh = np.abs(np.diff(height[:, 2]))
    i = inten[1:, 2]
    assert (i > 0).mean() > 0.05
    assert dh[i > 0].mean() > dh[i == 0].mean()


def test_the_window_air_is_the_snow_s_mean_wind_only():
    """After the user's review: the eddies made each visible gust bend the flames about 0.3 s later. The air is
    |wind| alone, whatever the eddy field does."""
    c = cm.Candles()
    for w in (-20, -3, 0, 5, 17):
        for off, et in ((0, 0), (37, 200), (255, 91)):
            c.step(w, 30, off, et)
            assert c.air == (w if w >= 0 else ~w & 0xFF)
