"""Host sampler model (tools/sampler_model.py) and its use in the preview (tools/preview.py)."""
import sys

import digi as D
import digi_bank as bank
import digi_merge as dm
import numpy as np
import pytest
import sampler_model as sm
from fixtures import synth

RATE = 48000


def model_for(sample, **kw):
    """A model whose bank holds `sample`'s PCM at the bank base, plus a hit schedule helper."""
    data = D.pcm(sample)
    return sm.SamplerModel(sm.bank_reader(data), rate=RATE, **kw), len(data)


def play(model, length, bits, vol=32, pan=8, divider=283, voice=0, repeat=None):
    sched = D.Schedule(D.TEST_SAMPLES)
    h = D.Hit(0, voice, "x", vol, pan, divider, length, bits, repeat, None)
    for off, val in D.start_writes(h, bank.SAMPLER_REU_BASE + bank.BANK_BASE):
        model.write(off, val)
    assert sched


def test_pan_law_is_the_sampler_accu_law():
    assert sm.pan_gains(0) == (7 / 8, 0) and sm.pan_gains(15) == (0, 7 / 8)
    assert sm.pan_gains(7) == (7 / 8, 7 / 8) and sm.pan_gains(8) == (7 / 8, 7 / 8)
    assert sm.pan_gains(4)[1] == pytest.approx(0.5)


def test_playback_rate_follows_the_divider():
    sample = D.TEST_SAMPLES["test_tone"]
    model, n = model_for(sample)
    play(model, n, 8, divider=283)
    left, right = model.render(RATE)
    zc = np.nonzero(np.diff((left[:2000] > 0).astype(int)) > 0)[0]
    freq = RATE / np.mean(np.diff(zc))
    want = 441.0 * D.rate(283, 8) / 22050.0                 # the 441 Hz tone, stored for 22050 Hz
    assert freq == pytest.approx(want, rel=0.01)


def test_volume_and_pan_scale_the_outputs():
    sample = D.TEST_SAMPLES["test_noise"]
    model, n = model_for(sample)
    play(model, n, 8, vol=32, pan=15)
    left, right = model.render(2000)
    ref, _ = model_for(sample)
    play(ref, n, 8, vol=16, pan=15)
    _, r2 = ref.render(2000)
    assert np.abs(left).max() == 0 and np.abs(right).max() > 0.1
    assert np.abs(r2).max() == pytest.approx(np.abs(right).max() / 2, rel=0.02)


def test_a_stopped_voice_holds_its_level_and_volume_zero_silences_it():
    sample = D.TEST_SAMPLES["test_tone"]
    model, n = model_for(sample)
    play(model, n, 8)
    model.render(300)
    level = model.voices[0].level
    model.write(0, 0)
    held, _ = model.render(50)
    assert level != 0 and np.allclose(held, held[0]) and abs(held[0]) > 0
    model.write(1, 0)
    silent, _ = model.render(50)
    assert not silent.any()


def test_a_sample_ends_at_level_zero_with_the_zero_tail():
    model, n = model_for(D.TEST_SAMPLES["test_noise"])
    play(model, n, 8)
    left, _ = model.render(RATE)
    assert left[-1000:].max() == 0 and left[:3000].any()


def test_a_loop_keeps_playing_past_the_sample_length():
    sample = D.TEST_SAMPLES["test_tone"]
    model, n = model_for(sample)
    play(model, n, 8, repeat=(0, 2204))
    left, _ = model.render(RATE)                              # the tone is 0.1 s long
    assert np.abs(left[-2000:]).max() > 0.1
    model.write(0, 0)
    assert abs(model.voices[0].level) <= 1


def test_writes_to_unreachable_voices_are_ignored():
    model, _ = model_for(D.TEST_SAMPLES["test_noise"])
    model.write(7 * 32, 1)
    assert not model.voices[0].playing


def test_preview_mixes_the_sampler(tmp_path, monkeypatch, capsys):
    pytest.importorskip("pyresidfp")
    import audio_checks as ac
    import preview

    sample = D.TEST_SAMPLES["test_bell"]
    pcm = D.pcm(sample)
    entries, data = bank.pack([("test_bell", pcm)])
    h = D.Hit(0, 0, "test_bell", 40, 15, D.divider_for_rate(sample.rate, 16), len(pcm), 16, None, None)
    events = {"2": [list(w) for w in D.start_writes(h, bank.SAMPLER_REU_BASE + entries["test_bell"]["offset"])]}
    img = dm.merge(synth.make_image([[(i, 0) for i in range(250) if i % 25 != 24]] + [[] for _ in range(99)]), events)
    reu, wav = tmp_path / "v2.reu", tmp_path / "v2.wav"
    reu.write_bytes(img)
    bank.write(tmp_path, {"test_bell": entries["test_bell"]}, data)
    argv = ["preview", str(reu), "-o", str(wav), "--seconds", "1.5", "--bank", str(tmp_path), "--sampler-level", "4",
            "--absolute"]
    # The ten emulated SIDs start from a random power-on state, so the default peak normalisation (set by the start-up
    # transient) changes between runs. In absolute units the two renders differ only by the sampler channel in the
    # window: about 0.09 against SID differences of about 1e-3 (measured over repeated runs).
    monkeypatch.setattr(sys, "argv", argv)
    preview.main()
    rate, x = ac.read_wav(wav)
    window = slice(int(0.3 * rate), int(0.8 * rate))
    monkeypatch.setattr(sys, "argv", [*argv, "--no-sampler"])
    preview.main()
    without = ac.read_wav(wav)[1]
    assert np.abs(x[window] - without[window]).max() > 0.05
    monkeypatch.setattr(sys, "argv", ["preview", str(reu), "-o", str(wav), "--seconds", "1.5", "--bank", str(tmp_path / "none")])
    preview.main()
    assert "no sample bank" in capsys.readouterr().err


def test_preview_reproduces_the_measured_hardware_levels(tmp_path, monkeypatch):
    """The calibration scene (tools/digi_calibrate.py) through tools/preview.py with the calibrated constants gives the
    rms of the C64U capture (docs/STATE.md "Calibration"): UltiSID 1 triangle, and a full-scale 16 bit sine at volume 63,
    pan 8, at the shipped mixer setting. Changing a constant of sampler_model.CALIBRATION makes this fail."""
    import json
    import sys
    import wave

    import digi_calibrate as cal
    import preview
    from fixtures import synth

    template = tmp_path / "t.reu"
    template.write_bytes(synth.make_image([[(i, 0) for i in range(250)]] + [[] for _ in range(50)]))
    cal.build(template, tmp_path / "cal", full=False)
    segs = {s["name"]: s for s in json.loads((tmp_path / "cal/segments.json").read_text())["segments"]}

    def render(name):
        out = tmp_path / f"{name}.wav"
        start = (segs[name]["frame"] + 15) / 50.125
        monkeypatch.setattr(sys, "argv", ["preview", str(tmp_path / "cal/music.reu"), "-o", str(out), "--bank", str(tmp_path / "cal"),
                                          "--start", f"{start:.4f}", "--seconds", "1.2", "--absolute"])
        preview.main()
        with wave.open(str(out)) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2) / 32768.0
        return x.std(axis=0)

    tri = render("ultisid1-triangle")
    assert tri == pytest.approx([0.0872, 0.0281], rel=0.06)           # hardware: 0.08716, 0.02815
    sine = render("cal_sine16-v63-p8-voice0")
    assert sine == pytest.approx([0.1879, 0.1879], rel=0.03)          # hardware: 0.18785


def test_voice_started_before_a_preview_window_continues_in_the_window():
    """preview.py replays every sampler record from frame 0 and renders the skipped frames, so a window that opens
    while a sample is sounding equals the same span of the from-zero render."""
    pcm = np.sin(np.arange(4000) / 7.0)
    data = bytes((pcm * 100).astype(np.int8).tobytes())
    n1, n2 = 957, 2000
    model = sm.SamplerModel(sm.bank_reader(data), rate=RATE)
    play(model, len(data), 8)
    model.render(n1)                                   # frames before the window: rendered, not collected
    window = np.stack(model.render(n2))
    model = sm.SamplerModel(sm.bank_reader(data), rate=RATE)
    play(model, len(data), 8)
    full = np.stack(model.render(n1 + n2))
    assert window.any()
    assert np.allclose(window, full[:, n1:])


def test_window_without_samples_is_silent():
    model = sm.SamplerModel(sm.bank_reader(b"\0" * 16), rate=RATE)
    left, right = model.render(957)
    assert not left.any() and not right.any()


def test_zero_length_read_is_silent_not_an_error():
    model = sm.SamplerModel(lambda address, length, bits: np.zeros(0), rate=RATE)
    play(model, 100, 8)
    left, right = model.render(957)
    assert not left.any() and not right.any()
