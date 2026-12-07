"""Tests for tools/decode_stream.py and tools/render_fidelity.py on a tiny synthetic stream."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import decode_stream as D  # noqa: E402
import render_fidelity as R  # noqa: E402


def build_reu(frames, path):
    """frames: list of list of (index, value). Writes a SIDNOEL1 image with the stream at $100000."""
    s = bytearray()
    for fr in frames:
        for i, v in fr:
            s += bytes([i, v])
        s.append(0xFF)
    s.append(0xFE)
    img = bytearray(0x100000) + s
    img[0:8] = b"SIDNOEL1"
    img[8] = 1
    img[9:12] = len(frames).to_bytes(3, "little")
    img[12:15] = (0x100000).to_bytes(3, "little")
    img[15:18] = len(s).to_bytes(3, "little")
    Path(path).write_bytes(img)


def test_decode_gate_and_pitch(tmp_path):
    f_a4 = round(D.midi_to_freq(69))
    frames = [[(0, f_a4 & 255), (1, f_a4 >> 8), (4, 0x41)], [], [(4, 0x40)], []]
    build_reu(frames, tmp_path / "t.reu")
    s = D.decode(tmp_path / "t.reu")
    assert s.nframes == 4 and s.wrap_marker and not s.bad_index
    ev = D.voice_events(s, 1)
    on = [e for e in ev if e["kind"] == "on"][0]
    assert on["frame"] == 0 and abs(on["midi"] - 69) < 0.01
    assert [e["frame"] for e in ev if e["kind"] == "off"] == [2]


def test_voice_to_sid_mapping(tmp_path):
    # voice 30 = sid 10 channel 3 = indices 225 + 14 + 4
    build_reu([[(225 + 14 + 4, 0x41)], []], tmp_path / "t.reu")
    s = D.decode(tmp_path / "t.reu")
    assert D.voice_series(s, 30)["gate"][0]
    assert not D.voice_series(s, 29)["gate"][0]


def test_bad_index_reported(tmp_path):
    build_reu([[(250, 1)], []], tmp_path / "t.reu")
    assert D.decode(tmp_path / "t.reu").bad_index == [(0, 250)]


def test_oracle_groove_semantics():
    d = {"tempo": 60 * R.PAL_FPS / 44, "meter": 4, "voices": [{"id": 1, "instrument": "x", "patterns": {
        "a": {"length": 1, "groove": "C4 ~ - D4"}}}],
        "timeline": [{"section": "s", "bars": 1, "layers": {"v1": "a"}}, {"section": "t", "bars": 1, "layers": {"v1": "a"}}]}
    notes, sec, total, _ = R.expected_notes(d)
    n = notes[1]
    assert [x.pitches for x in n] == [(60,), (62,), (60,), (62,)]
    assert round(n[0].end - n[0].start) == 88          # C4 plus its tie
    assert round(n[1].start) == 132 and round(n[2].start) == 176
    assert round(total) == 352


def test_oracle_seventh_beat_grid_fills_the_section_exactly():
    """A groove on a 1/7-beat grid (swung eighths at 28 frames per beat) is written with a float length; the oracle
    must not see the pattern as a hair short and repeat its first entry at the section end."""
    groove = "C4 ~ ~ ~ D4 ~ ~ " * 4                      # 28 entries of 1/7 beat = one 4/4 bar
    d = {"tempo": 60 * R.PAL_FPS / 28, "meter": 4, "voices": [{"id": 1, "instrument": "x", "patterns": {
        "a": {"length": float(1 / 7), "groove": groove.strip()}}}],
        "timeline": [{"section": "s", "bars": 1, "layers": {"v1": "a"}}]}
    notes, _, total, _ = R.expected_notes(d)
    assert len(notes[1]) == 8 and all(n.end > n.start for n in notes[1])
    assert round(total) == 112


def test_oracle_chord_arp():
    d = {"tempo": 60 * R.PAL_FPS / 44, "meter": 4, "voices": [{"id": 1, "instrument": "x", "patterns": {
        "a": {"length": 4.0, "groove": [{"chord": "Bb", "arp": "0,3,7,10", "speed": 2}]}}}],
        "timeline": [{"section": "s", "bars": 1, "layers": {"v1": "a"}}]}
    notes, *_ = R.expected_notes(d)
    assert notes[1][0].pitches == (58, 61, 65, 68) and notes[1][0].arp


# ---------------------------------------------------------------------------------------------------------------------
# Window verification (used by tools/render_stream.mjs) and the full-stream gate

import json  # noqa: E402

import numpy as np  # noqa: E402
import pytest  # noqa: E402
import yaml  # noqa: E402

FPB = 44      # frames per beat of the fixture tempo
INSTS = {"x": {"waveform": "pulse", "adsr": [0, 5, 4, 3]}, "nylon": {"waveform": "pulse", "adsr": [0, 4, 0, 2]}}


def fixture_doc(groove="C4 ~ - D4", inst="x"):
    return {"tempo": 60 * R.PAL_FPS / FPB, "meter": 4, "instruments": INSTS,
            "voices": [{"id": 1, "instrument": inst, "patterns": {"a": {"length": 1, "groove": groove}}}],
            "timeline": [{"section": "s", "bars": 1, "layers": {"v1": "a"}}]}


def voice1_state(notes, nframes, midi_pitch=None):
    """notes: list of (first frame, last frame exclusive, MIDI pitch); gate on inside, waveform pulse, AD/SR of instrument x."""
    st = np.zeros((nframes, D.NREG), np.uint8)
    st[:, 5] = 0x05
    st[:, 6] = 0x43
    for a, b, m in notes:
        f = round(D.midi_to_freq(m))
        st[a:b, 0] = f & 255
        st[a:b, 1] = f >> 8
        st[a:b, 4] = 0x41
    return st


def oracle_of(doc):
    return (doc,) + R.expected_notes(doc)


def test_verify_window_matches(tmp_path):
    p = tmp_path / "s.bin"
    voice1_state([(0, 87, 60), (132, 175, 62)], 176).tofile(p)
    disc = R.verify_window(None, p, 0, (0, 176), oracle_of(fixture_doc()))
    assert [x for x in disc if not x["allowed"]] == []


def test_combined_waveform_matches_the_score(tmp_path):
    doc = fixture_doc()
    doc["instruments"] = {"x": dict(INSTS["x"], waveform="saw+pulse")}
    state = voice1_state([(0, 87, 60), (132, 175, 62)], 176)
    path = tmp_path / "s.bin"
    state.tofile(path)
    disc = R.verify_window(None, path, 0, (0, 176), oracle_of(doc))
    assert any(d["kind"] == "wrong-waveform" for d in disc)
    state[state[:, 4] == 0x41, 4] = 0x61
    state.tofile(path)
    assert R.verify_window(None, path, 0, (0, 176), oracle_of(doc)) == []


def test_verify_window_reports_wrong_pitch_and_missing_note(tmp_path):
    p = tmp_path / "s.bin"
    voice1_state([(0, 87, 61)], 176).tofile(p)      # wrong pitch, second note absent
    disc = R.verify_window(None, p, 0, (0, 176), oracle_of(fixture_doc()))
    kinds = {x["kind"] for x in disc}
    assert "wrong-pitch" in kinds and "missing-note" in kinds
    assert {x["voice"] for x in disc} == {1}


def test_verify_window_keep_range_and_offset(tmp_path):
    # the same bad state shifted: this excerpt starts at global frame 100, the first note lies before it
    p = tmp_path / "s.bin"
    voice1_state([(32, 75, 62)], 76).tofile(p)      # global frames 132..175: D4 right, nothing else expected inside
    ok = R.verify_window(None, p, 100, (100, 176), oracle_of(fixture_doc()))
    assert ok == []
    bad = voice1_state([(32, 75, 63)], 76)
    bad.tofile(p)
    assert R.verify_window(None, p, 100, (100, 176), oracle_of(fixture_doc()))[0]["frame"] >= 132
    assert R.verify_window(None, p, 100, (100, 120), oracle_of(fixture_doc())) == []     # discrepancy lies outside keep


def test_cut_note_pitch_checked_without_onset(tmp_path):
    p = tmp_path / "s.bin"
    voice1_state([(0, 40, 61)], 40).tofile(p)       # excerpt starts inside the C4 note (frame 20 of 0..88), wrong pitch
    d = R.verify_window(None, p, 20, (20, 60), oracle_of(fixture_doc()))
    assert [x["kind"] for x in d] == ["wrong-pitch"]


def test_window_detects_dropout_continuing_over_its_start(tmp_path):
    path = tmp_path / "state.bin"
    state = voice1_state([(0, 87, 60), (132, 175, 62)], 176)
    state[40:50, 4] = 0x40
    state.tofile(path)
    discrepancies = R.verify_window(None, path, 0, (45, 60), oracle_of(fixture_doc()))
    assert [d["kind"] for d in discrepancies] == ["dropout"]


def test_held_gate_with_sustain_zero_is_allowlisted(tmp_path):
    p = tmp_path / "s.bin"
    st = voice1_state([(0, 87, 60), (132, 175, 62)], 176)
    st[100:130, 4] = 0x41                              # gate held through the rest
    st[100:130, 0:2] = st[50, 0:2]
    st.tofile(p)
    doc = fixture_doc(inst="x")
    d = R.verify_window(None, p, 0, (0, 176), oracle_of(doc))
    assert d and d[0]["kind"] == "extra-gate" and d[0]["allowed"] is None
    # same stream, instrument with sustain 0
    doc = fixture_doc(inst="nylon")
    st[:, 5], st[:, 6] = 0x04, 0x02                   # AD/SR of the nylon instrument
    st.tofile(p)
    d = R.verify_window(None, p, 0, (0, 176), oracle_of(doc))
    assert d and d[0]["allowed"].startswith("gate held with sustain 0")
    assert R.summarize({"frames": 176, "disc": d})["discrepancies"] == 0


def test_allowlist_reason_rules():
    assert R.allowlist_reason("stuck-on", {"adsr": [0, 0, 0, 0]})
    assert R.allowlist_reason("stuck-on", {"adsr": [0, 0, 9, 0]}) is None
    assert R.allowlist_reason("dropout", {"adsr": [0, 0, 0, 0]}) is None
    assert R.allowlist_reason("stuck-on", None) is None


def test_verify_window_cli_and_oracle_load(tmp_path, capsys):
    y = tmp_path / "s.yaml"
    y.write_text(yaml.safe_dump(fixture_doc()))
    st = tmp_path / "s.bin"
    voice1_state([(0, 87, 60), (132, 175, 62)], 176).tofile(st)
    assert R.main(["--window-state", str(st), "--yaml", str(y), "--f0", "0", "--keep", "0", "176"]) == 0
    assert json.loads(capsys.readouterr().out) == []
    assert R.main(["--window-state", str(st), "--yaml", str(y)]) == 0


def test_summarize_and_routing_problems():
    res = {"frames": 10, "disc": [{"kind": "dropout", "voice": 1, "allowed": None}, {"kind": "stuck-on", "voice": 4, "allowed": "r"}],
           "routing": {"bad_index": [], "sid_regs": [
               {"sid": 9, "gated_frames_wrong_route_by_channel": {1: 2, 2: 0, 3: 0}, "frames_volume_wrong": 1, "frames_mode_bits": 0}]},
           "stream": {"wrap_marker": True, "trailing": 0}}
    s = R.summarize(res)
    assert s["discrepancies"] == 1 and s["discrepancies_allowlisted"] == 1 and s["routing_problems"] == 3
    assert s["routing_sids_wrong"] == [9] and s["allowlist_reasons"] == {"r": 1}


def test_main_gate_mode_exit_code_and_summary(tmp_path, capsys):
    doc = fixture_doc()
    y = tmp_path / "s.yaml"
    y.write_text(yaml.safe_dump(doc))
    stats = tmp_path / "stats.json"
    stats.write_text(json.dumps({"splices": []}))
    frames = [[] for _ in range(176)]
    f60, f62 = round(D.midi_to_freq(60)), round(D.midi_to_freq(62))
    frames[0] = [(0, f60 & 255), (1, f60 >> 8), (4, 0x41), (5, 0x05), (6, 0x43)]
    frames[87] = [(4, 0x40)]
    frames[132] = [(0, f62 & 255), (1, f62 >> 8), (4, 0x41)]
    frames[175] = [(4, 0x40)]
    reu = tmp_path / "t.reu"
    build_reu(frames, reu)
    doc["sids"] = {"overrides": {f"sid{i}": {"volume": 0} for i in range(1, 11)}}
    y.write_text(yaml.safe_dump(doc))
    summary = tmp_path / "sum.json"
    args = ["--reu", str(reu), "--yaml", str(y), "--stats", str(stats), "--delay-spec", "", "--summary", str(summary)]
    assert R.main(args) == 0
    assert json.loads(summary.read_text())["discrepancies"] == 0
    # drop the second note: the gate fails
    frames[132] = []
    frames[175] = []
    build_reu(frames, reu)
    assert R.main(args) == 1
    assert json.loads(summary.read_text())["discrepancies"] > 0
    assert R.main(args[:6] + ["--delay-spec", "1:2"]) == 1


def test_to_csv(tmp_path):
    res = {"disc": [{"time": "00:01.00", "frame": 5, "voice": 2, "section": "s", "kind": "timing", "frames": 1, "at_splice": False, "detail": "d"}]}
    R.to_csv(res, tmp_path / "o.csv")
    assert (tmp_path / "o.csv").read_text().splitlines()[1].startswith("00:01.00,5,2")


def test_cached_oracle_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr("tempfile.gettempdir", lambda: str(tmp_path))
    y = tmp_path / "s.yaml"
    y.write_text(yaml.safe_dump(fixture_doc()))
    first = R.cached_oracle(y)
    assert list(tmp_path.glob("sidnoel-oracle-*.pkl"))
    second = R.cached_oracle(y)          # served from the cache
    assert [n.pitches for n in second[1][1]] == [n.pitches for n in first[1][1]]


# ---------------------------------------------------------------------------------------------------------------------
# Filter modes derived from the score, and notes tied across sections

def filter_doc(ftype):
    doc = fixture_doc()
    doc["instruments"] = {"x": {"waveform": "pulse", "adsr": [0, 5, 4, 3], "filtertable": [{"cutoff": 900, "type": ftype}]}}
    doc["sids"] = {"overrides": {f"sid{i}": {"volume": 15} for i in range(1, 11)}}
    doc["sids"]["overrides"]["sid1"]["filter"] = {"owner": "v1", "route": [1]}
    return doc


def routing_for(tmp_path, doc, mode_nibble):
    frames = [[(23, 1), (24, mode_nibble | 15)] + [(25 * i + 24, 15) for i in range(1, 10)], [], [], []]
    build_reu(frames, tmp_path / "m.reu")
    s = D.decode(tmp_path / "m.reu")
    notes, sec, total, voices = R.expected_notes(doc)
    return R.routing_checks(s, doc, notes, {}, doc["sids"], sec)["sid_regs"][0]


@pytest.mark.parametrize("ftype,nibble", [("bandpass", 0x20), ("highpass", 0x40), ("lowpass", 0x10), ("bandpass+highpass", 0x60), ("all", 0x70)])
def test_filter_mode_taken_from_score(tmp_path, ftype, nibble):
    assert routing_for(tmp_path, filter_doc(ftype), nibble)["frames_mode_bits"] == 0


def test_filter_mode_not_asked_for_is_reported(tmp_path):
    assert routing_for(tmp_path, filter_doc("bandpass"), 0x40)["frames_mode_bits"] == 4      # high-pass is not in the score
    assert routing_for(tmp_path, filter_doc("lowpass"), 0x80)["frames_mode_bits"] == 4       # 3-off is never asked for


def test_mode_helpers():
    assert R.mode_of("lowpass") == 0x10 and R.mode_of("bandpass+highpass") == 0x60 and R.mode_of("all") == 0x70
    assert R.table_modes({}) == set() and R.table_modes({"filtertable": [{"add": 1}]}) == {0x10}
    looping = {"filtertable": {"steps": [{"cutoff": 40, "type": "bandpass"}, {"add": 2, "frames": 9}], "loop": 1}}
    assert R.table_modes(looping) == {0x10, 0x20}         # a looping table keeps its steps under "steps"
    doc = filter_doc("highpass")
    assert R.sid_uses_filter(doc, 1) and not R.sid_uses_filter(doc, 2)
    doc["voices"][0]["patterns"]["a"]["filter_mod"] = {"sweep": 10}
    doc["voices"].append({"id": 4, "patterns": {"b": {"filter_mod": 1}}})
    assert R.sid_uses_filter(doc, 2)


def test_unowned_sid_with_filter_use_is_not_constrained(tmp_path):
    doc = filter_doc("bandpass")
    del doc["sids"]["overrides"]["sid1"]["filter"]       # no owner, but the voice's instrument has a filtertable
    assert routing_for(tmp_path, doc, 0x20)["frames_mode_bits"] == 0


def test_tie_origins_across_sections():
    doc = fixture_doc(groove="C4 ~ ~ ~")
    doc["timeline"] = [{"section": "s", "bars": 1, "layers": {"v1": "a"}}] * 1 + [
        {"section": "t", "bars": 1, "layers": {"v1": "tied"}}, {"section": "u", "bars": 1, "layers": {"v1": "tied"}},
        {"section": "w", "bars": 1, "layers": {"v1": "a"}}]
    doc["voices"][0]["patterns"]["tied"] = {"length": 4, "groove": "~"}
    assert R.tie_origins(oracle_of(doc)) == [0, 0, 0, 3]


def test_tie_origins_cli(tmp_path, capsys):
    y = tmp_path / "s.yaml"
    y.write_text(yaml.safe_dump(fixture_doc()))
    assert R.main(["--tie-origins", "--yaml", str(y)]) == 0
    assert json.loads(capsys.readouterr().out) == [0]


def test_retrigger_gap_is_allowlisted_only_with_a_sustain_raise(tmp_path):
    p = tmp_path / "s.bin"
    st = voice1_state([(0, 87, 60), (132, 175, 62)], 176)
    st[40, 4] = 0x40                       # one-frame gate gap inside the held C4
    st[41:88, 6] = 0x53                    # sustain raised from 4 to 5 at the retrigger
    st.tofile(p)
    d = R.verify_window(None, p, 0, (0, 176), oracle_of(fixture_doc()))
    gaps = [x for x in d if x["kind"] == "dropout"]
    assert gaps and gaps[0]["allowed"] == R.RETRIGGER_REASON
    st2 = voice1_state([(0, 87, 60), (132, 175, 62)], 176)
    st2[40, 4] = 0x40                      # same gap without a raise is a real dropout
    st2.tofile(p)
    gaps = [x for x in R.verify_window(None, p, 0, (0, 176), oracle_of(fixture_doc())) if x["kind"] == "dropout"]
    assert gaps and gaps[0]["allowed"] is None


def test_chord_arp_carries_its_instrument():
    d = {"tempo": 60 * R.PAL_FPS / 44, "meter": 4, "voices": [{"id": 1, "instrument": "x", "patterns": {
        "a": {"length": 4.0, "groove": [{"chord": "C", "arp": "4,-5,10", "speed": 11, "inst": "glass"}]}}}],
        "timeline": [{"section": "s", "bars": 1, "layers": {"v1": "a"}}]}
    notes, *_ = R.expected_notes(d)
    assert notes[1][0].inst == "glass" and notes[1][0].pitches == (52, 43, 58)


def test_wavetable_pitches_and_waves_are_accepted(tmp_path):
    flip = {"waveform": "pulse", "adsr": [0, 5, 4, 3], "loop": 0,
            "wavetable": [{"note": "+0", "frames": 6}, {"note": "+12", "wave": "tri", "frames": 6}]}
    assert R.table_pitches(flip, (60,)) == (60, 72)
    assert R.table_pitches({"wavetable": [{"note": "C6", "wave": "noise"}, {"note": "hold"}]}, (60,)) == (60, 84)
    assert R.table_waves(flip) == [1]
    doc = fixture_doc(groove="C4 ~ ~ ~")
    doc["instruments"] = {"x": flip}
    state = voice1_state([(0, 176, 60)], 176)
    up = np.arange(176) % 12 >= 6           # the octave step, on triangle
    f = round(D.midi_to_freq(72))
    state[up, 0], state[up, 1], state[up, 4] = f & 255, f >> 8, 0x11
    path = tmp_path / "s.bin"
    state.tofile(path)
    assert [x for x in R.verify_window(None, path, 0, (0, 176), oracle_of(doc)) if not x["allowed"]] == []
    doc["instruments"] = {"x": dict(flip, wavetable=[{"note": "+0"}])}   # without the table: both reported
    kinds = {x["kind"] for x in R.verify_window(None, path, 0, (0, 176), oracle_of(doc))}
    assert {"wrong-pitch", "wrong-waveform"} <= kinds


def test_notes_follow_each_sections_own_tempo():
    base = 60 * R.PAL_FPS / 44
    d = {"tempo": base, "meter": 4, "voices": [{"id": 1, "instrument": "x", "patterns": {
        "a": {"length": 1.0, "groove": "C4 D4 E4 F4"}}}],
        "timeline": [{"section": "s", "bars": 1, "layers": {"v1": "a"}},
                     {"section": "t", "bars": 1, "tempo": 60 * R.PAL_FPS / 32, "layers": {"v1": "a"}}]}
    notes, *_ = R.expected_notes(d)
    starts = [round(n.start) for n in notes[1]]
    assert starts == [0, 44, 88, 132, 176, 208, 240, 272]


def test_filter_keeps_the_previous_mode_until_the_owner_plays():
    insts = {"bp": {"filtertable": [{"cutoff": 40, "type": "bandpass"}]}, "lp": {"filtertable": [{"cutoff": 40}]}}
    d = {"sids": {"overrides": {"sid1": {"filter": {"owner": "v1"}}}}, "timeline": [], "instruments": insts}
    notes = {1: [R.Note(1, 0, 10, "a", 0, (60,), None, "bp", None), R.Note(1, 30, 40, "b", 1, (60,), None, "lp", None)]}
    sec = [(0, "a", 0, 20, 4), (1, "b", 20, 40, 4)]
    modes = R.expected_modes(d, notes, sec, 1)
    assert 0x20 in modes[0] and 0x20 in modes[1]          # band-pass still set when section b starts
