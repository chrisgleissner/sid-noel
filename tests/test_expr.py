"""music/expr.py: event arithmetic, onset delays, rhythm-cell voicing, block fitting and section emission."""
from fractions import Fraction as F
from types import SimpleNamespace

import pytest
from expr import Block, Piece, delay_onsets, from_abs, is_note, rolled_keys, slice_events, sounding_per_chord, to_abs


def test_is_note_accepts_decorated_notes_and_arps():
    assert is_note("C4") and is_note("/G#4") and is_note("Bb3!@pad") and is_note("ARP:0:0.4.7:2@pad")
    assert not is_note("r") and not is_note("~") and not is_note("(")


def test_to_abs_extends_ties_and_ignores_markers():
    ev = [("C4", F(1)), ("~", F(1)), ("(", F(0)), ("r", F(1)), ("D4", F(2)), ("|", F(0))]
    notes, total = to_abs(ev)
    assert notes == [(F(0), F(2), "C4"), (F(3), F(2), "D4")]
    assert total == F(5)


def test_to_abs_tie_after_rest_does_not_extend():
    notes, total = to_abs([("C4", F(1)), ("r", F(1)), ("~", F(1))])
    assert notes == [(F(0), F(1), "C4")] and total == F(3)


def test_from_abs_clips_to_next_onset_and_fills_rests():
    ev = from_abs([(F(1), F(4), "C4"), (F(2), F(1), "D4")], F(6))
    assert ev == [("r", F(1)), ("C4", F(1)), ("D4", F(1)), ("r", F(3))]


def test_from_abs_drops_notes_outside_total_and_empty_notes():
    ev = from_abs([(F(0), F(0), "C4"), (F(5), F(1), "D4"), (F(1), F(1), "E4")], F(3))
    assert ev == [("r", F(1)), ("E4", F(1)), ("r", F(1))]


def test_delay_onsets_legato_keeps_contiguous_notes_contiguous():
    ev = [("C4", F(1)), ("D4", F(1)), ("r", F(1)), ("E4", F(1))]
    out = delay_onsets(ev, [F(0), F(1, 4), F(1, 4)])
    # C and D were contiguous and stay so; D and E were separated by a rest, so D keeps its shortened length
    assert out == [("C4", F(5, 4)), ("D4", F(3, 4)), ("r", F(5, 4)), ("E4", F(3, 4))]


def test_delay_onsets_without_legato_leaves_a_gap_and_ignores_overlong_delay():
    ev = [("C4", F(1)), ("D4", F(1))]
    out = delay_onsets(ev, [F(0), F(5)], legato=False)
    # the second delay would pass the note's own end, so it is dropped
    assert out == [("C4", F(1)), ("D4", F(1))]
    out = delay_onsets([("C4", F(2))], [F(1, 2)], legato=False)
    assert out == [("r", F(1, 2)), ("C4", F(3, 2))]


def test_humanize_is_identity_unless_fine_and_seeded_when_fine():
    ev = [("C4", F(2)), ("D4", F(2))]
    p = Piece(F(48))
    assert p.humanize(ev) == ev
    p.fine = True
    a = p.humanize(ev, max_frames=2)
    q = Piece(F(48), seed=1)
    q.fine = True
    assert a == q.humanize(ev, max_frames=2)
    assert sum(d for _, d in a) == F(4)
    assert all(d >= 0 for _, d in a)


def test_block_rejects_bad_fpb_and_tempo():
    p = Piece(F(48))
    with pytest.raises(ValueError, match="frames per beat"):
        p.block("x", 2, fpb=10)
    with pytest.raises(ValueError, match="multiple of 4"):
        p.block("y", 2).tempo((0, 6))


def test_bar_beats_for_compound_and_integer_meters():
    p = Piece(F(48))
    assert p.block("a", 4, meter=3).bar_beats == 3
    b = p.block("b", 2, meter="6/8")
    assert b.bar_beats == 3 and b.beats == 6
    assert p.block("c", 2, meter="3/4").bar_beats == 3


def test_line_checks_length_and_applies_default_instrument():
    p = Piece(F(48))
    b = p.block("b", 1, 4)
    with pytest.raises(ValueError, match="needs 4"):
        b.line("lead", "C4:3")
    b.line("lead", "C4:2 | D4@pluck:2", inst="pad", fx="vib")
    toks = [t for t, _ in b.lines["lead"]]
    assert toks == ["C4@pad", "D4@pluck"]
    assert b.fx["lead"] == "vib"


def test_line_with_human_uses_piece_humanize():
    p = Piece(F(48))
    p.fine = True
    b = p.block("b", 1, 4)
    b.line("lead", "C4:2 D4:2", human=1)
    assert sum(d for _, d in b.lines["lead"]) == 4


def test_fit_moves_short_gaps_notes_and_fragments():
    p = Piece(F(8))  # one frame is 1/8 beat, so 3 frames = 3/8 beat
    b = p.block("b", 2, 4, seg=1)
    fr = F(1, 8)
    # a note starting 1 frame after the section boundary moves onto it; the gap before it is removed
    ev = [("C4", F(4) + fr)]  # runs 1 frame into bar 2: spill is trimmed back to the boundary
    ev += [("D4", F(4) - fr)]
    out = b._fit(ev)
    assert out[0] == ("C4", F(4))
    assert out[1][0] == "D4" and out[1][1] == F(4)


def test_fit_drops_notes_shorter_than_three_frames_and_absorbs_trailing_rest():
    p = Piece(F(8))
    b = p.block("b", 1, 4, seg=1)
    fr = F(1, 8)
    ev = [("C4", F(1)), ("D4", fr), ("E4", F(3) - fr - fr), ("r", fr)]
    out = b._fit(ev)
    toks = [t for t, _ in out]
    assert "D4" not in toks
    assert out[-1][0] != "r"
    assert sum(d for _, d in out) == 4


def test_fit_snaps_short_leading_offset_to_zero():
    b = Piece(F(8)).block("b", 1, 4, seg=1)
    out = b._fit([("r", F(1, 8)), ("C4", F(4) - F(1, 8))])
    assert out == [("C4", F(4))]


def test_dyn_fcurve_and_level_at_interpolate():
    b = Piece(F(48)).block("b", 8, 4)
    assert b.dyn("lead", (0, 4), (4, 8), (8, 6)) is b
    assert b.level_at("missing", 1) is None
    assert b.level_at("lead", -1) == 4
    assert b.level_at("lead", 2) == 6
    assert b.level_at("lead", 6) == 7
    assert b.level_at("lead", 9) == 6
    b.dyn(["a", "b"], (0, 3), (8, 5))
    assert b.curves["a"] == b.curves["b"]
    b.fcurve("sid8", (0, 0), (8, -16))
    assert b.level_at("sid8", 4, b.fcurves) == -8


def test_slice_events_turns_crossing_notes_into_ties():
    ev = [("C4", F(4)), ("r", F(2)), ("D4", F(2))]
    assert slice_events(ev, F(2), F(5)) == [("~", F(2)), ("r", F(1))]
    assert slice_events(ev, F(0), F(2)) == [("C4", F(2))]
    assert slice_events(ev, F(6), F(8)) == [("D4", F(2))]
    assert slice_events([("r", F(4))], F(1), F(3)) == [("r", F(2))]


class RecScore:
    def __init__(self, instruments=None):
        self.instruments = instruments or {}
        self.voice_extra = {}
        self.role_voice = {"lead": 1, "bass": 2}
        self.secs = []

    def section(self, name, n, meter=4, tempo=None, levels=None, filt=None, **kw):
        parts = {}
        self.secs.append(SimpleNamespace(name=name, n=n, tempo=tempo, levels=levels, filt=filt, kw=kw, parts=parts))
        sec = self.secs[-1]
        return SimpleNamespace(part=lambda role, cut, fx=None: sec.parts.__setitem__(role, (cut, fx)))


def test_emit_splits_sections_ramps_levels_and_skips_silent_roles():
    p = Piece(F(48))
    b = p.block("verse", 5, 4, seg=2)
    b.line("lead", "C4:20")
    b.line("bass", "r:16 C2:4", fx="x")
    b.dyn("lead", (0, 4), (4, 8))
    sc = RecScore()
    p.emit(sc)
    assert [(s.name, s.n) for s in sc.secs] == [("verse-0", 2), ("verse-1", 2), ("verse-2", 1)]
    assert sc.secs[0].levels == {"v1": {"from": 4, "to": 6}}
    assert sc.secs[1].levels == {"v1": {"from": 6, "to": 8}}
    assert sc.secs[2].levels == {"v1": {"from": 8, "to": 8}} or sc.secs[2].levels == {"v1": 8}
    assert "bass" not in sc.secs[0].parts          # an all-rest slice is not emitted
    assert sc.secs[2].parts["bass"][1] == "x"
    assert sc.secs[0].tempo is None


def test_emit_ends_section_at_tempo_change_and_sets_tempo():
    p = Piece(F(48))
    b = p.block("b", 4, 4, seg=4)
    b.tempo((2, 44), (3, 44))
    b.line("lead", "C4:16")
    sc = RecScore()
    p.emit(sc)
    assert [s.n for s in sc.secs] == [2, 2]
    assert sc.secs[0].tempo is None and sc.secs[1].tempo == pytest.approx(60 * 985248 / 19656 / 44, rel=1e-5)


def test_emit_tie_only_slice_is_kept():
    p = Piece(F(48))
    b = p.block("b", 2, 4, seg=1)
    b.line("lead", "C4:8")
    sc = RecScore()
    p.emit(sc)
    assert sc.secs[1].parts["lead"][0] == [("~", F(4))]


def test_emit_filter_curves_sid1_constant_and_other_ramps(monkeypatch):
    monkeypatch.delenv("SIDNOEL_SID1_RAMPS", raising=False)
    p = Piece(F(48))
    b = p.block("b", 2, 4, seg=2)
    b.line("lead", "C4:8")
    b.fcurve("sid1", (0, 0), (2, 20)).fcurve("sid8", (0, 0), (2, 20))
    sc = RecScore()
    p.emit(sc)
    assert sc.secs[0].filt["sid1"] == {"cutoff": 10}
    assert sc.secs[0].filt["sid8"] == {"cutoff": {"from": 0, "to": 20}}
    monkeypatch.setenv("SIDNOEL_SID1_RAMPS", "1")
    sc = RecScore()
    p.emit(sc)
    assert sc.secs[0].filt["sid1"] == {"cutoff": {"from": 0, "to": 20}}


def test_emit_legato_chain_holds_level_across_sections_until_a_rest():
    inst = {"pad": {"legato": True}}
    p = Piece(F(48))
    b = p.block("b", 4, 4, seg=1)
    b.line("lead", "C4@pad:4 D4@pad:4 E4@pad:4 r:4")
    b.dyn("lead", (0, 4), (3, 12))
    sc = RecScore(inst)
    p.emit(sc)
    lv = [s.levels["v1"] for s in sc.secs]
    # joined notes may not rise: the whole chain stays at the first level and ramps collapse to a constant
    assert lv[:3] == [4, 4, 4]
    # after the rest the chain is released, so the last section may take its own level
    assert lv[3] == 12


def test_sounding_per_chord_lists_notes_under_each_chord():
    lines = [[("C4", F(2)), ("E4", F(2))], [("r", F(2)), ("G4", F(2, 1))]]
    out = sounding_per_chord("Cmaj7:2 Fmaj7:2", lines)
    assert out == [[60], [64, 67]]


def test_rolled_keys_plain_and_rest_chords():
    p = Piece(F(48))
    lines, last = rolled_keys(p, "Cmaj7:2 r:1 Fmaj7:2", ["x:4", "x:4"], 3, "C3", "C5", unit=F(1, 2))
    assert len(lines) == 3
    assert all(sum(d for _, d in ln) == 5 for ln in lines)
    assert len(last) == 3 and last == sorted(last)
    assert any(t == "r" for t, _ in lines[0])


def test_rolled_keys_fine_rolls_upper_voices_later():
    p = Piece(F(48))
    p.fine = True
    lines, _ = rolled_keys(p, "Cmaj7:4", ["x:8"], 3, "C3", "C5", roll=2, spread=0, unit=F(1, 2))
    lead_rest = [ln[0][1] if ln[0][0] == "r" else F(0) for ln in lines]
    assert lead_rest == [F(0), 2 * p.frame, 4 * p.frame]
    assert all(sum(d for _, d in ln) == 4 for ln in lines)


def test_rolled_keys_without_chords_returns_start():
    p = Piece(F(48))
    lines, last = rolled_keys(p, "r:2", [], 2, "C3", "C5", start=[48, 55])
    assert lines == [[("r", F(2))], [("r", F(2))]] and last == [48, 55]


def test_block_is_exported_for_direct_use():
    assert Block(Piece(F(48)), "n", 1, 4, 1).fpb == 48

