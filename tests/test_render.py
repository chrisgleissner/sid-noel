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
    check_sampler_records(data, out, stats, reu)


def check_sampler_records(data, out, stats, reu):
    """Region 1 has three sample hits: the stream is version 2 with SIDWave's sampler writes at the frames of the
    hits (the manifest build/region-01.digi.json), and SIDWave's bank sits next to it."""
    import digi_bank
    import digi_merge as dm
    assert data[8] == 2
    _, _, stream, _ = dm.read_image(data)
    frames, _ = dm.parse_stream(stream)
    records = [[r[1:] for r in fr if r[0] == dm.SAMPLER] for fr in frames]
    hits = json.loads((out / "region-01.digi.json").read_text())["hits"]
    assert len(hits) == 3
    for h in hits:
        base = h["voice"] * 32
        start = dict(records[h["frame"]])
        assert records[h["frame"]][0] == (base, 0)                                    # control 0 first
        assert (start[base + 0x0E] << 8 | start[base + 0x0F]) == h["divider"]
        assert (start[base + 1], start[base + 2], start[base]) == (h["vol"], h["pan"], 0x01)
        stops = [f for f in range(h["end"] - 2, h["end"] + 3) if (base, 0) in records[f] and (base + 1, 0) in records[f]]
        assert stops, f"no stop of voice {h['voice']} near frame {h['end']}"
    assert sum(map(len, records)) == json.loads(stats.read_text())["sampler"]["writes"]
    manifest, bank = digi_bank.read_ua(reu)
    assert manifest["base"] == digi_bank.BANK_BASE and set(manifest["samples"]) == {h["sample"] for h in hits}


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
