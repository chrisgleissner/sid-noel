"""tools/check_preview.py on a synthetic looped preview."""

import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RATE = 48000


def test_seam_and_levels(tmp_path):
    seconds, cycle_frames = 14.0, 401  # wrap at 8.0 s, 6 s of replay
    t = np.arange(int(seconds * RATE)) / RATE
    tone = 0.2 * np.sin(2 * np.pi * 220 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t))
    pcm = (np.repeat(tone[:, None], 2, axis=1) * 32767).astype("<i2")
    wav = tmp_path / "preview.wav"
    with wave.open(str(wav), "wb") as w:
        w.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        w.writeframes(pcm.tobytes())
    out = subprocess.run([sys.executable, str(ROOT / "tools/check_preview.py"), str(wav), str(cycle_frames)],
                         capture_output=True, text=True, check=True)
    r = json.loads(out.stdout)
    assert abs(r["wrap_s"] - cycle_frames / 50.124542) < 1e-9
    assert r["clipped_samples"] == 0 and r["levels"] == []
    assert r["clicks_near_seam"] == []
    assert r["seam_max_step"] < 0.05
    assert "replay_vs_opening_envelope_r" in r
