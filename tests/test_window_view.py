"""Window view of the packaged still (art/out/upic/scene.indices.npy) after 1.0.2: fir top (fix A)."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art"))
OUT = ROOT / "art/out/upic"


def still():
    return np.load(OUT / "scene.indices.npy")


def test_fir_top_nearest_the_moon_is_black():
    """Fix A: the 2 x 2 dot of entry 15 at picture (349-350, 85-86) came from the snow-ledge light of the fir's top
    tier. Every pixel the fir covers fully in picture rows 74-95 is black."""
    pixels = np.array(json.loads((ROOT / "tests/fixtures/window_fir_top.json").read_text())["pixels"])
    assert len(pixels) >= 50
    assert pixels[:, 0].min() >= 74 and pixels[:, 0].max() <= 95
    assert (still()[pixels[:, 0], pixels[:, 1]] == 0).all()
