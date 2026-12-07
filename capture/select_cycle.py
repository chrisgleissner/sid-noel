#!/usr/bin/env python3
"""Select the first complete music cycle in a capture that starts on the original opening.

The capture's video frame 0 shows engine frame f0, taken from the strict fire-replay alignment
in check.json (capture/upic_check.py --strict --report). The music starts its opening at every
engine frame that is a multiple of the cycle length, so the first such frame inside the capture
is video frame (-f0) % cycle. The cycle length is the frame count in the music REU header.

Prints JSON with start_frame and frames for capture/release_export.py, or exits non-zero when the
alignment is missing or not exact, or when the capture does not hold the whole cycle.
"""

import argparse
import json
from pathlib import Path
import sys
import wave

MAGIC = b"SIDNOEL1\x01"
PAL_FPS = 50.124542


def reu_frames(path):
    with Path(path).open("rb") as f:
        header = f.read(256)
    if len(header) < 12 or header[:9] not in (MAGIC, MAGIC[:8] + b"\x02"):
        raise ValueError(f"{path}: no SIDNOEL1 header")
    return int.from_bytes(header[9:12], "little")


def select(engine_frame0, cycle, video_frames, audio_seconds=None, margin_frames=0):
    """First cycle start in video frames, checked against the captured video and audio."""
    if cycle <= 0:
        raise ValueError("cycle length must be positive")
    start = (-engine_frame0) % cycle
    problems = []
    end = start + cycle + margin_frames
    if end > video_frames:
        problems.append(f"capture has {video_frames} frames, the cycle needs frames {start}..{end - 1}")
    if audio_seconds is not None and audio_seconds < end / PAL_FPS:
        problems.append(f"capture has {audio_seconds:.1f} s of audio, the cycle needs {end / PAL_FPS:.1f} s")
    return start, problems


def alignment(check_path):
    data = json.loads(Path(check_path).read_text())
    a = data.get("alignment") or {}
    if a.get("offset") is None:
        raise ValueError(f"{check_path}: no fire-replay alignment")
    if a.get("mismatches", 1) != 0:
        raise ValueError(f"{check_path}: fire-replay alignment has {a.get('mismatches')} mismatches")
    return int(a["offset"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("capture", type=Path, help="capture directory with check.json, frames/ and audio.wav")
    ap.add_argument("--reu", type=Path, required=True, help="music or scene REU whose header gives the cycle")
    ap.add_argument("--margin-frames", type=int, default=50,
                    help="frames required after the cycle end (default 50, one second)")
    args = ap.parse_args(argv)
    try:
        f0 = alignment(args.capture / "check.json")
        cycle = reu_frames(args.reu)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    video_frames = sum(1 for _ in (args.capture / "frames").glob("*.png"))
    audio_seconds = None
    wav = args.capture / "audio.wav"
    if wav.exists():
        with wave.open(str(wav)) as w:
            audio_seconds = w.getnframes() / w.getframerate()
    start, problems = select(f0, cycle, video_frames, audio_seconds, args.margin_frames)
    print(json.dumps(dict(engine_frame0=f0, cycle=cycle, start_frame=start, frames=cycle,
                          video_frames=video_frames, audio_seconds=audio_seconds, problems=problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
