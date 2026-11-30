"""SIDNOEL1 image and render-statistics checks, each shown to fail on an injected defect."""

import json
import zlib
from pathlib import Path

import pytest
import stream_checks as sk
from fixtures.synth import encode_frames, good_frames, make_image

ROOT = Path(__file__).resolve().parents[1]


def problems_of(image, **kw):
    return sk.check_image(image, **kw)


def test_valid_image_passes():
    assert problems_of(make_image()) == []


def test_header_fields_parse():
    img = sk.parse_image(make_image(good_frames(7)))
    assert (img.frames, img.stream_offset) == (7, 0x100000)
    assert img.build_id == zlib.crc32(img.stream)


@pytest.mark.parametrize("mutate, message", [
    (lambda b: b"XIDNOEL1" + b[8:], "bad magic"),
    (lambda b: b[:8] + b"\x02" + b[9:], "unsupported version"),
    (lambda b: b[:100], "shorter than the 256-byte header"),
    (lambda b: b[:-5], "outside the image"),
    (lambda b: b[:24] + bytes([b[24] ^ 1]) + b[25:], "additive checksum"),
    (lambda b: b[:25] + bytes([b[25] ^ 1]) + b[26:], "build id"),
    (lambda b: b[:100] + b"\x01" + b[101:], "header bytes 29-255"),
])
def test_header_defects_are_reported(mutate, message):
    assert any(message in p for p in problems_of(mutate(make_image())))


def test_frame_count_mismatch():
    assert any("declares 99 frames" in p for p in problems_of(make_image(frames_declared=99)))


def test_missing_wrap_marker():
    stream = encode_frames(good_frames(), wrap=False)
    problems = problems_of(make_image(stream=stream, frames_declared=100))
    assert any("exactly one $FE wrap marker, found 0" in p for p in problems)


def test_two_wrap_markers():
    stream = encode_frames(good_frames(5)) + b"\xfe"
    problems = problems_of(make_image(stream=stream, frames_declared=5))
    assert any("found 2" in p for p in problems)


def test_wrap_marker_in_the_middle():
    frames = good_frames(5)
    stream = encode_frames(frames[:2]) + encode_frames(frames[2:])
    problems = problems_of(make_image(stream=stream, frames_declared=5))
    assert any("not the last byte" in p for p in problems)


def test_frame_without_terminator():
    stream = encode_frames(good_frames(3))[:-2] + b"\x00\x05\xfe"[:2]  # last frame lost its $FF and the wrap
    problems = problems_of(make_image(stream=stream, frames_declared=3))
    assert any("no $FF terminator" in p for p in problems)


def test_register_index_outside_the_ten_sid_map():
    frames = good_frames(5)
    frames[2].append((250, 1))
    assert any("index 250 outside 0-249" in p for p in problems_of(make_image(frames)))


def test_truncated_write():
    stream = encode_frames(good_frames(3), wrap=False)[:-1] + b"\x07"  # an index with no value
    problems = problems_of(make_image(stream=stream, frames_declared=3))
    assert any("ends inside a write" in p for p in problems)


def test_too_many_writes_in_a_frame():
    frames = good_frames(5)
    frames[3] = [(i % 250, 1) for i in range(512)]
    assert any("exceed 511 writes (first: frame 3" in p for p in problems_of(make_image(frames)))
    frames[3] = frames[3][:511]
    assert problems_of(make_image(frames)) == []


def test_empty_keyframe():
    frames = good_frames(5)
    frames[0] = []
    assert any("keyframe" in p for p in problems_of(make_image(frames)))


def test_value_bytes_that_look_like_markers_are_not_markers():
    frames = good_frames(5)
    frames[1] = [(0, 0xFE), (1, 0xFF)]
    assert problems_of(make_image(frames)) == []


STATS = {
    "windows": [{"entries": [0, 2], "worstCycles": 30_000}, {"entries": [2, 4], "worstCycles": 40_001}],
    "splices": [{"window": 1, "stateDiff": 13}, {"window": 2, "stateDiff": 26}],
    "wrapStateDiff": ["sid2.r7:235->22", "sid4.r4:16->0", "sid6.r11:17->0"],
    "bytesPerFrame": {"max": 607},
}


def test_real_looking_stats_pass():
    assert sk.check_stats(STATS) == []


def test_cycle_budget_exceeded():
    stats = json.loads(json.dumps(STATS))
    stats["windows"][1]["worstCycles"] = sk.MAX_WORST_CYCLES
    assert any("window 1: worstCycles" in p for p in sk.check_stats(stats))


def test_large_splice_difference():
    stats = json.loads(json.dumps(STATS))
    stats["splices"][0]["stateDiff"] = 80
    assert any("splice at window 1: 80 registers" in p for p in sk.check_stats(stats))


def test_wrap_discontinuity_with_gate_change():
    stats = json.loads(json.dumps(STATS))
    stats["wrapStateDiff"] = [f"sid{s}.r4:17->16" for s in range(1, 5)]
    assert any("gate bit differs" in p for p in sk.check_stats(stats))
    stats["wrapStateDiff"] = [f"sid1.r{r}:1->2" for r in range(60)]
    assert any("wrapStateDiff lists 60" in p for p in sk.check_stats(stats))


def test_frame_bytes_beyond_the_player_budget():
    stats = json.loads(json.dumps(STATS))
    stats["bytesPerFrame"]["max"] = 1100
    assert any("largest frame" in p for p in sk.check_stats(stats))


def test_stats_without_windows():
    assert sk.check_stats({}) == ["stats list no render windows"]


def test_unparseable_register_difference():
    with pytest.raises(sk.StreamError):
        sk.parse_reg_diff("garbage")


def test_cli(tmp_path, capsys):
    good = tmp_path / "good.reu"
    good.write_bytes(make_image())
    assert sk.main([str(good)]) == 0
    stats = tmp_path / "stats.json"
    stats.write_text(json.dumps(STATS | {"windows": [{"worstCycles": 99_999}]}))
    assert sk.main([str(good), "--stats", str(stats)]) == 1
    assert "FAIL" in capsys.readouterr().out


@pytest.mark.render
def test_shipped_cycle_image_when_present():
    image, stats = ROOT / "build" / "cycle.reu", ROOT / "build" / "cycle-stats.json"
    if not (image.exists() and stats.exists()):
        pytest.skip("build/cycle.reu and build/cycle-stats.json not built")
    assert sk.check_image(image.read_bytes()) == []
    assert sk.check_stats(json.loads(stats.read_text())) == []


def test_a_wrap_marker_that_is_not_last():
    frames = good_frames(5)
    stream = encode_frames(frames[:3]) + encode_frames(frames[3:], wrap=False)
    problems = problems_of(make_image(stream=stream, frames_declared=5))
    assert any("not the last byte" in p for p in problems)
    assert any("does not end with" in p for p in problems)


def test_replay_applies_writes_cumulatively():
    states = [list(s) for s in sk.replay([[(0, 1), (1, 2)], [(0, 9)]])]
    assert states[0][:2] == [1, 2] and states[1][:2] == [9, 2]


# Sustain raises under a held gate (the SID envelope then decays to zero)
CTL, SR = 4, 6      # voice 1 of SID 1


def raise_frames(second_sr=0x30, gate_between=True):
    return [[(CTL, 0x41), (SR, 0x20)], [(SR, second_sr)] if gate_between else [(CTL, 0x40), (SR, second_sr)], []]


def test_sustain_raise_under_held_gate_is_reported():
    assert sk.sustain_raises(raise_frames()) == [(1, 1, 2, 3)]


def test_sustain_decrease_and_equal_are_fine():
    assert sk.sustain_raises(raise_frames(0x10)) == []
    assert sk.sustain_raises(raise_frames(0x2F)) == []        # only the release nibble changed


def test_sustain_raise_with_gate_off_is_fine():
    assert sk.sustain_raises(raise_frames(gate_between=False)) == []


def test_sustain_raise_at_new_note_is_fine():
    # hard restart: gate off with sustain 0, then gate on with the new SR in the same frame
    frames = [[(CTL, 0x41), (SR, 0x20)], [(CTL, 0x40), (SR, 0)], [(CTL, 0x41), (SR, 0x50)]]
    assert sk.sustain_raises(frames) == []


def test_retrigger_form_is_fine():
    # the renderer's rewrite: gate off at the end of the raising frame, gate on at the start of the next
    frames = [[(CTL, 0x41), (SR, 0x20)], [(SR, 0x30), (CTL, 0x40)], [(CTL, 0x41)], []]
    assert sk.sustain_raises(frames) == []


def test_other_voices_are_tracked_separately():
    v2 = 7 + 4          # voice 2 of SID 1
    frames = [[(v2, 0x41), (v2 + 2, 0x20)], [(v2 + 2, 0x40)]]
    assert sk.sustain_raises(frames) == [(2, 1, 2, 4)]


def test_check_image_fails_on_sustain_raise():
    img = make_image(frames=raise_frames() + [[]] * 0)
    assert any("sustain raises" in p for p in problems_of(img))
