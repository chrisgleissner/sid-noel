"""tools/check_capture.py on miniature capture directories with and without injected defects."""

import json

import check_capture as cc
import numpy as np
import pytest
import video_checks as vc
from fixtures import synth

N = 300
META = {"firebox": [0, 0, 60, 40], "window": [40, 0, 60, 10], "lamps": [[2, 45], [3, 50]]}


@pytest.fixture(scope="module")
def scene(tmp_path_factory):
    d = tmp_path_factory.mktemp("scene")
    (d / "scene.json").write_text(json.dumps(META))
    return d


def palettes(n=N, frozen=False):
    p = np.zeros((n, 16, 3), dtype=np.uint8)
    if not frozen:
        p[:, 12, 0] = (np.arange(n) * 3) % 200
    return p


def make(tmp_path, frames=None, audio=None, pal=None, rep=True):
    frames = fire_frames() if frames is None else frames
    audio = synth.amplitude_modulated(N / vc.PAL_FPS) if audio is None else audio
    return synth.write_capture_dir(tmp_path, frames, audio, palettes() if pal is None else pal, None,
                                   report=synth.good_report(N) if rep else None)


def fire_frames():
    return synth.fire_sequence(N)


def status(results):
    return {r.name: r.status for r in results}


def test_clean_capture_passes(tmp_path, scene):
    d = make(tmp_path)
    results = cc.run_checks(d, scene=scene)
    st = status(results)
    assert not [r for r in results if r.problems], [(r.name, r.problems) for r in results if r.problems]
    assert st["video fire glitches"] == st["video snow animation"] == st["video lamp animation"] == "PASS"
    assert st["audio envelope correlation"] == "SKIP"
    assert cc.main([str(d), "--scene", str(scene)]) == 0


def test_foreign_overlay_fails_the_capture(tmp_path, scene, capsys):
    d = make(tmp_path, frames=synth.with_foreign_frames(fire_frames(), at=150, length=2))
    assert cc.main([str(d), "--scene", str(scene)]) == 1
    out = capsys.readouterr().out
    assert "FAIL video fire glitches" in out and "1 fire glitches" in out


def test_clicking_audio_is_caught_against_the_reference(tmp_path, scene):
    ref = synth.amplitude_modulated(N / vc.PAL_FPS)
    synth.write_wav(tmp_path / "ref.wav", ref)
    clicky = synth.with_clicks(ref, [1.0, 2.0, 3.0, 4.0, 5.0], size=0.5)
    d = make(tmp_path / "cap", audio=clicky)
    st = status(cc.run_checks(d, reference=tmp_path / "ref.wav", scene=scene))
    assert st["audio clicks against emulation"] == "FAIL"
    assert st["audio envelope correlation"] == "PASS"
    good = make(tmp_path / "cap2", audio=ref)
    assert status(cc.run_checks(good, reference=tmp_path / "ref.wav", scene=scene))["audio clicks against emulation"] == "PASS"


def test_silent_audio_and_clipping_fail(tmp_path, scene):
    audio = synth.with_clipping(synth.with_silence(synth.amplitude_modulated(N / vc.PAL_FPS), 2.0, 2.0), 0.5, 0.01)
    st = status(cc.run_checks(make(tmp_path, audio=audio), scene=scene))
    assert st["audio silence"] == "FAIL" and st["audio clipping and DC"] == "FAIL"


def test_frozen_snow_and_lamps_fail(tmp_path, scene):
    frames = fire_frames()
    frames[:, 0:10, 40:60] = frames[0, 0:10, 40:60]  # the window area never changes
    d = make(tmp_path, frames=frames, pal=palettes(frozen=True))
    st = status(cc.run_checks(d, scene=scene))
    assert st["video snow animation"] == "FAIL" and st["video lamp animation"] == "FAIL"


def test_duplicate_frames_fail(tmp_path, scene):
    frames = fire_frames()
    frames[100] = frames[99]
    st = status(cc.run_checks(make(tmp_path, frames=frames), scene=scene))
    assert st["video duplicate frames"] == "FAIL"


def test_missing_frame_file_fails(tmp_path, scene):
    d = make(tmp_path)
    (d / "frames" / "000100.png").unlink()
    assert status(cc.run_checks(d, scene=scene))["video frame numbers"] == "FAIL"


def test_report_problems_fail(tmp_path, scene):
    d = make(tmp_path)
    r = json.loads((d / "report.json").read_text())
    r["video"]["missing_frames"] = 7
    (d / "report.json").write_text(json.dumps(r))
    assert status(cc.run_checks(d, scene=scene))["capture report"] == "FAIL"


def test_missing_inputs_are_skipped_and_nothing_to_check_exits_2(tmp_path, scene, capsys):
    assert cc.main([str(tmp_path), "--scene", str(scene)]) == 2
    d = make(tmp_path / "partial", rep=False)
    (d / "palettes.npy").unlink()
    st = status(cc.run_checks(d, scene=scene))
    assert st["capture report"] == "SKIP" and st["video lamp animation"] == "SKIP"
    capsys.readouterr()
    assert cc.main([str(d), "--scene", str(scene), "--json"]) == 0
    assert {r["status"] for r in json.loads(capsys.readouterr().out)} >= {"PASS", "SKIP"}


def test_mp4_sync_is_part_of_the_run(tmp_path, scene):
    import shutil

    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        pytest.skip("ffmpeg not installed")
    d = make(tmp_path / "cap")
    ok = synth.make_mp4(tmp_path / "ok.mp4")
    late = synth.make_mp4(tmp_path / "late.mp4", audio_delay=0.6, audio_seconds=3.4)
    assert status(cc.run_checks(d, scene=scene, mp4=ok))["audio/video sync"] == "PASS"
    assert status(cc.run_checks(d, scene=scene, mp4=late))["audio/video sync"] == "FAIL"


def test_export_detects_an_audio_packet_gap_at_a_repeat_join(tmp_path, monkeypatch):
    import shutil
    import subprocess
    import wave
    from pathlib import Path

    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg not installed")
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "capture"))
    from release_export import OUT_RATE, verify_audio_joins

    frame = np.arange(OUT_RATE)
    mono = (12000 * np.sin(2 * np.pi * 440 * frame / OUT_RATE)).astype("<i2")
    segment = np.column_stack((mono, mono))

    def write_wav(path, samples):
        with wave.open(str(path), "wb") as wav:
            wav.setparams((2, 2, OUT_RATE, 0, "NONE", "not compressed"))
            wav.writeframes(samples.tobytes())

    source = tmp_path / "segment.wav"
    write_wav(source, segment)
    repeated = np.tile(segment, (3, 1))
    wav, encoded = tmp_path / "repeated.wav", tmp_path / "repeated.m4a"
    command = ["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-c:a", "aac", "-b:a", "320k", str(encoded)]
    write_wav(wav, repeated)
    subprocess.run(command, check=True)
    assert len(verify_audio_joins(encoded, source, 3)) == 2

    repeated[OUT_RATE:OUT_RATE + 192] = 0
    write_wav(wav, repeated)
    subprocess.run(command, check=True)
    with pytest.raises(RuntimeError, match="audio join 1"):
        verify_audio_joins(encoded, source, 3)
