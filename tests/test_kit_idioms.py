"""music/kit.py idiom helpers (placement, canon, hocket, pedals, arpeggios, counter lines) and the instrument lint."""
from fractions import Fraction as F

import kit
import pytest
from arrange import midi


def test_place_fills_gaps_and_validates_positions():
    assert kit.place(8, (2, "C4:1"), (5, "D4:1")) == "r:2 C4:1 r:2 D4:1 r:2"
    assert kit.place(4, (0, "C4:4")) == "C4:4"
    assert kit.place(4, (2, "")) == "r:2 r:2"
    with pytest.raises(ValueError, match="overlaps"):
        kit.place(8, (0, "C4:3"), (2, "D4:1"))
    with pytest.raises(ValueError, match="block has 4"):
        kit.place(4, (3, "C4:2"))


def test_split_at_requires_a_note_boundary():
    assert kit.split_at("C4:2 D4:2", 2) == ("C4:2", "D4:2")
    assert kit.split_at("C4:2 D4:2", 4) == ("C4:2 D4:2", "")
    with pytest.raises(ValueError, match="no note boundary"):
        kit.split_at("C4:2 D4:2", 3)


def test_transpose_keeps_instruments_rests_and_ties():
    assert kit.transpose("C4@pad:1 r:1 ~:1 -:1", 2) == "D4@pad:1 r:1 ~:1 -:1"
    assert kit.with_inst("C4:1 r:1", "bell") == "C4@bell:1 r:1"
    assert kit.sequence("C4:1", [0, 2, 4]) == "C4:1 D4:1 E4:1"
    assert kit.augment("C4:1 D4:2", 2) == "C4:2 D4:4"
    assert kit.augment("C4:1", F(1, 2)) == "C4:1/2"


def test_delayed_shifts_and_cuts_to_length():
    line = "C4:1 D4:1 E4:1 F4:1"
    out = kit.delayed(line, 1)
    assert out == "r:1 C4:1 D4:1 E4:1"
    assert kit.beats_of(out) == 4
    up = kit.delayed(line, 2, k=12)
    assert up == "r:2 C5:1 D5:1"
    longer = kit.delayed("C4:1", 1, total=4)
    assert longer == "r:1 C4:1 r:2"
    assert kit.cut("C4:3 D4:3", 4) == "C4:3 D4:1"


def test_canon_gives_one_voice_per_entry():
    voices = kit.canon("C4:1 D4:1 E4:1 F4:1", [0, 2], [0, 7])
    assert voices[0] == "C4:1 D4:1 E4:1 F4:1"
    assert voices[1] == "r:2 G4:1 A4:1"


def test_hocket_alternates_voices_and_keeps_rests_everywhere():
    a, b = kit.hocket("C4:1 D4:1 r:1 E4:1 ~:1", 2)
    assert a == "C4:1 r:1 r:1 E4:1 r:1"
    assert b == "r:1 D4:1 r:1 r:1 r:1"
    a, b, c = kit.hocket("C4:1 D4:1 E4:1", 3, order=[2, 0])
    assert (a, b, c) == ("r:1 D4:1 r:1", "r:1 r:1 r:1", "C4:1 r:1 E4:1")


def test_pedal_strikes_every_n_beats_and_clips_the_last():
    assert kit.pedal("C2", 4) == "C2:4"
    assert kit.pedal("C2", 5, every=2, inst="bass") == "C2@bass:2 C2@bass:2 C2@bass:1"
    assert kit.rest(3) == "r:3"


def test_voiced_keeps_state_between_calls_and_rests():
    kit.st.pop("t-voiced", None)
    v = kit.voiced("Cmaj7:2 r:1 Fmaj7:2", 3, "C3", "C5", key="t-voiced")
    assert v[1] == ("r", F(1), None)
    assert kit.st["t-voiced"] == v[2][2]
    assert all(midi("C3") - 2 <= n <= midi("C5") + 12 for n in v[0][2] + v[2][2])
    kit.st.pop("t-voiced", None)


def test_voiced_widens_the_range_for_a_narrow_register():
    v = kit.voiced("Cmaj7:4", 4, "C4", "E4")
    assert len(set(v[0][2])) == 4


def test_arp_line_shapes_rests_bass_and_octave_clamp():
    out = kit.arp_line("Cmaj7:2 r:1 Fmaj7:1", n=3, lo="C4", hi="C6", speed=2, inst="pad", shape="up")
    toks = out.split()
    assert toks[0].startswith("ARP:0:") and toks[0].endswith(":2@pad:2")
    assert toks[1] == "r:1"
    assert kit.beats_of(out) == 4
    # a -1 index is the bass note an octave below the lowest tone, shown as a negative semitone offset from C3
    bassy = kit.arp_line("Cmaj7:2", n=3, pattern=[-1, 0, 1], extra=(12,))
    offs = bassy.split(":")[2].split(".")
    assert int(offs[0]) == kit.bass_of("Cmaj7", 36) - 48
    # tones above C7 are folded down an octave, so no offset exceeds 48
    high = kit.arp_line("Cmaj7:2", n=3, lo="C6", hi="C7", extra=(12,))
    assert max(int(o) for o in high.split(":")[2].split(".")) <= 48
    for shape in kit.SHAPES:
        assert kit.arp_line("Cmaj7:1", shape=shape).startswith("ARP:")


def test_held_arp_uses_offsets_from_c3():
    assert kit.held_arp(["C3", "E3", "G3"], 8, speed=1, inst="org") == "ARP:0:0.4.7:1@org:8"


def test_counter_line_avoids_clashes_and_breathes_when_nothing_fits():
    out = kit.counter_line("Cmaj7:4 Fmaj7:4", "C4", "C5", against=["C5:8"], inst="flute")
    toks = out.split()
    assert len(toks) == 2 and all("@flute" in t for t in toks)
    for t in toks:
        n = midi(t.split("@")[0])
        assert abs(n - midi("C5")) % 12 not in (0, 1, 11)
    # a rest chord and a rhythm that does not add up to the chord length fall back to one note
    out = kit.counter_line("r:2 Cmaj7:4", "C4", "C5", rhythm=[[1], [1, 1]], start="E4")
    assert out.split()[0] == "r:2"
    assert kit.beats_of(out) == 6
    out = kit.counter_line("Cmaj7:4", "C4", "C5", rhythm=[[1, 1, 1, 1]], start="E4")
    assert len(out.split()) == 4 and "E4" not in out.split()[0]
    # no chord tone fits: every semitone in a one-note range is covered by the other lines
    out = kit.counter_line("Cmaj7:2", "C4", "C4", against=["B3:2"], start="C4")
    assert out == "r:2"


def test_inner_voices_and_bass_line():
    lines = kit.inner_voices("Cmaj7:4 r:2 Fmaj7:2", 2, "C4", "C5", inst="pad")
    assert len(lines) == 2
    assert all(kit.beats_of(ln) == 8 for ln in lines)
    assert all("r:2" in ln for ln in lines)
    restruck = kit.inner_voices("Cmaj7:4", 2, "C4", "C5", rhythm=[[2, 2]], against=["C5:4"])
    assert all(len(ln.split()) == 2 for ln in restruck)
    bad_rhythm = kit.inner_voices("Cmaj7:4", 2, "C4", "C5", rhythm=[[1, 1]])
    assert all(len(ln.split()) == 1 for ln in bad_rhythm)
    assert kit.bass_line("Cmaj7:2 r:1 F/A:1", inst="bass") == "C2@bass:2 r:1 A1@bass:1"
    assert kit.chord_tones("Dm7") == (2, [2, 5, 9, 0], 2)


def doc_with(instrument, vid=4, pattern="C4"):
    return {"instruments": {"stab": instrument},
            "voices": [{"id": vid, "name": "x", "instrument": "stab", "patterns": {"p": {"groove": pattern}}}]}


def test_lint_refuses_harsh_attack_on_unfiltered_loud_voice():
    harsh_inst = {"adsr": [0, 4, 8, 4], "waveform": "saw"}
    with pytest.raises(ValueError, match="harsh attack"):
        kit.lint_instruments(doc_with(harsh_inst))
    # a groove token naming its own instrument, and a dict entry doing the same
    doc = doc_with({"adsr": [4, 4, 8, 4]}, pattern="C4@x")
    doc["instruments"]["x"] = harsh_inst
    with pytest.raises(ValueError, match="harsh attack"):
        kit.lint_instruments(doc)
    doc = doc_with({"adsr": [4, 4, 8, 4]}, pattern=[{"note": "C4", "inst": "x"}])
    doc["instruments"]["x"] = {"adsr": [0, 1, 1, 1], "waveform": "noise"}
    with pytest.raises(ValueError, match="harsh attack"):
        kit.lint_instruments(doc)


def test_lint_skips_filtered_voices_quiet_sids_and_gentle_instruments():
    harsh_inst = {"adsr": [0, 4, 8, 4], "waveform": "saw"}
    kit.lint_instruments(doc_with(harsh_inst, vid=1))        # a filtered voice
    kit.lint_instruments(doc_with(harsh_inst, vid=13))       # voice on a quiet SID (SID 5)
    kit.lint_instruments(doc_with({"adsr": [4, 4, 8, 4], "waveform": "saw"}))
    doc = doc_with(harsh_inst)
    del doc["voices"][0]["patterns"]
    kit.lint_instruments(doc)
    # a dict groove entry names its own instrument
    doc = doc_with({"adsr": [4, 4, 8, 4]}, pattern=[{"note": "C4", "inst": "stab"}])
    doc["instruments"]["stab"] = {"adsr": [4, 4, 8, 4]}
    kit.lint_instruments(doc)


def test_emit_writes_score_and_voice_delay(tmp_path, monkeypatch):
    monkeypatch.setenv("SIDNOEL_BUILD_DIR", str(tmp_path / "b"))
    monkeypatch.setattr(kit.P, "blocks", [])
    import digi
    digi.reset()          # sampler hits scheduled by region modules imported in earlier tests belong to their blocks
    kit.emit("t.yaml")
    assert (tmp_path / "b" / "t.yaml").read_text().startswith("sidwave:")
    assert (tmp_path / "b" / "voice-delay.txt").read_text().strip().endswith(":1")


def test_slur_plays_later_notes_of_a_group_on_a_legato_twin():
    """idiom.slur: the first note of "( ... )" keeps its attack; the rest use "<inst>_lg" (gate held); marks vanish."""
    import idiom

    kit.INSTRUMENTS["t_slur"] = {"waveform": "pulse", "adsr": [2, 6, 10, 8]}
    out = idiom.slur("C4:1 ( D4:0.5 E4:0.5 ) F4@other:1", "t_slur")
    assert out == "C4@t_slur:1 D4@t_slur:0.5 E4@t_slur_lg:0.5 F4@other:1"
    assert kit.INSTRUMENTS["t_slur_lg"]["legato"] is True and kit.INSTRUMENTS["t_slur"].get("legato") is None
    del kit.INSTRUMENTS["t_slur"], kit.INSTRUMENTS["t_slur_lg"]
