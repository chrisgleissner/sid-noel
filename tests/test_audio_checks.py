"""Audio detectors on synthetic signals: a clean tone passes, each injected defect is caught."""

import audio_checks as ac
import numpy as np
import pytest
from fixtures import synth

RATE = synth.RATE


@pytest.fixture(scope="module")
def clean():
    return synth.tone(6.0)


def test_clean_tone_passes_every_check(clean):
    assert ac.check_silence(clean, RATE) == []
    assert ac.check_levels(clean) == []
    assert ac.check_clicks(clean, RATE) == []
    assert ac.check_loudness_range(synth.amplitude_modulated(30), RATE) == []


def test_sine_click_ratio_is_about_sqrt_two():
    t = np.arange(RATE) / RATE
    assert 1.2 < ac.click_ratios(np.sin(2 * np.pi * 440 * t), RATE).max() < 1.6


def test_injected_clicks_are_found_at_their_times(clean):
    times = [1.0, 2.5, 4.2]
    found = ac.find_clicks(synth.with_clicks(clean, times), RATE)
    assert len(found) == 3
    assert [round(t, 2) for t, _ in found] == times
    assert all(r > ac.CLICK_RATIO for _, r in found)
    assert "3 clicks" in ac.check_clicks(synth.with_clicks(clean, times), RATE)[0]


def test_one_click_is_enough_to_fail_by_default(clean):
    assert ac.check_clicks(synth.with_clicks(clean, [3.0]), RATE)
    assert ac.check_clicks(synth.with_clicks(clean, [3.0]), RATE, max_clicks=1) == []


def test_start_and_stop_steps_are_not_clicks():
    x = synth.tone(2.0)
    x[0:2] += 0.5
    x[-2:] += 0.5
    assert ac.find_clicks(x, RATE) == []


def test_silence_gap_inside_the_signal(clean):
    x = synth.with_silence(clean, 2.0, 1.5)
    gaps = ac.silence_gaps(x, RATE, min_seconds=1.0)
    assert len(gaps) == 1 and abs(gaps[0][0] - 2.0) < 0.02 and abs(gaps[0][1] - 1.5) < 0.03
    assert "silence of 1.5" in ac.check_silence(x, RATE)[0]


def test_short_pause_is_allowed(clean):
    assert ac.check_silence(synth.with_silence(clean, 2.0, 0.5), RATE, max_seconds=1.0) == []


def test_leading_and_trailing_silence_are_not_gaps(clean):
    x = synth.with_silence(synth.with_silence(clean, 0.0, 2.0), 4.5, 1.5)
    assert ac.check_silence(x, RATE) == []


def test_all_silent_signal():
    assert ac.check_silence(np.zeros(3 * RATE), RATE) == ["the whole signal is silent"]


def test_clipping_is_counted(clean):
    x = synth.with_clipping(clean, 1.0, 0.01)
    assert ac.clipped_samples(x) == int(0.01 * RATE)
    assert "clipped" in ac.check_levels(x)[0]


def test_single_full_scale_sample_is_not_clipping():
    x = synth.tone(1.0)
    x[100] = 1.0
    assert ac.clipped_samples(x) == 0


def test_clipping_on_one_channel_of_a_stereo_signal(clean):
    stereo = np.stack([clean, clean], axis=1)
    stereo[1000:1010, 1] = -1.0
    assert ac.clipped_samples(stereo) == 10


def test_dc_offset(clean):
    x = clean + 0.2
    assert ac.dc_offset(x)[0] == pytest.approx(0.2, abs=1e-3)
    assert "DC offset" in ac.check_levels(x)[0]
    assert ac.check_levels(clean + 0.03) == []  # the C64U output carries about 0.027


def test_loudness_range_and_regions():
    quiet, loud = synth.tone(10, amp=0.01), synth.tone(10, amp=0.4)
    x = np.concatenate([quiet, loud])
    lo, hi, span = ac.loudness_range(x, RATE)
    assert span > 25 and lo < hi
    assert "exceeds" in ac.check_loudness_range(x, RATE)[0]
    regions = ac.loudness_by_region(x, RATE, {"quiet": (0, 10), "loud": (10, 20)})
    assert regions["loud"][1] - regions["quiet"][1] > 25
    assert regions["loud"][2] < 3  # a steady tone has almost no range inside a region


def test_loudness_range_of_nearly_silent_input():
    assert np.isnan(ac.loudness_range(np.zeros(RATE), RATE)[2])
    assert "not enough signal" in ac.check_loudness_range(np.zeros(RATE), RATE)[0]


def test_envelope_correlation_finds_the_offset_of_a_capture():
    ref = synth.amplitude_modulated(120)
    cap = np.concatenate([np.zeros(int(2.0 * RATE)), ref[int(10 * RATE): int(70 * RATE)]])  # lead-in, then 10-70 s
    cap = cap + np.random.default_rng(0).normal(0, 0.002, len(cap))
    corr, offset = ac.envelope_correlation(cap, RATE, ref, RATE)
    assert corr > 0.8
    assert ac.check_envelope_correlation(cap, RATE, ref, RATE) == []
    assert abs(offset - 8.0) < 0.15  # the capture starts at reference time 10 - 2 s


def test_envelope_correlation_survives_a_different_sample_rate():
    ref = synth.amplitude_modulated(60)
    cap = ref[::1][: int(40 * RATE)]
    corr, _ = ac.envelope_correlation(cap[: int(40 * RATE)], 47_983, ref, RATE)
    assert corr > 0.8


def test_envelope_correlation_compensates_clock_drift():
    """A capture whose clock runs 200 ppm fast against the reference still correlates; without the drift
    search a rhythmic envelope loses its alignment over a long recording."""
    from scipy.signal import resample

    ref = synth.amplitude_modulated(600, seed=3)
    n = int(len(ref) * (1 - 200e-6))
    cap = resample(ref, n)
    plain, _ = ac.envelope_correlation(cap, RATE, ref, RATE, drift_ppm=0)
    corr, _ = ac.envelope_correlation(cap, RATE, ref, RATE)
    assert corr > plain
    assert corr > 0.9


def test_segment_correlation_follows_drift_and_rejects_unrelated_audio():
    from scipy.signal import resample

    ref = synth.amplitude_modulated(300, seed=4)
    cap = resample(ref, int(len(ref) * (1 - 2000e-6)))           # 0.6 s behind by the end
    corr, offset = ac.envelope_correlation(cap, RATE, ref, RATE, drift_ppm=0)
    segs = ac.segment_correlations(cap, RATE, ref, RATE, offset)
    assert len(segs) == 5 and min(segs) > 0.9
    assert ac.check_envelope_correlation(cap, RATE, ref, RATE) == []
    other = synth.amplitude_modulated(300, seed=5)
    msg = ac.check_envelope_correlation(other, RATE, ref, RATE)
    assert msg and "median of" in msg[0]


def test_unrelated_audio_fails_the_correlation_check():
    ref = synth.amplitude_modulated(120, seed=1)
    other = synth.amplitude_modulated(60, seed=2)
    assert "envelope correlation" in ac.check_envelope_correlation(other, RATE, ref, RATE)[0]


def test_capture_longer_than_reference_is_handled():
    ref = synth.amplitude_modulated(30)
    cap = np.concatenate([ref, ref[: 10 * RATE]])
    corr, _ = ac.envelope_correlation(cap, RATE, ref, RATE)
    assert corr > 0.8


def test_clicks_against_reference(clean):
    assert ac.check_clicks_against_reference(clean, RATE, clean, RATE) == []
    bad = synth.with_clicks(clean, [1, 2, 3, 4, 5])
    assert "clicks/s" in ac.check_clicks_against_reference(bad, RATE, clean, RATE)[0]
    assert ac.check_clicks_against_reference(bad, RATE, bad, RATE) == []  # music that clicks by design


def test_wav_round_trip(tmp_path, clean):
    synth.write_wav(tmp_path / "a.wav", clean)
    rate, x = ac.read_wav(tmp_path / "a.wav")
    assert rate == RATE and x.shape == (len(clean), 2)
    assert np.abs(x[:, 0] - clean).max() < 1e-4


# --- audio/video sync ------------------------------------------------------------------------------------

needs_ffmpeg = pytest.mark.skipif(not (__import__("shutil").which("ffmpeg") and __import__("shutil").which("ffprobe")),
                                  reason="ffmpeg/ffprobe not installed")


@needs_ffmpeg
def test_synchronised_mp4_passes(tmp_path):
    path = synth.make_mp4(tmp_path / "ok.mp4")
    offset, drift = ac.av_offset_and_drift(path)
    assert abs(offset) < 0.04 and abs(drift) < 0.1
    assert ac.check_av_sync(path) == []


@needs_ffmpeg
def test_audio_offset_is_detected(tmp_path):
    path = synth.make_mp4(tmp_path / "late.mp4", audio_delay=0.5, audio_seconds=3.5)
    assert "audio starts" in ac.check_av_sync(path)[0]


@needs_ffmpeg
def test_duration_drift_is_detected(tmp_path):
    path = synth.make_mp4(tmp_path / "drift.mp4", audio_seconds=6.0, video_seconds=4.0)
    assert any("durations differ" in p for p in ac.check_av_sync(path))


@needs_ffmpeg
def test_mp4_without_audio_is_rejected(tmp_path):
    import subprocess

    path = tmp_path / "silent.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=64x48:rate=25:duration=1",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], check=True)
    with pytest.raises(ValueError, match="one audio and one video"):
        ac.av_offset_and_drift(path)


def test_ffprobe_parsing_and_missing_tool(monkeypatch, tmp_path):
    """The container-timing logic without ffmpeg installed: ffprobe output is faked."""
    import json
    import subprocess
    from types import SimpleNamespace

    probe = {"streams": [{"codec_type": "video", "start_time": "0.000000", "duration": "10.0"},
                         {"codec_type": "audio", "start_time": "0.120000", "duration": "10.5"}]}
    monkeypatch.setattr(ac.shutil, "which", lambda name: "/usr/bin/" + name)
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: SimpleNamespace(stdout=json.dumps(probe)))
    offset, drift = ac.av_offset_and_drift(tmp_path / "x.mp4")
    assert offset == pytest.approx(0.12) and drift == pytest.approx(0.5)
    problems = ac.check_av_sync(tmp_path / "x.mp4")
    assert len(problems) == 2 and "audio starts +120 ms" in problems[0]
    probe["streams"] = probe["streams"][:1]
    with pytest.raises(ValueError, match="one audio and one video"):
        ac.av_offset_and_drift(tmp_path / "x.mp4")
    monkeypatch.setattr(ac.shutil, "which", lambda name: None)
    with pytest.raises(FileNotFoundError):
        ac.ffprobe_streams(tmp_path / "x.mp4")


def test_silence_gap_time_at_a_non_round_rate():
    # 10 ms blocks hold 479 samples at 47,983 Hz; a gap at 1,000 s was reported at 1,001.7 s.
    rate = 47983
    t = np.arange(int(1003 * rate)) / rate
    x = 0.2 * np.sin(2 * np.pi * 220 * t)
    x[int(1000 * rate):int(1001.5 * rate)] = 0
    (start, length), = ac.silence_gaps(np.repeat(x[:, None], 2, axis=1), rate)
    assert abs(start - 1000) < 0.02 and abs(length - 1.5) < 0.02
