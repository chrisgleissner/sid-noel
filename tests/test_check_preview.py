"""tools/check_preview.py: the JSON report of a looping preview (levels, clicks, the loop seam, the replay)."""
import json
import runpy
import sys
import wave
from pathlib import Path

import numpy as np

TOOL = Path(__file__).resolve().parents[1] / "tools" / "check_preview.py"


def test_report_of_a_looping_tone(tmp_path, monkeypatch, capsys):
    rate, cycle_s = 22050, 4.0
    t = np.arange(int(rate * 12)) / rate
    ph = t % cycle_s
    x = ((0.05 + 0.3 * ph / cycle_s) * np.sin(2 * np.pi * 220 * ph) * 32767).astype(np.int16)
    path = tmp_path / "p.wav"
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.repeat(x, 2).tobytes())
    frames = round(cycle_s * 50.124542)
    monkeypatch.setattr(sys, "argv", ["check_preview.py", str(path), str(frames)])
    runpy.run_path(str(TOOL), run_name="__main__")
    out = json.loads(capsys.readouterr().out)
    assert abs(out["seconds"] - 12) < 0.01 and out["clipped_samples"] == 0
    assert out["replay_vs_opening_envelope_r"] > 0.9
