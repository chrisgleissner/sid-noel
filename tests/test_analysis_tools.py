"""Unit tests for the pure helpers in tools/ and music/ that the score checks and the build rely on."""

import sys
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


def test_arrange_rejects_bad_input():
    with pytest.raises(ValueError):
        arrange.midi("H4")
    with pytest.raises(ValueError):
        arrange.parse_chord("Xmaj7")
    with pytest.raises(ValueError):
        arrange.parse_chord("Cnonsense")


def test_arrange_tempo_and_transposition():
    assert arrange.grid_tempo(44) == pytest.approx(68.35, abs=0.01)
    assert arrange.transpose_token("/C4!", 2) == "/D4!"
    assert arrange.transpose_token("r", 2) == "r"
    assert arrange.parse_chord("Dbmaj9/F")[2] == 5
    assert arrange.parse_chord("F#m7")[0] == 6


def test_groove_frames_and_lists():
    frame, out = arrange.to_groove_frames(arrange.parse_line("C4:1 r:1 ~:1 /D4!@pad:1"), F(1, 4))
    assert frame == 0.25 and out.count("-") == 4 and out.count("~") == 4
    notes = [o for o in out if isinstance(o, dict)]
    assert notes[0] == {"note": "C4", "len": 1.0}
    assert notes[1]["portamento"] == 3 and notes[1]["inst"] == "pad" and notes[1]["note"] == "D4"
    with pytest.raises(ValueError):
        arrange.to_groove_frames(arrange.parse_line("C4:0.3"), F(1, 4))


def test_progression_voicing_is_deterministic_and_in_range():
    prog = arrange.progression("Dm9:2 G13:2 Cmaj9:4")
    first = arrange.voice_progression(prog, 3, 48, 72)
    assert first == arrange.voice_progression(prog, 3, 48, 72)
    assert all(48 <= n <= 72 for _, _, chord in first for n in chord)


def test_cycle_main_builds_a_selected_region(cycle, tmp_path, monkeypatch):
    import cycle as cycle_module

    monkeypatch.setenv("SIDNOEL_BUILD_DIR", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["cycle.py", "10"])
    cycle_module.main()
    assert (tmp_path / "region-10.yaml").exists() and (tmp_path / "voice-delay.txt").exists()


def test_analyze_score_cli(tmp_path, monkeypatch, capsys):
    import yaml

    doc = {"meter": 4, "voices": [{"id": 1, "name": "a", "patterns": {"p": {"length": 1, "groove": "C4 ~ ~ ~"}}},
                                  {"id": 2, "name": "b", "patterns": {"p": {"length": 1, "groove": "Db4 ~ ~ ~"}}}],
           "timeline": [{"section": "s", "bars": 1, "layers": {"v1": "p", "v2": "p"}}]}
    path = tmp_path / "score.yaml"
    path.write_text(yaml.safe_dump(doc))
    monkeypatch.setattr(sys, "argv", ["analyze_score.py", str(path)])
    an.main()
    out = capsys.readouterr().out
    assert "total 4 beats, 2 notes" in out and "('a', 'b'), 1" in out and "SID sounding beats" in out
