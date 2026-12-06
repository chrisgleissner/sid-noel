"""Per-bar tempo in expr.Block: frame counts, validation and the section split in emit()."""

from fractions import Fraction as F
from types import SimpleNamespace

import pytest
from arrange import grid_tempo
from expr import Piece


class FakeScore:
    instruments = {}
    voice_extra = {}
    role_voice = {"lead": 1}

    def __init__(self):
        self.sections = []

    def section(self, name, n, meter=4, tempo=None, levels=None, filt=None, **kw):
        self.sections.append((name, n, tempo))
        return SimpleNamespace(part=lambda *a, **k: None)


def block(bars=8, fpb=None, seg=2):
    return Piece(F(48)).block("b", bars, 4, seg, fpb=fpb)


def test_frames_without_tempo_changes():
    b = block()
    assert b.fpb == 48 and b.fpb_at(3) == 48
    assert b.frames == 8 * 4 * 48


def test_block_own_tempo():
    assert block(fpb=40).frames == 8 * 4 * 40


def test_tempo_changes_frame_count():
    b = block()
    assert b.tempo((6, 52), (7, 56)) is b
    assert b.fpb_at(6) == 52 and b.fpb_at(7) == 56 and b.fpb_at(5) == 48
    assert b.frames == 6 * 4 * 48 + 4 * 52 + 4 * 56


def test_tempo_with_waltz_meter():
    b = Piece(F(48)).block("w", 2, 3)
    b.tempo((1, 56))
    assert b.frames == 3 * 48 + 3 * 56


def test_tempo_rejects_non_multiple_of_four():
    with pytest.raises(ValueError):
        block().tempo((0, 50))
    with pytest.raises(ValueError):
        block(fpb=50)


def test_emit_splits_sections_where_tempo_changes():
    b = block(bars=8, seg=4)
    b.line("lead", "C4:32")
    b.tempo((6, 56), (7, 56))
    sc = FakeScore()
    b.emit(sc)
    # bars 0-3 one section at the piece tempo, then a section starting at the changed bar (the piece tempo is not restated)
    assert [n for _, n, _ in sc.sections] == [4, 2, 2]
    assert sum(n for _, n, _ in sc.sections) == 8
    assert sc.sections[0][2] is None
    assert sc.sections[-1][2] == grid_tempo(56)


def test_emit_mid_section_tempo_change_splits_segment():
    b = block(bars=4, seg=4)
    b.line("lead", "C4:16")
    b.tempo((2, 56), (3, 56))
    sc = FakeScore()
    b.emit(sc)
    assert [n for _, n, _ in sc.sections] == [2, 2]
    assert sc.sections[1][2] == grid_tempo(56)
