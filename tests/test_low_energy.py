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


def test_main_measures_each_region_from_the_middle(tmp_path, monkeypatch):
    import json
    import wave

    a = tmp_path / "region-01.yaml"
    a.write_text(yaml.safe_dump({"tempo": 60, "meter": 4, "timeline": [{"section": "x", "bars": 30}]}))
    starts = []

    def fake_run(cmd, check, stdout):
        starts.append(float(cmd[cmd.index("--start") + 1]))
        rate = 8000
        t = np.arange(rate) / rate
        x = (np.sin(2 * np.pi * 55 * t) * 8000).astype(np.int16)
        with wave.open(cmd[cmd.index("-o") + 1], "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(np.repeat(x, 2).tobytes())

    monkeypatch.setattr(L.subprocess, "run", fake_run)
    out = tmp_path / "low.json"
    assert L.main(["cycle.reu", "--regions", str(a), "--seconds", "20", "--json", str(out)]) == 0
    assert starts == [50.0]                                     # 120 s region: 20 s from its middle
    assert json.loads(out.read_text())["region-01"] > 0.95
