"""tools/low_energy.py: region spans from region scores and the low-frequency energy share of a signal."""
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import low_energy as L  # noqa: E402


def test_low_share_separates_a_bass_tone_from_a_treble_tone():
    rate = 48000
    t = np.arange(rate) / rate
    low, high = np.sin(2 * np.pi * 55 * t), np.sin(2 * np.pi * 880 * t)
    assert L.low_share(low, rate) > 0.95
    assert L.low_share(high, rate) < 0.05
    assert 0.4 < L.low_share(low + high, rate) < 0.6
    assert L.low_share(np.zeros(rate), rate) == 0.0


def test_region_spans_follow_each_regions_own_tempo(tmp_path):
    a, b = tmp_path / "region-01.yaml", tmp_path / "region-02.yaml"
    a.write_text(yaml.safe_dump({"tempo": 60, "meter": 4, "timeline": [{"section": "x", "bars": 2}]}))
    b.write_text(yaml.safe_dump({"tempo": 60, "meter": 4, "timeline": [{"section": "y", "bars": 1, "tempo": 120}]}))
    assert L.region_spans([a, b]) == [("region-01", 0.0, 8.0), ("region-02", 8.0, 10.0)]
