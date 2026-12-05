"""music/instruments.py builders that the regions use rarely, and the legacy library's import."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "music"))
import instruments as I  # noqa: E402


def test_rare_builders():
    assert I.fenv(40, 4, "lowpass", (2, 9), reset=False) == {"steps": [{"cutoff": 40, "resonance": 4, "type": "lowpass"},
                                                                         {"add": 2, "frames": 9}], "reset": False}
    assert I.grace("tri", -2) == [{"wave": "tri", "note": "-2", "frames": 3}, {"wave": "tri", "note": "+0"}]
    table, loop = I.flip("pulse", (0, -12), 1)
    assert loop == 0 and table[1]["note"] == "-12"
    assert I.ring("tri") == [{"wave": "tri", "ring": True}]
    assert I.sync("saw", attack_wave="noise")[0] == {"wave": "noise", "sync": True, "frames": 1}
    d = I.inst("triangle", [0, 0, 15, 0], table=I.flip("tri", (0, 12), 2), legato=True, porta=3)
    assert d["loop"] == 0 and d["legato"] and d["hard_restart"] == {"frames": 0} and d["portamento"] == 3
    assert I.first_wave({"wavetable": {"steps": [{"wave": "saw"}]}}) == "saw"


def test_legacy_library_imports():
    import legacy_instruments as L
    assert L.INSTRUMENTS if hasattr(L, "INSTRUMENTS") else vars(L)
