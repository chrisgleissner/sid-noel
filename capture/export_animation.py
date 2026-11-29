#!/usr/bin/env python3
"""Export C64U animation frames and measure changes in VIC colour indices."""

import argparse
import json
import os
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art"))
from animate import bilateral, neighborhood
from convert import ULTIMATE, display_luma, grade, load_source

REGIONS = {
    "fire": (96, 76, 224, 140),
    "window": (260, 10, 320, 122),
    "tree": (16, 6, 80, 123),
    "candle_left": (96, 24, 130, 55),
    "candle_middle": (144, 23, 177, 55),
    "candle_right": (192, 24, 227, 57),
    "mantel": (71, 54, 249, 77),
    "hearth_and_rug": (70, 142, 245, 197),
    "floor": (63, 161, 248, 175),
    "chair_left": (12, 124, 58, 175),
    "chair_right": (261, 124, 306, 175),
}


def little(data):
    return int.from_bytes(data, "little")


def static_mask(reu):
    with reu.open("rb") as source:
        header = source.read(256)
        if header[29:33] not in (b"ANM1", b"ANM2", b"ANM3"):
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
    if header[29:33] in (b"ANM2", b"ANM3"):
        # Bounding boxes of the candle sprites and flying ember in details.s.
        for cx in (113, 161, 209):
            mask[29:42, cx-3:cx+5] = False
        mask[80:120, 137:192] = False
    return mask


def contact_sheet(frames, crop, first, output):
    gap = 8
    columns = 4
    grid = {
        "fire": (gap, 32),
        "window": (gap, 320),
        "tree": (5*gap + 4*60, 320),
    }
    sheet = Image.new("RGB", (576, 826), "#181818")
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


def zoom_sheets(frames, crop, starts, output):
    gap = 8
    for name, (x0, y0, x1, y1) in REGIONS.items():
        first = starts[name]
        width, height = 2*(x1-x0), 2*(y1-y0)
        sheet = Image.new("RGB", (4*width + 5*gap, 2*height + 3*gap + 22), "#181818")
        draw = ImageDraw.Draw(sheet)
        title = name.replace("_", " ").capitalize()
        draw.text((gap, gap), f"{title} · 2× · frames {first:04d}–{first+7:04d}", fill="white")
        for i, path in enumerate(frames[first:first+8]):
            frame = read_picture(path, crop)
            tile = frame.crop((x0, y0, x1, y1)).resize((width, height), Image.Resampling.NEAREST)
            sheet.paste(tile, (gap + i % 4 * (width + gap), 22 + gap + i // 4 * (height + gap)))
        sheet.save(output / f"{name}.png")


def read_picture(path, crop):
    with Image.open(path) as frame:
        return frame.crop(crop).convert("RGB")


def blurred(values):
    plane = Image.fromarray(np.round(255*values.clip(0, 1)).astype("u1"))
    return np.asarray(plane.filter(ImageFilter.GaussianBlur(2))).astype(float) / 255


def still_at(clip, seconds):
    result = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{seconds:.3f}",
                             "-i", str(clip), "-vf", "scale=320:200:flags=neighbor",
                             "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                            check=True, stdout=subprocess.PIPE)
    with Image.open(BytesIO(result.stdout)) as decoded:
        return decoded.convert("RGB")


def ssim(left, right):
    # Standard 11x11 Gaussian window (sigma 1.5) and unit data range.
    axis = np.arange(-5, 6)
    weights = np.exp(-.5 * (axis / 1.5)**2)
    weights /= weights.sum()

    def local_mean(values):
        return sum(weights[dy+5] * weights[dx+5] * neighbor
                   for dy, dx, neighbor in neighborhood(values, 5))[5:-5, 5:-5]

    mean_left, mean_right = local_mean(left), local_mean(right)
    var_left = local_mean(left**2) - mean_left**2
    var_right = local_mean(right**2) - mean_right**2
    covariance = local_mean(left * right) - mean_left * mean_right
    return float(((2*mean_left*mean_right + .01**2) * (2*covariance + .03**2)
                  / ((mean_left**2 + mean_right**2 + .01**2)
                     * (var_left + var_right + .03**2))).mean())


def quality_comparison(clips, new, source, first, output, static):
    sample_time = first / 50
    pictures = [still_at(clip, sample_time) for clip in clips] + [new]
    still = Image.new("RGB", (640 * len(pictures), 425), "#181818")
    draw = ImageDraw.Draw(still)
    master = load_source(source)
    _, target = grade(master, "c")
    reference = blurred(target)
    luma = display_luma(bilateral(np.asarray(master)))
    pair_luma = luma.reshape(200, 160, 2).mean(axis=-1)
    neighbors = np.stack([p for _, _, p in neighborhood(pair_luma, 2)])
    flat = (np.ptp(neighbors, axis=0) <= .028) & static.reshape(200, 160, 2).all(axis=-1)
    flat[[0, -1], :] = False
    flat[:, [0, -1]] = False
    metrics = {"time_seconds": sample_time, "flat_area_mc_pixels": int(flat.sum()),
               "reference": "Candidate C, convert.grade, Gaussian sigma 2 display pixels"}
    for index, picture in enumerate(pictures):
        draw.text((8 + index*640, 8), f"Cycle {index+1} · {sample_time:.2f} s", fill="white")
        still.paste(picture.resize((640, 400), Image.Resampling.NEAREST), (index*640, 25))
        rgb = np.asarray(picture)
        pairs = rgb.reshape(200, 160, 2, 3).mean(axis=2)
        colors = (((pairs[:, :, None, :] - ULTIMATE) ** 2).sum(axis=-1)).argmin(axis=-1)
        adjacent = np.stack([p for dy, dx, p in neighborhood(colors, 1) if abs(dy)+abs(dx) == 1])
        isolated = (adjacent == adjacent[0]).all(axis=0) & (colors != adjacent[0]) & flat
        smooth = blurred(display_luma(rgb))
        metrics[f"cycle_{index+1}"] = {
            "luma_mae": float(abs(smooth - reference).mean()),
            "blurred_ssim": ssim(smooth, reference),
            "speckle_pixels": int(isolated.sum()),
            "speckle_fraction": float(isolated.sum() / flat.sum()),
        }
    still.save(output / "comparison.png")
    (output / "quality.json").write_text(json.dumps(metrics, indent=2) + "\n")


def motion_metrics(frames, crop, static, zoom_near=None):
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
    result = dict(frames=len(frames), transitions=len(frames)-1, regions=metrics)
    if zoom_near is not None:
        # Keep the zooms close to the still while showing each effect in motion.
        first = max(0, zoom_near - 100)
        end = min(len(frames) - 7, zoom_near + 101)
        candidates = np.arange(first, end)
        starts = {}
        for name in REGIONS:
            activity = np.convolve(counts[name][first:end+6], np.ones(7), mode="valid")
            best = np.lexsort((abs(candidates - zoom_near), -activity))[0]
            starts[name] = int(candidates[best])
        result["zoom_first_frame"] = starts
    return result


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
    parser.add_argument("--compare", type=Path, action="append",
                        help="earlier lossless clip for the same-time still, in cycle order")
    parser.add_argument("--source", type=Path, default=ROOT / "art/source/candidate-c.png")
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
    static = static_mask(args.reu)
    metrics = motion_metrics(frames, crop, static, args.first if args.compare else None)
    if args.compare:
        zooms = args.output / "zoom"
        zooms.mkdir(exist_ok=True)
        zoom_sheets(frames, crop, metrics["zoom_first_frame"], zooms)
        quality_comparison(args.compare, read_picture(frames[args.first], crop), args.source,
                           args.first, args.output, static)
    (args.output / "motion.json").write_text(json.dumps(metrics, indent=2) + "\n")
    if not args.analysis_only:
        export(args.recording, args.output, crop, report)


if __name__ == "__main__":
    main()
