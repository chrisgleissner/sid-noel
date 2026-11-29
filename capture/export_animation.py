#!/usr/bin/env python3
"""Export C64U animation frames and measure changes in VIC colour indices."""

import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw


REGIONS = {
    "fire": (96, 76, 224, 140),
    "window": (260, 10, 320, 122),
    "tree": (16, 23, 80, 123),
    "candle_left": (96, 24, 130, 55),
    "candle_middle": (144, 23, 177, 55),
    "candle_right": (192, 24, 227, 57),
    "hearth_and_rug": (70, 142, 245, 197),
}


def little(data):
    return int.from_bytes(data, "little")


def static_mask(reu):
    with reu.open("rb") as source:
        header = source.read(256)
        if header[29:33] != b"ANM1":
            raise ValueError("expected a native animation REU image")
        source.seek(little(header[18:21]) + 0x2800)
        tables = source.read(0x3600)
        source.seek(little(header[18:21]) + 0x6000)
        candles = source.read(0x1800)
    bitmap = set(lo | hi << 8 for lo, hi in zip(tables[:512], tables[512:1024]))
    screen = []
    snow = np.frombuffer(tables[0x400:0x1400], dtype="u1").reshape(128, 32)
    for channel in range(tables[0x1400]):
        start = 0x1401 + 7*channel
        pointer = little(tables[start:start+2])
        count = tables[start+2]
        if count & 0x80:
            data, offset, stride = candles, pointer - 0x4800, 66
        else:
            data, offset, stride = tables, pointer - 0x8000, 34
        for row in range(count & 0x7f):
            record = offset + stride*row
            bitmap.add(little(data[record:record+2]))
    for cell in range(tables[0x3400]):
        start = 0x3421 + 3*cell
        screen.append(little(tables[start:start+2]) - 0x4400)

    mask = np.ones((200, 320), dtype=bool)
    mask[:128, 256:] &= ~np.repeat(snow.astype(bool), 2, axis=1)
    for address in bitmap:
        if 0x6000 <= address < 0x6000 + 8000:
            cell, row = divmod(address - 0x6000, 8)
            y, x = cell // 40 * 8 + row, cell % 40 * 8
            mask[y, x:x+8] = False
    for cell in screen:
        y, x = cell // 40 * 8, cell % 40 * 8
        mask[y:y+8, x:x+8] = False
    return mask


def contact_sheet(frames, crop, first, output):
    gap = 8
    columns = 4
    grid = {
        "fire": (gap, 32),
        "window": (gap, 320),
        "tree": (5*gap + 4*60, 320),
    }
    sheet = Image.new("RGB", (576, 792), "#181818")
    draw = ImageDraw.Draw(sheet)
    draw.text((gap, gap), f"Frames {first:04d}-{first+15:04d}, reading left to right", fill="white")
    for key, title in (("fire", "Fire"), ("window", "Snow"), ("tree", "Tree")):
        left, top = grid[key]
        draw.text((left, top), title, fill="white")
    for i, picture in enumerate(frames[first:first+16]):
        with Image.open(picture) as frame:
            frame = frame.crop(crop).convert("RGB")
        for key, (left, top) in grid.items():
            tile = frame.crop(REGIONS[key])
            x = left + i % columns * (tile.width + gap)
            y = top + 18 + i // columns * (tile.height + 2)
            sheet.paste(tile, (x, y))
    sheet.save(output)


def motion_metrics(frames, crop, static):
    masks = {}
    for name, (x0, y0, x1, y1) in REGIONS.items():
        mask = np.zeros((200, 320), dtype=bool)
        mask[y0:y1, x0:x1] = True
        masks[name] = mask
    masks["static"] = static
    masks["whole_picture"] = np.ones_like(static)
    counts = {key: [] for key in masks}
    previous = None
    for filename in frames:
        with Image.open(filename) as frame:
            current = np.asarray(frame.crop(crop))
        if previous is not None:
            changed = current != previous
            for name, mask in masks.items():
                counts[name].append(int(np.count_nonzero(changed & mask)))
        previous = current
    metrics = {}
    for name, values in counts.items():
        area = int(masks[name].sum())
        metrics[name] = dict(area_pixels=area, mean_fraction=np.mean(values)/area,
                             p95_fraction=np.percentile(values, 95)/area,
                             max_fraction=max(values)/area,
                             still_transitions=values.count(0))
    return dict(frames=len(frames), transitions=len(frames)-1, regions=metrics)


def export(recording, output, crop, report):
    left, top, *_ = crop
    frame_rate = (report["video"]["complete"] - 1) / report["video"]["wall_seconds"]
    scale = 50 / frame_rate
    offset = report["audio"]["first_monotonic"] - report["video"]["first_monotonic"]
    video = f"format=rgb24,crop=320:200:{left}:{top}:exact=1,scale=1280:800:flags=neighbor,setsar=1"
    tempo = f"atempo={scale:.8f}"
    if offset < 0:
        sound = f"atrim=start={-offset:.8f},asetpts=PTS-STARTPTS,{tempo},apad"
    else:
        delay = round(offset * round(report["audio"]["sample_rate"]) / scale)
        sound = f"{tempo},adelay={delay}S:all=1,apad"
    duration = report["video"]["complete"] / 50
    base = ["ffmpeg", "-hide_banner", "-loglevel", "warning", "-nostdin",
            "-stats", "-stats_period", "5", "-filter_threads", "2",
            "-framerate", "50", "-i", str(recording / "frames/%06d.png"),
            "-i", str(recording / "audio.wav"),
            "-map", "0:v:0", "-map", "1:a:0", "-vf", video, "-af", sound,
            "-t", f"{duration:.3f}", "-threads", "6"]
    formats = {
        "fireplace-lossless.mkv": [
            "-c:v", "libx264rgb", "-preset", "ultrafast", "-qp", "0", "-pix_fmt", "rgb24",
            "-c:a", "pcm_s16le",
        ],
        "fireplace-preview.mp4": [
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        ],
    }
    for filename, codec in formats.items():
        target = output / filename
        if target.exists():
            raise FileExistsError(target)
        with TemporaryDirectory(prefix="encode-", dir=output) as workspace:
            temporary = Path(workspace) / filename
            subprocess.run(base + codec + [str(temporary)], check=True)
            os.link(temporary, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path, help="PAL capture/play.py output directory")
    parser.add_argument("reu", type=Path, help="animated image used for that recording")
    parser.add_argument("output", type=Path)
    parser.add_argument("--first", type=int, default=51, help="first frame in the contact sheet")
    parser.add_argument("--analysis-only", action="store_true")
    args = parser.parse_args()
    report = json.loads((args.recording / "report.json").read_text())
    if report["mode"] != "pal" or report["video"]["height"] != 272:
        parser.error("expected a PAL capture")
    frames = sorted((args.recording / "frames").glob("*.png"))
    if len(frames) != report["video"]["complete"] or not 0 <= args.first <= len(frames) - 16:
        parser.error("frame sequence is incomplete or contact sheet is out of bounds")
    args.output.mkdir(parents=True, exist_ok=True)
    crop = (32, 35, 352, 235)
    contact_sheet(frames, crop, args.first, args.output / "contact.png")
    metrics = motion_metrics(frames, crop, static_mask(args.reu))
    (args.output / "motion.json").write_text(json.dumps(metrics, indent=2) + "\n")
    if not args.analysis_only:
        export(args.recording, args.output, crop, report)


if __name__ == "__main__":
    main()
