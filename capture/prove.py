#!/usr/bin/env python3
"""Run the C64U native-player proof, then verify restoration of RAM settings."""

import argparse
from configparser import ConfigParser
from contextlib import contextmanager
import fcntl
import json
import re
import os
import signal
from pathlib import Path
import subprocess
import time
from urllib.parse import quote

from capture_audio import capture_audio, rest
from capture_video import capture_video

ROOT = Path(__file__).resolve().parents[1]
TURBO = "U64 Specific Settings"
SPEEDS = {"off": ("Off", " 1"), "turbo": ("C64U Turbo Registers", "64")}
LOCK = Path("/tmp/sid-noel-c64u.lock")
DEVICE_LOCK = Path("/tmp/1541ultimate-device-locks/c64u.lock")


@contextmanager
def device_lock():
    DEVICE_LOCK.parent.mkdir(exist_ok=True)
    with DEVICE_LOCK.open("a+") as device:
        fcntl.flock(device, fcntl.LOCK_EX)
        while True:
            try:
                with LOCK.open("x") as marker:
                    marker.write(f"{os.getpid()}\n")
                break
            except FileExistsError:
                try:
                    pid = int(LOCK.read_text().strip())
                    if pid > 0:
                        os.kill(pid, 0)
                except ProcessLookupError:
                    LOCK.unlink(missing_ok=True)
                except ValueError:
                    # no owner pid: a marker left by something else (an empty file from a lock test, say);
                    # remove it once it is older than a writer could take to fill it
                    try:
                        if time.time() - LOCK.stat().st_mtime > 10:
                            LOCK.unlink(missing_ok=True)
                    except FileNotFoundError:
                        pass
                except (FileNotFoundError, PermissionError):
                    pass
                time.sleep(1)
        try:
            yield
        finally:
            LOCK.unlink()


def snapshot(host, keys):
    settings = {}
    for store, items in keys.items():
        values = json.loads(rest(host, f"configs/{quote(store)}"))[store]
        settings[store] = {item: values[item] for item in items}
    return settings


def device_value(value):
    """The C64U lists a one-digit dB value with a leading space (" 0 dB") and rejects it without; a cfg file
    read by ConfigParser has the space stripped."""
    return f" {value}" if re.fullmatch(r"\d dB", str(value)) else value


def set_configs(host, settings):
    settings = {store: {name: device_value(value) for name, value in items.items()} for store, items in settings.items()}
    rest(host, "configs", "POST", json.dumps(settings).encode(), "application/json")


def telemetry(host):
    begin = time.monotonic()
    data = rest(host, "machine:readmem?address=C000&length=152")
    end = time.monotonic()
    return dict(when=(begin + end) / 2, request_seconds=end - begin, state=data[0],
                frames=int.from_bytes(data[1:4], "little"), wraps=int.from_bytes(data[4:6], "little"),
                peak=int.from_bytes(data[6:8], "little"), env=f"{int.from_bytes(data[8:10], 'little'):04x}",
                latch=int.from_bytes(data[10:12], "little"), turbo=data[12], loaded=data[13],
                warm_peak=int.from_bytes(data[15:17], "little"), usb=chr(data[17]),
                uci_status=data[18:20].decode("ascii", errors="replace"),
                config_attempts=data[20:24].hex(" "),
                disk_source={0: None, 1: "cwd", 2: "usb", 3: "sd"}.get(data[24], data[24]),
                image_rejections=data[25], build_id=f"{int.from_bytes(data[26:30], 'little'):08x}",
                env_matrix=[data[i:i + 10].hex(" ") for i in range(32, 132, 10)],
                late_music=int.from_bytes(data[132:134], "little"),
                music_dispatch_peak=data[134],
                video_ticks=int.from_bytes(data[136:139], "little"),
                video_updates=int.from_bytes(data[139:142], "little"),
                video_missed=int.from_bytes(data[142:144], "little"),
                render_peak=int.from_bytes(data[144:146], "little"),
                dma_512_ticks=int.from_bytes(data[146:148], "little"),
                cpu_1024_store_ticks=int.from_bytes(data[148:150], "little"),
                video_overrun=int.from_bytes(data[150:152], "little"))


def wait_for_player(host):
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        data = telemetry(host)
        if data["state"] >= 128:
            raise RuntimeError(f"native startup failed: {data}")
        if data["state"] == 2 and data["frames"] >= 205:
            return data
        time.sleep(0.25)
    raise RuntimeError(f"player readiness timed out: {data}")


def stop_player(host):
    data = telemetry(host)
    if data["state"] in (0, 1, 2):
        rest(host, "machine:writemem?address=C00E&data=01", "PUT")
        deadline = time.monotonic() + 35
        while time.monotonic() < deadline:
            data = telemetry(host)
            if data["state"] == 3 or data["state"] >= 128:
                return
            time.sleep(0.05)
        raise RuntimeError(f"could not stop native playback: {data}")


def upload_release(host, directory, prg, reu, cfg):
    for source, filename in ((cfg, "sidnoel.cfg"), (reu, "sidnoel.reu"), (prg, "sidnoel.prg")):
        destination = f"ftp://{host}{quote(directory)}/{filename}"
        subprocess.run(["curl", "-fsS", "--max-time", "30", "--ftp-create-dirs",
                        "-T", str(source), destination], check=True)


@contextmanager
def playback_settings(host, cfg, speed, mode=None, *, require_baseline=False, temporary_baseline=False):
    config = ConfigParser(interpolation=None)
    config.optionxform = str
    with cfg.open() as source:
        config.read_file(source)
    baseline = {store: dict(config[store]) for store in config.sections()}
    keys = {store: list(items) for store, items in baseline.items()}
    keys.setdefault(TURBO, [])
    keys[TURBO] = set(keys[TURBO]) | {"CPU Speed", "Turbo Control"}
    if mode is not None:
        keys[TURBO].add("System Mode")
    original = snapshot(host, keys)
    def differences(current):
        return {store: {name: value for name, value in items.items() if str(current[store][name]).strip() != value}
                for store, items in baseline.items()}

    changes = {store: items for store, items in differences(original).items() if items}
    if require_baseline and changes and not temporary_baseline:
        raise RuntimeError(f"C64U playback settings differ from the baseline: {changes}")
    control, cpu_speed = SPEEDS[speed]
    settings = {"CPU Speed": cpu_speed, "Turbo Control": control}
    if mode is not None:
        settings["System Mode"] = mode.upper()
    try:
        if temporary_baseline and changes:
            set_configs(host, changes)
            if any(differences(snapshot(host, keys)).values()):
                raise RuntimeError("C64U playback baseline did not take effect")
        set_configs(host, {TURBO: settings})
        yield original
    finally:
        set_configs(host, original)
        if snapshot(host, keys) != original:
            raise RuntimeError("RAM settings differ after restore")
        print("Original RAM settings restored and verified", flush=True)


@contextmanager
def playing(host, prg):
    program = prg.read_bytes()
    print("POST /v1/runners:run_prg", flush=True)
    try:
        rest(host, "runners:run_prg", "POST", program, "application/octet-stream")
        start = wait_for_player(host)
        print(json.dumps(start), flush=True)
        yield start
    finally:
        stop_player(host)


def run(host, ip, seconds, usb, modes, output=ROOT / "capture/out"):
    build = ROOT / "build"
    output.mkdir(parents=True, exist_ok=True)
    image = build / "test.reu"
    subprocess.run([str(ROOT / "native/build.sh"), str(image)], check=True)
    prg, cfg = build / "sidnoel.prg", build / "sidnoel.cfg"
    upload_release(host, f"/USB{usb}/sid-noel", prg, image, cfg)
    for name in modes:
        with playback_settings(host, cfg, name) as original:
            (output / "original-config.json").write_text(json.dumps(original, indent=2) + "\n")
            with playing(host, prg) as start:
                mode = "pal" if start["latch"] == 0x4cc7 else "ntsc"
                audio = capture_audio(host, ip, 11001, output / f"{name}.wav", seconds, mode)
                end = telemetry(host)
                print(json.dumps(end), flush=True)
                report = dict(start=start, end=end, audio=audio)
                if name == "off":
                    report["video"] = capture_video(host, ip, 11000, output / "player.png", 1, mode)
                (output / f"{name}.json").write_text(json.dumps(report, indent=2) + "\n")


def interrupted(_signal, _frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="c64u")
    parser.add_argument("--ip")
    parser.add_argument("--usb", choices="0123", default="2")
    parser.add_argument("--seconds", type=float, default=45)
    parser.add_argument("--output", type=Path, default=ROOT / "capture/out")
    parser.add_argument("--speed", choices=("both", "off", "turbo"), default="both")
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, interrupted)
    with device_lock():
        modes = ("off", "turbo") if args.speed == "both" else (args.speed,)
        run(args.host, args.ip, args.seconds, args.usb, modes, args.output)
