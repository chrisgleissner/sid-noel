"""Unit tests for the pure helpers in tools/ and music/ that the score checks and the build rely on."""

from fractions import Fraction as F

import analyze_score as an
import arrange
import kit
import pytest


def test_note_names_round_trip():
    assert arrange.midi("C4") == 60 and arrange.midi("Bb3") == 58 and arrange.midi("F#4") == 66
    assert arrange.name(61) == "Db4" and arrange.name(61, flats=False) == "C#4"
    assert all(arrange.midi(arrange.name(n)) == n for n in range(24, 100))


def test_parse_line_units_and_markers():
    assert arrange.parse_line("C4:2 r:1 ( D4 )", unit=F(1, 2)) == [
        ("C4", F(1)), ("r", F(1, 2)), ("(", F(0)), ("D4", F(1, 2)), (")", F(0))]
    assert arrange.line_beats(arrange.parse_line("C4:2 r:1.5")) == F(7, 2)


def test_chord_parsing_and_voicing_stay_in_range():
    assert set(arrange.chord_pcs("C")) >= {0, 4, 7}
    voiced = arrange.voice("Dm9", 4, None, 52, 72)
    assert len(voiced) == 4 and all(52 <= n <= 72 for n in voiced)
    assert arrange.bass_of("Gm7") % 12 == 7


def test_bar_beats():
    assert an.bar_beats(4) == 4 and an.bar_beats("3/4") == 3 and an.bar_beats({"sig": "6/8"}) == 3


def test_events_expand_ties_and_rests():
    doc = {"meter": 4, "voices": [{"id": 1, "name": "a", "patterns": {"p": {"length": 1, "groove": "C4 ~ - D4"}}}],
           "timeline": [{"section": "s", "bars": 1, "layers": {"v1": "p"}}]}
    ev, total = an.events(doc)
    assert total == 4
    assert [(e[0], e[1], e[2]) for e in ev] == [(0.0, 2.0, 60), (3.0, 4.0, 62)]


def test_find_clashes_needs_half_a_beat_of_overlap():
    names = {1: "a", 2: "b"}
    ev = sorted([[0, 2, 60, 1, "s"], [1.8, 3, 61, 2, "s"]])
    assert sum(an.find_clashes(ev, names)[0].values()) == 0
    ev = sorted([[0, 2, 60, 1, "s"], [1.0, 3, 73, 2, "s"]])  # minor ninth
    counts, examples = an.find_clashes(ev, names, max_examples=3)
    assert sum(counts.values()) == 1 and "a" in examples[0]


def test_kit_line_helpers():
    assert kit.beats_of("C4:2 r:1 D4:0.5") == F(7, 2)
    assert kit.octave("C4:1 r:1 ~:1", 1).split()[0] == "C5:1"
    assert kit.transpose("C4:1 r:1", 2).split()[0] == "D4:1"
    a, b = kit.split_at("C4:2 D4:2 E4:2", 4)
    assert kit.beats_of(a) == 4 and kit.beats_of(b) == 2


def test_preview_frame_parser_stops_at_the_wrap_marker():
    pytest.importorskip("pyresidfp")
    import preview

    stream = bytes([0, 5, 1, 6, 0xFF, 2, 7, 0xFF, 0xFE, 9, 9, 0xFF])
    assert list(preview.frames(stream)) == [[(0, 5), (1, 6)], [(2, 7)]]
