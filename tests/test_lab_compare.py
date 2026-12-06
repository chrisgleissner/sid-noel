"""tools/lab_compare.py on short synthetic signals."""

import json
import wave

import lab_compare as lc
import numpy as np
import pytest

SR = lc.SR


def sine(f, secs, amp=0.5):
    t = np.arange(int(SR * secs)) / SR
    return amp * np.sin(2 * np.pi * f * t)


def write_wav(path, x, rate=SR, channels=1):
    data = (np.clip(x, -1, 1) * 32767).astype("<i2")
    if channels == 2:
        data = np.repeat(data, 2)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(data.tobytes())


def test_read_mono_stereo_and_resample(tmp_path):
    x = sine(440, 0.5)
    write_wav(tmp_path / "a.wav", x)
    write_wav(tmp_path / "b.wav", x, channels=2)
    write_wav(tmp_path / "c.wav", sine(440, 0.5)[::2][: SR // 4], rate=SR // 2)
    assert np.allclose(lc.read(tmp_path / "a.wav"), x, atol=1e-3)
    assert np.allclose(lc.read(tmp_path / "b.wav"), x, atol=1e-3)
    assert abs(len(lc.read(tmp_path / "c.wav")) - SR // 2) <= 2
    assert len(lc.read(tmp_path / "a.wav", rate=SR // 2)) == len(x) * 2


def test_envelope_and_onset():
    x = np.concatenate([np.zeros(SR // 2), sine(300, 0.5)])
    env = lc.envelope(x)
    assert len(env) == 100
    assert env[:40].max() < env[60:].min()
    assert abs(lc.onset(x) - SR // 2) < 200


def test_interharmonic_clean_vs_noisy():
    rng = np.random.default_rng(1)
    clean = sine(440, 2)
    noisy = clean + 0.05 * rng.standard_normal(len(clean))
    assert lc.interharmonic(noisy, 440) > lc.interharmonic(clean, 440) + 10


def test_bursts_steady_tone_vs_crackle():
    rng = np.random.default_rng(2)
    quiet = 0.001 * rng.standard_normal(SR * 2)
    crackle = quiet.copy()
    crackle[::SR // 20] += 0.8
    assert lc.bursts(crackle) > 5 * lc.bursts(quiet)


def test_shifted_positive_negative_and_short():
    hw = np.arange(10.0)
    assert list(lc.shifted(hw, 2, 5)) == [2, 3, 4, 5, 6]
    assert list(lc.shifted(hw, -2, 5)) == [0, 0, 0, 1, 2]
    assert list(lc.shifted(hw, 8, 5)) == [8, 9, 0, 0, 0]


def test_align_finds_known_delay():
    rng = np.random.default_rng(3)
    emu = 0.2 * rng.standard_normal(SR * 22)
    delay = 4800
    hw = np.concatenate([np.zeros(delay), emu])
    off = lc.align(hw, emu, search_s=1)
    assert off == -delay or off == delay
    assert len(lc.shifted(hw, off, len(emu))) == len(emu)


def test_main_prints_table_and_writes_png(tmp_path, capsys):
    pytest.importorskip("matplotlib")
    rng = np.random.default_rng(4)
    emu = 0.2 * rng.standard_normal(SR * 22)
    write_wav(tmp_path / "emu.wav", emu)
    write_wav(tmp_path / "hw.wav", emu)
    lab = dict(fps=50.0, notes=[dict(config="cfg", midi=69, on=10, off=60), dict(config="cfg", midi=72, on=100, off=150)])
    (tmp_path / "lab.json").write_text(json.dumps(lab))
    png = tmp_path / "png"
    lc.main([str(tmp_path / "hw.wav"), str(tmp_path / "emu.wav"), str(tmp_path / "lab.json"), "--png", str(png)])
    out = capsys.readouterr().out
    assert "aligned at hw sample" in out and out.count("cfg") >= 2
    assert (png / "cfg.png").exists()
    assert len(json.loads((png / "notes.json").read_text())) == 2
