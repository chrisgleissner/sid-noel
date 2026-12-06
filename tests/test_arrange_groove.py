"""tools/arrange.py: groove text, voicing search options, rhythm templates and the Score/Section documents."""
from fractions import Fraction as F

import arrange
import pytest


def test_parse_line_markers_and_default_unit():
    ev = arrange.parse_line("( C4:2 D4 ) | r:1", F(1, 2))
    assert ev == [("(", 0), ("C4", F(1)), ("D4", F(1, 2)), (")", 0), ("|", 0), ("r", F(1, 2))]
    assert arrange.line_beats(ev) == F(2)


def test_to_groove_uses_ties_and_slur_groups():
    g, text = arrange.to_groove(arrange.parse_line("( C4:2 D4:1 ) r:1"))
    assert g == 1.0 and text == "(C4 ~ D4) -"


def test_to_groove_checks_bar_lines_and_falls_back_to_frame_grooves():
    with pytest.raises(ValueError, match="bar boundary"):
        arrange.to_groove(arrange.parse_line("C4:1 | D4:3"), bar_beats=F(4))
    g, text = arrange.to_groove(arrange.parse_line("C4:4 | D4:4"), bar_beats=F(4), transpose=2)
    assert (g, text) == (4.0, "D4 E4")
    g, out = arrange.to_groove(arrange.parse_line("C4:1/4 D4:1/4"), frame=F(1, 4))
    assert isinstance(out, list) and out[0]["note"] == "C4"


def test_to_groove_with_arpeggios_returns_a_list_with_chord_objects():
    ev = [(arrange.arp_token(0, [0, 4, 7], 2) + "@pad", F(2)), ("r", F(1)), ("C4", F(1))]
    g, out = arrange.to_groove(ev, transpose=2)
    assert g == 1.0
    assert out[0] == {"chord": "D", "arp": "0,4,7", "speed": 2, "inst": "pad"}
    assert out[1:] == ["~", "-", "D4"]
    plain = arrange.to_groove_list([("ARP:7:0.3:1", F(1))], F(1))
    assert plain[1][0] == {"chord": "G", "arp": "0,3", "speed": 1}


def test_voice_progression_with_tops_and_rests():
    prog = arrange.progression("Cmaj7:2 r:1 Fmaj7:2")
    out = arrange.voice_progression(prog, 3, 48, 76, tops=[72, None, 77 - 5])
    assert out[1][2] is None
    assert out[0][2][-1] == 72
    assert out[2][2][-1] == 72


def test_voice_avoids_notes_a_semitone_from_other_lines():
    plain = arrange.voice("Cmaj7", 3, None, 48, 72, drop_root=True)
    avoid = [pc for pc in plain]
    shifted = [a + 1 for a in avoid[:1]]
    out = arrange.voice("Cmaj7", 3, None, 48, 72, avoid=shifted)
    assert all(abs(n - m) not in (1, 13, 25) for n in out for m in shifted)


def test_voice_drop_root_flag_and_unknown_range():
    with_root = arrange.voice("C7", 4, None, 48, 72, drop_root=False)
    assert any(n % 12 == 0 for n in with_root)
    with pytest.raises(ValueError):
        arrange.voice("Cmaj7", 4, None, 60, 61)


def test_chord_pcs_drops_the_root_of_big_chords():
    assert arrange.chord_pcs("Cmaj7") == [0, 4, 7, 11]
    assert arrange.chord_pcs("Cmaj7", drop_root=True) == [4, 7, 11]
    assert arrange.chord_pcs("C", drop_root=True) == [0, 4, 7]


def test_bass_of_follows_slash_bass():
    assert arrange.bass_of("C", 36) == 36
    assert arrange.bass_of("C/E", 36) == 40
    assert arrange.bass_of("C/Bb", 36) == 46


def test_apply_rhythm_tiles_the_template_and_clips_the_last_cell():
    voiced = [("C", F(3), [48, 52]), ("r", F(1), None)]
    lines = arrange.apply_rhythm(voiced, "x:2 ~:1", F(1), inst="pad")
    assert lines[0] == [("C3@pad", F(2)), ("~", F(1)), ("r", F(1))]
    lines = arrange.apply_rhythm([("C", F(3), [48, 52])], "x:1 r:1", F(1))
    assert lines[1] == [("E3", F(1)), ("r", F(1)), ("E3", F(1))]
    assert arrange.events_text([("C4", F(1)), ("r", F(1, 2))]) == "C4:1 r:1/2"


class TestScore:
    def make(self):
        return arrange.Score("T", "A", 90.0, {"lead": 1, "bass": 2, "echo": 3}, {"x": {}}, {"sid1": {}}, meter=4)

    def test_section_part_builds_patterns_and_layers(self):
        s = self.make()
        sec = s.section("a", 1, levels={"v1": 8}, volume=15, swing=0.1, filt={"sid1": {"cutoff": 1}})
        sec.part("lead", "C4:2 D4:2", fx="vib", inst="x")
        assert sec.layers == {"v1": "p1"}
        assert s.patterns[1]["p1"]["fx"] == "vib"
        assert s.patterns[1]["p1"]["groove"] == "C4@x D4@x"
        e = sec.entry()
        assert e["levels"] == {"v1": 8} and e["volume"] == 15 and e["swing"] == 0.1 and e["filter"] == {"sid1": {"cutoff": 1}}
        assert "meter" not in e and "tempo" not in e

    def test_section_length_check_and_override(self):
        s = self.make()
        sec = s.section("a", 2, meter="6/8", tempo=70.5)
        assert sec.bar_beats == 3
        with pytest.raises(ValueError, match="needs 6"):
            sec.part("lead", "C4:4")
        sec.part("lead", "C4:4", check=False)
        e = sec.entry()
        assert e["meter"] == "6/8" and e["tempo"] == 70.5
        assert s.section("b", 1).entry()["layers"] == {}

    def test_part_transposes_events_given_as_a_list(self):
        s = self.make()
        sec = s.section("a", 1)
        sec.part("bass", [("C3", F(4))], transpose=2)
        assert s.patterns[2]["p1"]["groove"].startswith("D3")

    def test_document_lists_voices_with_patterns_or_a_rest(self):
        s = self.make()
        s.kit = {"k": 1}
        s.voice_opts("echo", follow=1)
        s.section("a", 1).part("lead", "C4:4")
        doc = s.document()
        voices = {v["name"]: v for v in doc["voices"]}
        assert voices["lead"]["patterns"]["p1"]["groove"] == "C4"
        assert voices["bass"]["patterns"] == {"rest": {"groove": "-"}}
        assert "patterns" not in voices["echo"] and voices["echo"]["follow"] == 1
        assert doc["kit"] == {"k": 1} and doc["tempo"] == 90.0 and doc["timeline"][0]["section"] == "a"
