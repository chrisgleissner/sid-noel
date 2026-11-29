"""Record the diagnostic FLI chart with the normal CIA music IRQ active."""

import argparse
import json
import signal
from collections import Counter
from pathlib import Path

from capture_audio import rest
from capture_video import ULTIMATE_PALETTE, capture_video
from prove import (
    ROOT,
    device_lock,
    interrupted,
    playback_settings,
    playing,
    telemetry,
    upload_release,
)

CHART = (2, 5, 6, 7, 8, 10, 14, 1)


def counters(host):
    data = rest(host, "machine:readmem?address=C098&length=12")
    frames, writes, skipped, peak, changed = (
        int.from_bytes(data[start:end], "little")
        for start, end in ((0, 2), (2, 5), (5, 8), (8, 9), (9, 12))
    )
    return {
        "frames": frames,
        "writes": writes,
        "missed_updates": skipped,
        "peak_gap_mod_256_phi2": peak,
        "non_nominal_gaps": changed,
    }


def chart_errors(directory, top, stride):
    from PIL import Image

    expected = (CHART[(51 + row) % 8] if stride == 1 else CHART[(row // 2) % 8]
                for row in range(200))
    expected = bytes(expected)
    columns = []
    for path in sorted(directory.glob("*.png")):
        with Image.open(path) as picture:
            # Use the center to exclude the leftmost FLI glitch columns.
            columns.append(picture.crop((128, top, 129, top + 200)).tobytes())
    modal = bytes(Counter(row).most_common(1)[0][0] for row in zip(*columns))
    bad_rows = [sum(a != b for a, b in zip(column, expected)) for column in columns]
    transient = [sum(a != b for a, b in zip(column, modal)) for column in columns]
    return {
        "frames": len(columns),
        "rows_checked": 200 * len(columns),
        "bad_rows": sum(bad_rows),
        "worst_frame": max(bad_rows),
        "modal_rows_off_pattern": sum(a != b for a, b in zip(modal, expected)),
        "transient_rows": sum(transient),
        "frames_with_transients": sum(bool(count) for count in transient),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prg", type=Path)
    parser.add_argument("reu", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", default="c64u")
    parser.add_argument("--stride", type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, interrupted)
    cfg = ROOT / "native/sidnoel.cfg"
    with device_lock():
        upload_release(args.host, "/USB2/sid-noel", args.prg, args.reu, cfg)
        for mode in ("pal", "ntsc"):
            output = args.output / mode
            output.mkdir(parents=True, exist_ok=True)
            with (playback_settings(args.host, cfg, "turbo", mode),
                  playing(args.host, args.prg) as start):
                expected_latch = 0x4cc7 if mode == "pal" else 0x4fb3
                if start["latch"] != expected_latch or start["turbo"] != 15:
                    raise RuntimeError(f"unexpected video standard or turbo readback: {start}")
                before = counters(args.host)
                video = capture_video(args.host, None, 11000, output / "frames",
                                      None, mode, seconds=5, palette=ULTIMATE_PALETTE)
                after = counters(args.host)
                finish = telemetry(args.host)
            # Packet stream starts at VIC line 16 in PAL, 31 in NTSC.
            chart = chart_errors(output / "frames", 35 if mode == "pal" else 20, args.stride)
            report = {
                "mode": mode,
                "lines_per_update": args.stride,
                "start": start,
                "finish": finish,
                "before": before,
                "after": after,
                "video": video,
                "chart": chart,
                "settings_restored": True,
            }
            (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
