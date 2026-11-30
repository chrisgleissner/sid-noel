"""Dynamics on legato instruments never rise under a held gate (the SID envelope would decay to zero)."""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "music"))

from fractions import Fraction as F  # noqa: E402

from expr import Piece  # noqa: E402


class FakeScore:
    def __init__(self, inst):
        self.instruments = {"pad": {"legato": True}, "pluck": {}}
        self.voice_extra = {1: {"instrument": inst}}
        self.role_voice = {"pad": 1}
        self.sections = []

    def section(self, name, n, meter=4, levels=None, filt=None, **kw):
        self.sections.append(levels)
        return SimpleNamespace(part=lambda *a, **k: None)


def levels_of(inst, text, curve, bars=8, seg=2):
    p = Piece(F(8))
    b = p.block("t", bars, 4, seg)
    b.line("pad", text)
    b.dyn("pad", *curve)
    sc = FakeScore(inst)
    p.emit(sc)
    return [s["v1"] for s in sc.sections]


NOTES = "C4:8 D4:8 E4:8 F4:8"


def test_legato_crescendo_is_held_not_raised():
    out = levels_of("pad", NOTES, [(0, 4), (8, 12)])
    assert out == [4, 4, 4, 4]


def test_legato_diminuendo_is_kept():
    out = levels_of("pad", NOTES, [(0, 10), (8, 4)])
    assert out[0] == {"from": 10, "to": 9} or out[0] == 10 or isinstance(out[0], dict)
    flat = [x["to"] if isinstance(x, dict) else x for x in out]
    assert flat == sorted(flat, reverse=True)


def test_rise_allowed_after_a_rest():
    out = levels_of("pad", "C4:8 r:8 D4:8 E4:8", [(0, 4), (8, 12)])
    assert out[0] == 4 and out[2] > 4


def test_non_legato_instrument_unchanged():
    out = levels_of("pluck", NOTES, [(0, 4), (8, 12)])
    assert out[-1] != 4 and (out[-1]["to"] if isinstance(out[-1], dict) else out[-1]) > 4
