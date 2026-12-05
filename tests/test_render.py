"""Render a short region with the real SIDWave compiler and check the stream, the statistics and the audio.

Needs the local sidwave checkout (SIDWAVE_DIR, default ../sidwave/sidwave) and node; skipped otherwise.
Takes about two minutes, so it is marked slow and render.
"""

import json
import os
import subprocess

import pytest
import score_checks as sc
import stream_checks as sk

pytestmark = [pytest.mark.slow, pytest.mark.render]


def test_region_one_renders_to_a_sound_stream(cycle, need_sidwave, tmp_path):
    regions, _, _ = cycle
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
    import render_fidelity as rf
    _, sections, *_ = rf.expected_notes(rf.load(str(out / "region-01.yaml")))
    assert img.frames == round(sections[-1][3])          # each section at its own tempo


def test_render_splices_windows_with_no_overlap(cycle, need_sidwave, tmp_path):
    _, _, score = cycle
    image, stats = tmp_path / "excerpt.reu", tmp_path / "excerpt.json"
    subprocess.run(
        ["node", "tools/render_stream.mjs", str(score), "-o", str(image), "--stats", str(stats),
         "--from", "0", "--to", "2", "--window-bars", "1", "--pre-bars", "0", "--post-bars", "0"],
        check=True, cwd=sc.ROOT, stdout=subprocess.DEVNULL,
    )
    splice, = json.loads(stats.read_text())["splices"]
    assert splice["splice"] == splice["boundary"]
    assert sk.check_image(image.read_bytes()) == []
