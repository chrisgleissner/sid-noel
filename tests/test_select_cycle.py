"""Cycle selection from the fire-replay alignment of a capture."""

import json
import wave

import pytest
import select_cycle
from select_cycle import MAGIC, select

CYCLE = 133496


def test_start_is_first_cycle_boundary():
    # video frame 0 shows engine frame 260: the opening returns at engine frame 133496
    start, problems = select(260, CYCLE, 2 * CYCLE)
    assert start == CYCLE - 260 and problems == []


def test_capture_started_on_boundary():
    assert select(CYCLE * 3, CYCLE, CYCLE + 10)[0] == 0


def test_short_capture_is_rejected():
    _, problems = select(260, CYCLE, 2 * CYCLE - 300)
    assert problems and "frames" in problems[0]


def test_short_audio_is_rejected():
    _, problems = select(0, CYCLE, CYCLE + 100, audio_seconds=100.0)
    assert problems and "audio" in problems[0]


def make_capture(tmp_path, offset, mismatches, frames, cycle):
    cap = tmp_path / "cap"
    (cap / "frames").mkdir(parents=True)
    for i in range(frames):
        (cap / "frames" / f"{i:06d}.png").touch()
    (cap / "check.json").write_text(json.dumps({"alignment": {"offset": offset, "mismatches": mismatches}}))
    with wave.open(str(cap / "audio.wav"), "wb") as w:
        w.setparams((2, 2, 1000, 0, "NONE", "not compressed"))
        w.writeframes(bytes(4 * 1000))
    reu = tmp_path / "scene.reu"
    reu.write_bytes(MAGIC + cycle.to_bytes(3, "little") + bytes(244))
    return cap, reu


def test_main_reports_start(tmp_path, capsys):
    cap, reu = make_capture(tmp_path, offset=7, mismatches=0, frames=30, cycle=10)
    assert select_cycle.main([str(cap), "--reu", str(reu), "--margin-frames", "2"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["start_frame"] == 3 and out["frames"] == 10 and out["problems"] == []


@pytest.mark.parametrize("offset, mismatches", [(None, 0), (7, 1)])
def test_main_requires_exact_alignment(tmp_path, offset, mismatches):
    cap, reu = make_capture(tmp_path, offset=offset, mismatches=mismatches, frames=30, cycle=10)
    assert select_cycle.main([str(cap), "--reu", str(reu)]) == 2


def test_main_rejects_bad_header(tmp_path):
    cap, _ = make_capture(tmp_path, offset=7, mismatches=0, frames=30, cycle=10)
    bad = tmp_path / "bad.reu"
    bad.write_bytes(bytes(256))
    assert select_cycle.main([str(cap), "--reu", str(bad)]) == 2
