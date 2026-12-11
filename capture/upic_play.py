#!/usr/bin/env python3
"""Run the uPic engine (native/upic) on a C64 Ultimate, record audio and the full
384x272 VIC stream, and read the engine telemetry at $0340."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import signal
import subprocess
import time
from threading import Event

from capture_audio import capture_audio, rest
from capture_video import capture_video
from prove import ROOT, device_lock, interrupted, playback_settings, upload_release

TELEMETRY = 0x0340


def u16(d, i):
    return int.from_bytes(d[i:i + 2], "little")


def u24(d, i):
    return int.from_bytes(d[i:i + 3], "little")


def telemetry(host):
    begin = time.monotonic()
    raw = rest(host, "machine:readmem?address=0200&length=512")
    end = time.monotonic()
    v = raw[0x40:0x100]            # engine variables at $0240
    d = raw[0x140:0x200]           # telemetry at $0340
    return dict(
        when=(begin + end) / 2, state=d[0], frames=u24(d, 1), wraps=u16(d, 4),
        env=f"{u16(d, 6):04x}", turbo=d[8], loaded=d[9], disk_source=d[0x0b], rejections=d[0x0c],
        build_id=f"{int.from_bytes(d[0x0d:0x11], 'little'):08x}",
        uci_status=d[0x11:0x13].decode("ascii", errors="replace"), usb=chr(d[0x13]) if d[0x13] else "",
        vframes=u24(d, 0x18), late_irq=u16(d, 0x1b), irq_peak=u16(d, 0x1d), music_peak=u16(d, 0x1f),
        work_peak=u16(d, 0x21), overruns=u16(d, 0x23), dma512_min=u16(d, 0x25), dma512_max=u16(d, 0x27),
        pal_sent=u16(d, 0x29), pal_ok=u16(d, 0x2b), pal_err=u16(d, 0x2d), pal_latency_hist=list(d[0x2f:0x37]),
        pal_last_status=d[0x37:0x39].decode("ascii", errors="replace"), render_end=d[0x39],
        entry_line=d[0x3a], hook_peak=u16(d, 0x3b), work_skipped=u16(d, 0x3d), restore_ok=d[0x3f],
        pal_saved=d[0x40:0x70].hex(), pal_read=d[0x70:0xa0].hex(),
        block_53=[u24(d, 0xa0 + 3 * i) for i in range(5)], block_52=[u24(d, 0xaf + 3 * i) for i in range(5)],
        restore_status=d[0xbe:0xc0].decode("ascii", errors="replace"),
        warmed=v[0x3c], fire_frame=u16(v, 0x3d), vars=v.hex(),
        u1_tick_hist=[u16(v, 0x40 + 2 * i) for i in range(16)], u1_tick_max=u16(v, 0x60),
        u1_deferred=u16(v, 0x62), u1_readback_ok=v[0x64], u1_readback_len=v[0x65],
        pal_late=u16(v, 0x40), jumps_taken=u16(v, 0x42), fire_skipped=u16(v, 0x44), snow_skipped=u16(v, 0x46),
        pal_done_late=u16(v, 0x48), work_line=v[0x4a], effects_peak=u16(v, 0x4c), pal_missed=u16(v, 0x4e),
        render_late=u24(v, 0x50), sampler_ok=v[0x60], sampler_records=u16(v, 0x61))


def wait_for_engine(host, frames=260):
    deadline = time.monotonic() + 40
    data = None
    while time.monotonic() < deadline:
        data = telemetry(host)
        if data["state"] >= 128:
            raise RuntimeError(f"uPic startup failed: {data}")
        if data["state"] == 2 and data["vframes"] >= frames:
            return data
        time.sleep(0.25)
    raise RuntimeError(f"uPic readiness timed out: {data}")


def stop_engine(host):
    data = telemetry(host)
    if data["state"] in (0, 1, 2):
        rest(host, f"machine:writemem?address={TELEMETRY + 0x0a:04X}&data=01", "PUT")
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            data = telemetry(host)
            if data["state"] == 3 or data["state"] >= 128:
                return data
            time.sleep(0.05)
        raise RuntimeError(f"could not stop the uPic engine: {data}")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reu", required=True, type=Path)
    parser.add_argument("--prg", required=True, type=Path)
    parser.add_argument("--cfg", type=Path, default=ROOT / "native/sidnoel.cfg")
    parser.add_argument("--host", default="c64u")
    parser.add_argument("--ip")
    parser.add_argument("--usb", choices="0123", default="2")
    parser.add_argument("--seconds", type=float, required=True)
    parser.add_argument("--video", action="store_true")
    parser.add_argument("--no-upload", action="store_true")
    parser.add_argument("--temporary-baseline", action="store_true",
                        help="apply the supplied SID and mixer settings in RAM and restore them after capture")
    parser.add_argument("--samples", type=float, default=0,
                        help="telemetry interval in seconds; 0 = only before and after the capture. "
                             "REST memory reads stall the CPU and displace the uPic picture")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("--seconds must be finite and positive")
    signal.signal(signal.SIGTERM, interrupted)
    args.output.mkdir(parents=True)
    with device_lock():
        report = dict(reu=str(args.reu), prg=str(args.prg), seconds=args.seconds)
        with playback_settings(args.host, args.cfg, "turbo", "pal", require_baseline=True,
                               temporary_baseline=args.temporary_baseline):
            if not args.no_upload:
                upload_release(args.host, f"/USB{args.usb}/sid-noel", args.prg, args.reu, args.cfg)
            try:
                print("POST /v1/runners:run_prg", flush=True)
                rest(args.host, "runners:run_prg", "POST", args.prg.read_bytes(), "application/octet-stream")
                report["start"] = start = wait_for_engine(args.host)
                print(json.dumps({k: start[k] for k in ("state", "vframes", "frames", "build_id", "env")}),
                      flush=True)
                cancel = Event()
                samples = []
                with ThreadPoolExecutor(max_workers=2) as pool:
                    video = None
                    if args.video:
                        video = pool.submit(capture_video, args.host, args.ip, 11000, args.output / "frames",
                                            None, "pal", seconds=args.seconds, cancel=cancel)

                    def sampler():
                        while not cancel.is_set():
                            samples.append(telemetry(args.host))
                            cancel.wait(args.samples)
                    sampling = pool.submit(sampler) if args.samples > 0 else None
                    try:
                        report["audio"] = capture_audio(args.host, args.ip, 11001, args.output / "audio.wav",
                                                        args.seconds, "pal")
                        if video is not None:
                            report["video"] = video.result()
                    finally:
                        cancel.set()
                    if sampling is not None:
                        sampling.result()
                report["samples"] = samples
                report["end"] = telemetry(args.host)
            finally:
                report["stopped"] = stop_engine(args.host)
        report["settings_restored"] = True
        (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
        end, stopped = report["end"], report["stopped"]
        print(json.dumps({k: end[k] for k in end if k not in ("pal_saved", "pal_read")}, indent=1))
        print("restore_ok", stopped["restore_ok"], stopped["restore_status"],
              "palette restored" if stopped["pal_read"] else "")


if __name__ == "__main__":
    main()
