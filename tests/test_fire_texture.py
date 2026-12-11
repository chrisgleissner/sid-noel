"""Fire texture checks on the committed scene outputs (art/out/upic from art/upic_build.py), realism review items 7-8
and realism review 2 items 5-6."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art"))
import upic_build as ub  # noqa: E402

OUT = ROOT / "art/out/upic"


def played():
    meta = json.loads((OUT / "scene.json").read_text())
    fire = np.load(OUT / "fire.indices.npy", mmap_mode="r")
    jumps = [tuple(j) if j else None for j in meta["jumps"]]
    seq = np.array(ub.fire_sequence(jumps, len(fire), 60000, start=meta["fire_start"]))
    return fire, seq, jumps


def segment_starts(seq, jumps):
    return [int(s) for s, prev in zip(seq[1:], seq[:-1]) if jumps[prev] is not None]


@pytest.mark.parametrize("period", [32, 64, 128 / 6])
def test_no_beat_in_the_flames(period):
    """No spectral line in the flame area: 32 frames (round 1), 64 and 21.3 frames (realism review 2, item 6)."""
    fire, seq, _ = played()
    area = np.isin(fire, [10, 11]).sum((1, 2)).astype(float)[seq]
    f, p = signal.welch(area - area.mean(), nperseg=2048)
    k = int(np.argmin(np.abs(f - 1 / period)))
    background = np.median(np.r_[p[k - 8:k - 1], p[k + 2:k + 9]])
    assert p[k] < 5 * background


def test_no_two_or_three_segment_loops():
    _, seq, jumps = played()
    starts = segment_starts(seq, jumps)
    assert len(starts) > 100
    for k in range(3, len(starts)):
        assert starts[k] not in (starts[k - 2], starts[k - 3])


def test_fire_sequence_takes_the_other_successor():
    """A small graph where both successors can be recent: a recent segment is chosen only when the other
    successor is recent as well."""
    jumps = [None] * 8
    jumps[1], jumps[3], jumps[5], jumps[7] = (2, 4), (0, 6), (2, 4), (0, 6)   # two-frame "segments"
    seq = ub.fire_sequence(jumps, 8, 400)
    pairs = [(int(s), jumps[prev]) for s, prev in zip(seq[1:], seq[:-1]) if jumps[prev] is not None]
    for k in range(3, len(pairs)):
        recent = (pairs[k - 2][0], pairs[k - 3][0])
        if pairs[k][0] in recent:
            assert all(c in recent for c in pairs[k][1])


def test_segments_rarely_return_within_15_s():
    """Realism review 2, item 5: 16 segments on 8 keyframes; a segment comes back within 15 s (5 segments of
    2.56 s) in at most 10 % of its showings (round 2: 39 % in the capture)."""
    _, seq, jumps = played()
    starts = segment_starts(seq, jumps)
    last, near = {}, []
    for k, s in enumerate(starts):
        if s in last:
            near.append(k - last[s] <= 5)
        last[s] = k
    assert len(set(starts)) == 16 and np.mean(near) <= 0.10


def test_segments_do_not_share_a_profile():
    """Realism review 2, item 6: the mean flame area by position in the segment explained 29.6 % of the variance
    (12.5 % expected for 8 unrelated segments). Each segment now has its own wobble: below 1.5 x the chance share."""
    fire = np.load(OUT / "fire.indices.npy", mmap_mode="r")
    area = np.isin(fire, [9, 10, 11]).sum((1, 2)).astype(float).reshape(-1, 128)
    area -= area.mean(1, keepdims=True)
    share = area.mean(0).var() / area.var()
    assert share < 1.5 / len(area)
