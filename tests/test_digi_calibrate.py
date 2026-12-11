"""The calibration scene (tools/digi_calibrate.py) and its measurement (tools/calibrate_levels.py) on synthetic audio."""
import json

import calibrate_levels as cl
import digi as D
import digi_calibrate as cal
import digi_merge as dm
import numpy as np
import pytest
import stream_checks as sk
from fixtures import synth

RATE = 48000


def test_the_plan_covers_every_reference_and_the_segments_do_not_overlap():
    segs, total = cal.segments()
    names = [s["name"] for s in segs]
    assert len(names) == len(set(names))
    assert {f"{s}-{w}" for s in cal.SIDS for w in cal.WAVES} <= set(names)
    for bits in (8, 16):
        assert f"cal_sine{bits}-v63-p0-voice0" in names and f"cal_sine{bits}-v63-p15-voice0" in names
        assert {f"cal_sine{bits}-v{v}-p8-voice0" for v in (63, 32, 16)} <= set(names)
    assert "cal_sine8-v63-p8-voice3" in names and "cal_sq16-v63-p8-voice0" in names
    starts = [s["frame"] for s in segs]
    assert all(b - a >= cal.SEG_ON + cal.SEG_OFF for a, b in zip(starts, starts[1:])) and starts[-1] + cal.SEG_ON < total


def test_reference_samples_have_an_exact_full_scale_peak():
    lib = cal.library()
    for name, peak in (("cal_sine8", 127), ("cal_sine16", 32767), ("cal_sq8", 127), ("cal_sq16", 32767)):
        s = lib[name]
        raw = D.pcm(s)
        x = np.frombuffer(raw, np.int8 if s.bits == 8 else "<i2")
        assert np.abs(x).max() == peak and len(x) > 40000
        assert D.divider_for_rate(s.rate, s.bits) == cal.DIVIDER


def test_sid_frames_gate_one_voice_of_one_sid_at_a_time():
    segs, total = cal.segments()
    frames = cal.sid_frames(segs, total)
    assert len(frames) == total and len(frames[0]) == 250
    on = {s["index"]: s for s in segs if s["kind"] == "sid"}
    first = next(s for s in segs if s["kind"] == "sid")
    assert (first["index"] * 25 + 4, 0x11) in frames[first["frame"]]
    assert (first["index"] * 25 + 4, 0x10) in frames[first["frame"] + first["frames"]]
    assert dict(frames[0])[first["index"] * 25 + 24] == 15 and on


def test_build_writes_a_checked_stream_without_the_scene(tmp_path):
    template = synth.make_image([[(i, 0) for i in range(250)]] + [[] for _ in range(50)])
    f = tmp_path / "t.reu"
    f.write_bytes(template)
    segs, total, doc = cal.build(f, tmp_path / "o", full=False)
    image = (tmp_path / "o/music.reu").read_bytes()
    assert image[8] == 2 and int.from_bytes(image[9:12], "little") == total
    assert [p for p in sk.check_image(image) if "header bytes" not in p] == []
    assert len(doc["hits"]) == 18 and json.loads((tmp_path / "o/segments.json").read_text())["total"] == total
    assert dm.read_image(image)[3] == total


def make_capture(doc, amps, t0=1.0, seconds=None):
    """Stereo capture: a 440 Hz tone of amplitude (left, right) = amps[name] in each segment, a little noise."""
    seconds = seconds or doc["total"] / cl.FPS + 3
    rng = np.random.default_rng(2)
    cap = rng.normal(0, 0.0001, (int(seconds * RATE), 2))
    for s in doc["segments"]:
        if s["kind"] == "idle":
            continue
        a = int((t0 + s["frame"] / cl.FPS) * RATE)
        t = np.arange(int(s["frames"] / cl.FPS * RATE)) / RATE
        al, ar = amps(s)
        cap[a:a + len(t), 0] += al * np.sin(2 * np.pi * 440 * t)
        cap[a:a + len(t), 1] += ar * np.sin(2 * np.pi * 440 * t)
    return cap


def amps(s):
    if s["kind"] == "sid":
        return (0.3, 0.1) if s["sid"] == "ultisid1" else (0.1, 0.3)
    k = s["vol"] / 32 * (0.5 if s["sample"].endswith("8") else 0.5)
    pan = s["pan"]
    left, right = (7 if pan < 8 else 7 - (pan - 8)) / 8, (pan if pan < 8 else 7) / 8
    return k * 0.4 * left + k * 0.05 * right, k * 0.05 * left + k * 0.4 * right


def test_measure_and_derive_recover_the_synthetic_mixer(monkeypatch):
    segs, total = cal.segments()
    doc = {"segments": segs, "total": total}
    cap = make_capture(doc, amps)
    run = cl.measure(cap, RATE, doc)
    assert run["t0"] == pytest.approx(1.0, abs=0.004) and run["matched"] >= len(segs) - 3
    setting = cl.combine([run, cl.measure(cap, RATE, doc)])
    assert setting["segments"]["ultisid1-triangle"]["rms"]["spread"][0] == pytest.approx(0, abs=1e-9)
    emulated = {"triangle": 0.1, "sawtooth": 0.1, "pulse": 0.1}
    res = cl.derive(setting, emulated)
    sid = res["sid_path_gain"]["ultisid1"]["triangle"]
    assert sid[0] == pytest.approx(0.3 / np.sqrt(2) / 0.1, rel=0.02) and sid[1] == pytest.approx(0.1 / np.sqrt(2) / 0.1, rel=0.02)
    m = res["matrix16"]
    assert m["LL"] / m["RL"] == pytest.approx(8, rel=0.03) and m["RR"] / m["LR"] == pytest.approx(8, rel=0.03)
    assert res["volume_linearity16"] == pytest.approx([1, 1, 1, 1], rel=0.03)
    assert res["bits_16_over_8"] == pytest.approx([1, 1], rel=0.03) and res["idle_rms_max"] < 0.001


def test_measure_refuses_a_capture_of_another_scene():
    segs, total = cal.segments()
    with pytest.raises(ValueError, match="does not match"):
        cl.measure(np.zeros((RATE * 30, 2)) + 0.0001, RATE, {"segments": segs, "total": total})


def test_one_digit_db_values_get_the_devices_leading_space(monkeypatch):
    """Regression: the neutral mixer cfg (`Vol ... = 0 dB`) was rejected with HTTP 400 because the C64U names the
    value " 0 dB"."""
    import json

    import prove

    assert prove.device_value("0 dB") == " 0 dB" and prove.device_value("-6 dB") == "-6 dB" and prove.device_value("Center") == "Center"
    sent = []
    monkeypatch.setattr(prove, "rest", lambda host, path, method, body, ctype: sent.append(json.loads(body)))
    prove.set_configs("h", {"Audio Mixer": {"Vol Sampler L": "0 dB", "Pan Sampler L": "Center"}})
    assert sent == [{"Audio Mixer": {"Vol Sampler L": " 0 dB", "Pan Sampler L": "Center"}}]
