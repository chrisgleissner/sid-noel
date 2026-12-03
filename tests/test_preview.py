"""Host preview (reSIDfp) of a short stream, and the checks applied to it."""

import sys

import audio_checks as ac
import pytest
import test_stream

pytest.importorskip("pyresidfp")


def test_preview_of_the_proof_stream_is_clean(tmp_path, monkeypatch):
    import preview

    reu, wav = tmp_path / "proof.reu", tmp_path / "proof.wav"
    test_stream.write_image(reu)
    monkeypatch.setattr(sys, "argv", ["preview", str(reu), "-o", str(wav), "--seconds", "3", "--start", "1"])
    preview.main()
    rate, x = ac.read_wav(wav)
    assert rate == 48000 and 2.9 < len(x) / rate < 3.1
    assert ac.check_levels(x) == []
    assert ac.check_silence(x, rate) == []
    assert ac.check_clicks(x, rate, limit=60) == []


def test_preview_continues_through_the_stream_wrap(tmp_path, monkeypatch):
    import preview
    from test_render_fidelity import build_reu

    reu, wav = tmp_path / "proof.reu", tmp_path / "proof.wav"
    build_reu([[] for _ in range(50)], reu)
    monkeypatch.setattr(sys, "argv", ["preview", str(reu), "-o", str(wav), "--seconds", "1", "--start", "0.5",
                                     "--loop"])
    preview.main()
    rate, x = ac.read_wav(wav)
    assert 0.97 < len(x) / rate < 1.03
