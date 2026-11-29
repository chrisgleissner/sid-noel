#!/usr/bin/env python3
"""Run every audio and video playback check on a hardware capture directory.

Usage: python tools/check_capture.py capture/out/upic/u4b [--reference build/ref4-preview.wav]
           [--scene art/out/upic] [--mp4 video.mp4] [--limit-frames N] [--json]

The directory comes from capture/upic_play.py: report.json, audio.wav, frames/ and, after
capture/upic_check.py --palettes, palettes.npy. Checks whose inputs are missing are reported as SKIP.
Exit status: 0 all executed checks pass, 1 a check failed, 2 nothing could be checked.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_checks as audio  # noqa: E402
import video_checks as video  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


@dataclass
class Result:
    name: str
    problems: list = field(default_factory=list)
    skipped: str = ""

    @property
    def status(self):
        return "SKIP" if self.skipped else ("FAIL" if self.problems else "PASS")


def run_checks(directory, reference=None, scene=None, mp4=None, limit_frames=None) -> list:
    directory = Path(directory)
    results = []

    def add(name, problems=None, skipped=""):
        results.append(Result(name, list(problems or []), skipped))

    report_path = directory / "report.json"
    if report_path.exists():
        report = json.loads(report_path.read_text())
        add("capture report", video.check_capture_report(report))
        add("palette deadlines", video.check_palette_deadlines(report))
    else:
        add("capture report", skipped="no report.json")
        add("palette deadlines", skipped="no report.json")

    wav = directory / "audio.wav"
    if wav.exists():
        rate, x = audio.read_wav(wav)
        add("audio silence", audio.check_silence(x, rate))
        add("audio clipping and DC", audio.check_levels(x))
        add("audio loudness range", audio.check_loudness_range(x, rate))
        if reference:
            ref_rate, ref = audio.read_wav(reference)
            add("audio envelope correlation", audio.check_envelope_correlation(x, rate, ref, ref_rate))
            add("audio clicks against emulation", audio.check_clicks_against_reference(x, rate, ref, ref_rate))
        else:
            add("audio envelope correlation", skipped="no --reference preview")
            add("audio clicks against emulation", skipped="no --reference preview")
    else:
        for name in ("audio silence", "audio clipping and DC", "audio loudness range", "audio envelope correlation",
                     "audio clicks against emulation"):
            add(name, skipped="no audio.wav")

    files = video.frame_files(directory / "frames") if (directory / "frames").is_dir() else []
    scene_json = Path(scene or ROOT / "art/out/upic") / "scene.json"
    if files and scene_json.exists():
        meta = json.loads(scene_json.read_text())
        palettes_path = directory / "palettes.npy"
        palettes = np.load(palettes_path) if palettes_path.exists() else None
        series = video.scan_capture(directory / "frames", meta, palettes, limit_frames)
        add("video frame numbers", video.check_frame_numbers(files[:limit_frames]))
        dup = video.duplicate_frames(series["fire"], series["snow"])
        add("video duplicate frames", [f"{len(dup)} frames identical to their predecessor, first {dup[0] + 1}"] if len(dup) else [])
        add("video fire glitches", video.check_fire(series["fire"]))
        add("video snow animation", video.check_not_frozen("snow area", series["snow"]))
        if palettes is not None:
            add("video lamp animation", video.check_not_frozen("lamp palette", series["lamp"]))
        else:
            add("video lamp animation", skipped="no palettes.npy (run capture/upic_check.py --palettes)")
    else:
        why = "no frames/" if not files else f"no scene.json at {scene_json}"
        for name in ("video frame numbers", "video duplicate frames", "video fire glitches", "video snow animation",
                     "video lamp animation"):
            add(name, skipped=why)

    if mp4:
        add("audio/video sync", audio.check_av_sync(mp4))
    else:
        add("audio/video sync", skipped="no --mp4")
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("directory", type=Path)
    parser.add_argument("--reference", type=Path, help="host preview WAV (tools/preview.py) of the same music")
    parser.add_argument("--scene", type=Path, help="scene directory holding scene.json (default art/out/upic)")
    parser.add_argument("--mp4", type=Path, help="exported video to check for audio/video sync")
    parser.add_argument("--limit-frames", type=int)
    parser.add_argument("--json", action="store_true", help="print machine-readable results")
    args = parser.parse_args(argv)
    results = run_checks(args.directory, args.reference, args.scene, args.mp4, args.limit_frames)
    if args.json:
        print(json.dumps([dict(name=r.name, status=r.status, problems=r.problems, skipped=r.skipped) for r in results], indent=1))
    else:
        for r in results:
            print(f"{r.status:4} {r.name}" + (f": {r.skipped}" if r.skipped else ""))
            for p in r.problems:
                print(f"       {p}")
    if all(r.skipped for r in results):
        return 2
    return 1 if any(r.problems for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
