"""Tests for tools/decode_stream.py and tools/render_fidelity.py on a tiny synthetic stream."""
import struct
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


def test_oracle_chord_arp():
    d = {"tempo": 60 * R.PAL_FPS / 44, "meter": 4, "voices": [{"id": 1, "instrument": "x", "patterns": {
        "a": {"length": 4.0, "groove": [{"chord": "Bb", "arp": "0,3,7,10", "speed": 2}]}}}],
        "timeline": [{"section": "s", "bars": 1, "layers": {"v1": "a"}}]}
    notes, *_ = R.expected_notes(d)
    assert notes[1][0].pitches == (58, 61, 65, 68) and notes[1][0].arp
