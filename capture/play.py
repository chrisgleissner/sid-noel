#!/usr/bin/env python3
"""Play an REU image on a C64 Ultimate and record its UDP streams."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import signal
import subprocess
import tempfile
from threading import Event

from capture_audio import capture_audio
from capture_video import PALETTES, capture_video
from prove import (ROOT, SPEEDS, device_lock, interrupted, playback_settings, playing,
                   telemetry, upload_release)


def record(args, prg, cfg, output):
    with playback_settings(args.host, cfg, args.speed, args.mode):
        with playing(args.host, prg) as start:
            mode = "pal" if start["latch"] == 0x4cc7 else "ntsc"
            if args.mode is not None and mode != args.mode:
                raise RuntimeError(f"requested {args.mode.upper()}, player detected {mode.upper()}")
            cancel = Event()
            with ThreadPoolExecutor(max_workers=1) as pool:
                video = None
                if args.video:
                    video = pool.submit(capture_video, args.host, args.ip, 11000,
                                        output / "frames", None, mode, seconds=args.seconds, cancel=cancel,
                                        palette=PALETTES[args.palette])
                try:
                    audio = capture_audio(args.host, args.ip, 11001, output / "audio.wav",
                                          args.seconds, mode)
                    report = dict(reu=str(args.reu), speed=args.speed, requested_seconds=args.seconds,
                                  mode=mode, palette=args.palette, start=start, audio=audio)
                    if video is not None:
                        report["video"] = video.result()
                    report["end"] = telemetry(args.host)
                finally:
                    cancel.set()
    report["settings_restored"] = True
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reu", required=True, type=Path)
    parser.add_argument("--prg", type=Path, help="matching PRG (default: build from --reu)")
    parser.add_argument("--cfg", type=Path, default=ROOT / "native/sidnoel.cfg")
    parser.add_argument("--host", default="c64u")
    parser.add_argument("--ip", help="local address for the UDP receivers (default: infer route)")
    parser.add_argument("--usb", choices="0123", default="2", help="USB volume used for uploads")
    parser.add_argument("--speed", choices=SPEEDS, default="turbo")
    parser.add_argument("--seconds", type=float, required=True)
    parser.add_argument("--video", action="store_true")
    parser.add_argument("--palette", choices=PALETTES, default="capture")
    parser.add_argument("--mode", choices=("pal", "ntsc"), help="set video standard temporarily in RAM")
    parser.add_argument("--output", type=Path, help="new directory for the recording and report")
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("--seconds must be finite and positive")

    signal.signal(signal.SIGTERM, interrupted)
    with device_lock():
        prg = args.prg
        if prg is None:
            subprocess.run([str(ROOT / "native/build.sh"), str(args.reu)], check=True)
            prg = ROOT / "build/sidnoel.prg"
        output = args.output
        if output is None:
            parent = ROOT / "capture/out"
            parent.mkdir(parents=True, exist_ok=True)
            output = Path(tempfile.mkdtemp(prefix="play-", dir=parent))
        else:
            output.mkdir(parents=True)
        print(f"Recording to {output}", flush=True)
        upload_release(args.host, f"/USB{args.usb}/sid-noel", prg, args.reu, args.cfg)
        record(args, prg, args.cfg, output)


if __name__ == "__main__":
    main()
