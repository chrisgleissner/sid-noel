"""tools/digi_check.py on synthetic captures: burst detection, the fit of the capture clock to the frame grid,
pitch, pan law and the pass/fail decisions."""
import digi_check as dc
import numpy as np
import pytest

RATE = 48000


def capture(hits, seconds=20.0, t0=2.0, silence=0.0002, tone=None):
    """Stereo noise floor plus a decaying tone burst of 0.3 s at t0 + frame / FPS for each (frame, freq, left, right)."""
    rng = np.random.default_rng(1)
    n = int(seconds * RATE)
    out = rng.normal(0, silence, (n, 2))
    for frame, freq, left, right in hits:
        i = int((t0 + frame / dc.FPS) * RATE)
        t = np.arange(int(0.3 * RATE)) / RATE
        burst = np.sin(2 * np.pi * freq * t) * np.exp(-t * 6) * 0.2
        out[i:i + len(t), 0] += burst * left
        out[i:i + len(t), 1] += burst * right
    return out


def doc(frames):
    return {"hits": [{"frame": f, "end": f + 15, "sample": "bell", "vol": 32, "pan": 8, "divider": 140, "length": 26400, "bits": 16}
                     for f in frames]}


def test_bursts_and_the_clock_fit_find_the_frame_grid():
    cap = capture([(100, 440, 1, 1), (200, 440, 1, 1), (350, 440, 1, 1)])
    found = dc.bursts(cap, RATE, 1.0, 19.0)
    assert len(found) == 3
    t0, n = dc.fit_offset(found, [100, 200, 350])
    assert n == 3 and t0 == pytest.approx(2.0, abs=0.003)
    assert dc.fit_offset([], [1, 2]) == (None, 0)


def test_played_rate_and_pan_law_follow_the_hardware_model():
    assert dc.played_rate(100, 8) == pytest.approx(6_250_000 / 101.5)
    assert dc.played_rate(100, 16) == pytest.approx(6_250_000 / 102)
    assert dc.pan_gains(8) == (7 / 8, 7 / 8) and dc.pan_gains(0) == (7 / 8, 0.0) and dc.pan_gains(15) == (0.0, 7 / 8)


def test_peak_frequency_is_accurate():
    t = np.arange(RATE) / RATE
    assert dc.peak_frequency(np.sin(2 * np.pi * 523.3 * t), RATE, 0.1, 0.4, 400, 700) == pytest.approx(523.3, rel=0.002)


def test_analyse_passes_a_clean_capture_and_measures_pitch_and_levels():
    frames = [100, 200, 350]
    want = 440 * dc.played_rate(140, 16) / 22050
    cap = capture([(f, want, 1.0, 0.5) for f in frames], seconds=20)
    res = dc.analyse(cap, doc(frames), 0, RATE, {"bell": (440.0, 22050.0)})
    assert res["problems"] == [] and res["matched_hit_times"] == 3
    assert all(abs(h["onset_error_ms"]) < 5 for h in res["hits"])
    assert all(h["left_rms"] > 1.5 * h["right_rms"] for h in res["hits"])
    assert all(abs(h["pitch_hz"] / h["pitch_expected_hz"] - 1) < 0.002 for h in res["hits"])


def test_analyse_reports_wrong_pitch_missing_hits_and_noise_after_the_hits():
    want = 440 * dc.played_rate(140, 16) / 22050
    res = dc.analyse(capture([(100, want * 1.1, 1, 1)]), doc([100]), 0, RATE, {"bell": (440.0, 22050.0)})
    assert any("pitch" in p for p in res["problems"])
    res = dc.analyse(capture([(100, 440, 1, 1)]), doc([100, 300]), 0, RATE)
    assert any("no sound at its onset" in p for p in res["problems"])
    loud = capture([(100, 440, 1, 1), (220, 440, 1, 1)])             # a second sound that the schedule does not know
    assert any("sound after the last hit" in p for p in dc.analyse(loud, doc([100]), 0, RATE)["problems"])
    assert any("no sampler burst" in p for p in dc.analyse(np.zeros((RATE * 3, 2)), doc([100]), 0, RATE)["problems"])
    assert any("no lab hits" in p for p in dc.analyse(np.zeros((RATE, 2)), {"hits": []}, 0, RATE)["problems"])


def test_analyse_flags_an_onset_more_than_a_frame_off_the_grid():
    cap = capture([(100, 440, 1, 1), (200, 440, 1, 1)])
    shifted = doc([100, 200])
    shifted["hits"][1]["frame"] = 201.5                     # one hit scheduled 1.5 frames after its sound
    res = dc.analyse(cap, shifted, 0, RATE)
    assert any("from its schedule" in p for p in res["problems"])


def test_analyse_flags_a_one_shot_that_runs_past_its_sample_and_unequal_repeats():
    cap = capture([(100, 440, 1, 1)])
    short = doc([100])
    short["hits"][0]["length"] = 4000                       # the sample is 45 ms, the capture sounds for 300 ms
    assert any("the sample is" in p for p in dc.analyse(cap, short, 0, RATE)["problems"])
    two = doc([100, 200])
    cap = capture([(100, 440, 1, 1), (200, 440, 0.3, 0.3)])
    assert any("differ in level" in p for p in dc.analyse(cap, two, 0, RATE)["problems"])


def test_main_reads_a_capture_directory(tmp_path, capsys):
    import json
    import wave

    cap = capture([(100, 440, 1, 1)], seconds=8)
    with wave.open(str(tmp_path / "audio.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(cap, -1, 1) * 32767).astype("<i2").tobytes())
    (tmp_path / "digi.json").write_text(json.dumps(doc([100])))
    assert dc.main([str(tmp_path), str(tmp_path), "--lab-at", "0", "--json"]) in (0, 1)
    assert '"problems"' in capsys.readouterr().out
