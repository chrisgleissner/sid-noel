"""Video detectors on synthetic frame sequences with injected defects."""

import numpy as np
import pytest
import video_checks as vc
from fixtures.synth import fire_sequence, good_report, with_foreign_frames

BOX = (0, 0, 60, 40)


@pytest.fixture(scope="module")
def smooth():
    return fire_sequence(400)


def test_smooth_fire_has_no_glitches(smooth):
    diffs = vc.region_diffs(smooth, BOX)
    assert len(diffs) == 399
    assert vc.find_glitches(diffs) == []
    assert vc.check_fire(diffs) == []


@pytest.mark.parametrize("length", [1, 2, 3])
def test_foreign_frames_are_flagged(smooth, length):
    bad = with_foreign_frames(smooth, at=200, length=length)
    events = vc.find_glitches(vc.region_diffs(bad, BOX))
    assert len(events) == 1
    assert events[0].first + 1 <= 200 and events[0].last + 1 >= 200 + length - 1
    assert "1 fire glitches" in vc.check_fire(vc.region_diffs(bad, BOX))[0]


def test_a_foreign_frame_every_four_seconds_is_counted(smooth):
    bad = smooth
    for at in range(60, 380, 80):  # 4 injections, 80 frames (1.6 s) apart at least
        bad = with_foreign_frames(bad, at=at, length=2, seed=at)
    events = vc.find_glitches(vc.region_diffs(bad, BOX))
    assert len(events) == 4


def test_glitch_outside_the_fire_box_is_ignored(smooth):
    bad = smooth.copy()
    bad[200, :, 50:] = 0  # damage right of the box
    assert vc.find_glitches(vc.region_diffs(bad, (0, 0, 40, 40))) == []


def test_max_events_allows_known_joins(smooth):
    bad = with_foreign_frames(smooth, at=200)
    assert vc.check_fire(vc.region_diffs(bad, BOX), max_events=1) == []


def test_robust_z_is_not_fooled_by_a_slow_ramp():
    ramp = np.linspace(1000, 3000, 500) + np.random.default_rng(1).normal(0, 10, 500)
    assert vc.robust_z(ramp).max() < 5
    assert vc.robust_z([1, 2]).tolist() == [0, 0]


def test_robust_z_on_a_flat_series_does_not_divide_by_zero():
    z = vc.robust_z(np.full(200, 1500.0))
    assert np.isfinite(z).all() and z.max() == 0


def test_region_diffs_counts_changed_pixels_for_gray_and_rgb():
    a = np.zeros((4, 4), dtype=np.uint8)
    b = a.copy()
    b[1, 1] = 5
    b[2, 2] = 7
    assert vc.region_diffs([a, b], (0, 0, 4, 4)).tolist() == [2]
    rgb_a, rgb_b = np.zeros((4, 4, 3), np.uint8), np.zeros((4, 4, 3), np.uint8)
    rgb_b[0, 0] = (1, 1, 1)
    assert vc.region_diffs([rgb_a, rgb_b], (0, 0, 4, 4)).tolist() == [1]


def test_frozen_stretches():
    series = np.array([5] * 30 + [0] * 150 + [4] * 20 + [0] * 10 + [3] * 10)
    stretches = vc.frozen_stretches(series, fps=50.0, min_seconds=2.0)
    assert stretches == [(30, 3.0)]
    assert "frozen for 3.0 s from frame 31" in vc.check_not_frozen("snow area", series, fps=50.0)[0]
    assert vc.check_not_frozen("snow area", np.array([1, 2, 3])) == []
    assert vc.check_not_frozen("snow area", np.zeros(500)) == ["snow area never changes"]


def test_palette_change_measures_selected_entries():
    pal = np.zeros((4, 16, 3), dtype=np.uint8)
    pal[2, 12] = (3, 0, 0)
    pal[3, 5] = (9, 9, 9)  # not a lamp entry
    assert vc.palette_change(pal, (12, 13)).tolist() == [0, 3, 3]


def test_duplicate_frames():
    assert vc.duplicate_frames([3, 0, 2, 0], [1, 0, 0, 5]).tolist() == [1]


def test_frame_numbers(tmp_path):
    names = [tmp_path / f"{i:06d}.png" for i in range(5)]
    assert vc.check_frame_numbers(names) == []
    assert "not contiguous" in vc.check_frame_numbers(names[:2] + names[3:])[0]
    assert "not contiguous" in vc.check_frame_numbers(names[:2] + [names[1]] + names[2:])[0]
    assert vc.check_frame_numbers([]) == ["no frame files"]
    assert "unexpected" in vc.check_frame_numbers([tmp_path / "x.png"])[0]


def test_good_capture_report_passes():
    assert vc.check_capture_report(good_report()) == []
    assert vc.check_palette_deadlines(good_report()) == []


@pytest.mark.parametrize("path, value, message", [
    (("video", "missing_frames"), 3, "missing_frames = 3"),
    (("video", "gaps"), [[10, 12]], "1 packet gaps"),
    (("video", "late_or_duplicate"), 2, "late_or_duplicate = 2"),
    (("video", "incomplete"), 1, "incomplete = 1"),
    (("audio", "missing"), 4, "audio: missing = 4"),
    (("end", "late_irq"), 1, "engine: late_irq = 1"),
    (("end", "render_late"), 3, "engine: render_late = 3"),
    (("end", "work_skipped"), 1, "engine: work_skipped = 1"),
    (("end", "overruns"), 2, "engine: overruns = 2"),
    (("video", "complete"), 5000, "complete frames"),
])
def test_report_defects(path, value, message):
    report = good_report()
    report[path[0]][path[1]] = value
    assert any(message in p for p in vc.check_capture_report(report))


def test_raster_lateness_during_warmup_is_outside_capture():
    report = good_report()
    report["start"] = {"render_late": 2}
    report["end"]["render_late"] = 2
    assert vc.check_capture_report(report) == []
    report["end"]["render_late"] = 4                      # two from the boundary telemetry reads
    assert vc.check_capture_report(report) == []
    report["end"]["render_late"] = 5
    assert "engine: render_late = 3 during capture" in vc.check_capture_report(report)[0]
    report["samples"] = [{}]                              # one more read during the recording
    assert vc.check_capture_report(report) == []


def test_palette_deadline_misses_are_counted():
    report = good_report()
    report["end"].update(pal_missed=3, pal_late=4, pal_done_late=2)
    assert "9 palette deadline misses" in vc.check_palette_deadlines(report)[0]
    assert vc.check_palette_deadlines({}) == []


def test_palette_deadline_fraction_uses_the_unwrapped_counter():
    # A 2026-12-06 master: 271,407 frames, pal_sent reads 9,263 (271,407 mod 65,536), 25 misses = 0.009 %.
    report = good_report()
    report["end"].update(frames=271_407, pal_sent=9_263, pal_missed=25)
    assert vc.unwrapped_pal_sent(report["end"]) == 271_407
    assert vc.check_palette_deadlines(report) == []
    report["end"].update(pal_missed=300)                     # 0.11 % of the true count still fails
    assert "300 palette deadline misses in 271407 updates" in vc.check_palette_deadlines(report)[0]
    assert vc.unwrapped_pal_sent({"pal_sent": 3_292, "frames": 3_292}) == 3_292


def test_robust_z_low_first_value_does_not_flag_the_next_frames():
    # Fire change counts from a C64U probe: the first difference is low, the rest are normal.
    rng = np.random.default_rng(1)
    series = np.concatenate(([1459, 1627, 1759, 1783, 1795], 1650 + rng.normal(0, 90, 300)))
    assert vc.find_glitches(series) == []


def test_robust_z_still_flags_a_glitch_at_the_start():
    rng = np.random.default_rng(2)
    series = 1650 + rng.normal(0, 90, 300)
    series[2] = 9000
    events = vc.find_glitches(series)
    assert [(e.first, e.last) for e in events] == [(2, 2)]
