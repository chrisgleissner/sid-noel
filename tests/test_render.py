"""Render a short region with the real SIDWave compiler and check the stream, the statistics and the audio.

Needs the local sidwave checkout (SIDWAVE_DIR, default ../sidwave/sidwave) and node; skipped otherwise.
Takes about two minutes, so it is marked slow and render.
"""

import json
import os
import subprocess

import audio_checks as ac
import pytest
import score_checks as sc
import stream_checks as sk

pytestmark = [pytest.mark.slow, pytest.mark.render]


def test_region_one_renders_to_a_sound_stream(cycle, need_sidwave, tmp_path):
    _, doc, _ = cycle
    # Region 1 alone: build it in a fresh process so that the score is that region only.
    import sys

    out = tmp_path / "build"
    subprocess.run([sys.executable, str(sc.ROOT / "music" / "cycle.py"), "1"], check=True, cwd=sc.ROOT,
                   env=dict(os.environ, SIDNOEL_BUILD_DIR=str(out)), stdout=subprocess.DEVNULL)
    reu, stats = tmp_path / "r1.reu", tmp_path / "r1-stats.json"
    delay = (out / "voice-delay.txt").read_text().strip()
    subprocess.run(["node", "tools/render_stream.mjs", str(out / "region-01.yaml"), "-o", str(reu), "--window-bars", "4",
                    "--pre-bars", "2", "--post-bars", "2", "--voice-delay", delay, "--stats", str(stats)],
                   check=True, cwd=sc.ROOT, env=dict(os.environ, TRACE_TIMEOUT_MS="15000"), stdout=subprocess.DEVNULL)
    data = reu.read_bytes()
    assert sk.check_image(data) == []
    assert sk.check_stats(json.loads(stats.read_text())) == []
    img = sk.parse_image(data)
    assert abs(img.frames - 160 * sc.FRAMES_PER_BEAT) < 400  # region length plus pre/post roll


def test_host_preview_of_the_start_of_a_stream_is_clean(tmp_path):
    pytest.importorskip("pyresidfp")
    import preview

    # A held chord from the proof-stream generator, rendered by reSIDfp
    import test_stream

    reu = tmp_path / "proof.reu"
    test_stream.write_image(reu)
    wav = tmp_path / "proof.wav"
    import sys

    argv = sys.argv
    sys.argv = ["preview", str(reu), "-o", str(wav), "--seconds", "4"]
    try:
        preview.main()
    finally:
        sys.argv = argv
    rate, x = ac.read_wav(wav)
    assert ac.check_levels(x, max_dc=0.05) == []
    assert ac.check_silence(x, rate) == []
