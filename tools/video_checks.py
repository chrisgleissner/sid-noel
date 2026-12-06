"""Detectors for playback problems in uPic video captures (indexed 384x272 PNG frames).

A capture directory holds frames/NNNNNN.png (VIC colour indices, the 256-row picture starting at row 9),
report.json from capture/upic_play.py and, after capture/upic_check.py, palettes.npy (frames x 16 x 3).
Scene geometry (fire box, window, lamps) comes from art/out/upic/scene.json.

The fire glitch detector works on the frame-to-frame difference of the fire region. A wrong overlay of
1-3 frames shows up as a pair of spikes (into and out of the foreign frame) against a smooth background,
so each difference is scored with a robust z-score against the median of the surrounding second.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

PAL_FPS = 985_248 / 19_656
ROW0 = 9
PICTURE_ROWS = 256
LOCAL_WINDOW = 51  # frames, about one second
Z_LIMIT = 8.0  # clean captures peak at 5-6; a capture with a foreign overlay every 3-5 s reaches 30
EVENT_GAP = 3  # flagged frames closer than this belong to one glitch
FROZEN_SECONDS = 2.0
MAX_PALETTE_MISS_FRACTION = 0.001  # u4b: 1 miss in 6294 frames
FRAME_RATE_TOLERANCE = 0.01


def robust_z(series, window=LOCAL_WINDOW):
    """(x - local median) / (1.4826 x local MAD) over a centred window, reflected at the ends."""
    x = np.asarray(series, dtype=np.float64)
    if len(x) < 3:
        return np.zeros(len(x))
    window = min(window, len(x)) | 1
    # Reflect at the ends: repeating the first or last value would make a one-frame outlier look like a
    # flat stretch, and the normal frames next to it would get a near-zero MAD and a large z.
    padded = np.pad(x, window // 2, mode="reflect")
    windows = sliding_window_view(padded, window)
    med = np.median(windows, axis=1)
    mad = np.median(np.abs(windows - med[:, None]), axis=1)
    # A floor of 1 percent of the median stops a perfectly flat stretch from making every wobble a spike.
    scale = np.maximum(1.4826 * mad, 0.01 * np.abs(med)) + 1e-9
    return (x - med) / scale


@dataclass
class Glitch:
    first: int  # index into the difference series: the change between frame first and first + 1
    last: int
    z: float

    def __str__(self):
        return f"frames {self.first + 1}-{self.last + 1} (z {self.z:.1f})"


def find_glitches(diffs, z_limit=Z_LIMIT, window=LOCAL_WINDOW, gap=EVENT_GAP):
    """Group the spikes of a difference series into glitch events."""
    z = robust_z(diffs, window)
    flagged = np.flatnonzero(z > z_limit)
    events = []
    for i in flagged:
        if events and i - events[-1].last <= gap:
            events[-1].last = int(i)
            events[-1].z = max(events[-1].z, float(z[i]))
        else:
            events.append(Glitch(int(i), int(i), float(z[i])))
    return events


def region_diffs(frames, box):
    """Count of pixels (any channel) that differ from the previous frame inside box = (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    prev, out = None, []
    for frame in frames:
        crop = np.asarray(frame)[y0:y1, x0:x1]
        if prev is not None:
            neq = crop != prev
            out.append(int(neq.any(axis=-1).sum() if neq.ndim == 3 else neq.sum()))
        prev = crop
    return np.array(out, dtype=np.int64)


def check_fire(diffs, z_limit=Z_LIMIT, max_events=0):
    events = find_glitches(diffs, z_limit)
    if len(events) > max_events:
        shown = ", ".join(str(e) for e in events[:5])
        return [f"{len(events)} fire glitches (limit {max_events}): {shown}"]
    return []


def frozen_stretches(series, fps=PAL_FPS, min_seconds=FROZEN_SECONDS, threshold=0):
    """[(first_frame, seconds)] where the per-frame change measure stays <= threshold for min_seconds."""
    quiet = np.concatenate(([False], np.asarray(series) <= threshold, [False]))
    edges = np.flatnonzero(quiet[1:] != quiet[:-1])
    return [(int(a), (b - a) / fps) for a, b in zip(edges[0::2], edges[1::2]) if (b - a) / fps >= min_seconds]


def check_not_frozen(name, series, fps=PAL_FPS, min_seconds=FROZEN_SECONDS, threshold=0):
    stretches = frozen_stretches(series, fps, min_seconds, threshold)
    if len(series) and not np.any(np.asarray(series) > threshold):
        return [f"{name} never changes"]
    return [f"{name} is frozen for {s:.1f} s from frame {f + 1}" for f, s in stretches[:3]]


def palette_change(palettes, indices):
    """Per-frame sum of absolute colour change of the given palette entries (frames x 16 x 3 array)."""
    p = np.asarray(palettes, dtype=np.int32)[:, list(indices), :]
    return np.abs(np.diff(p, axis=0)).sum(axis=(1, 2))


# --- capture directories ---------------------------------------------------------------------------------

def frame_files(directory):
    files = sorted(Path(directory).glob("*.png"))
    return files


def check_frame_numbers(files):
    """The numeric file names run without gaps or repeats."""
    numbers = []
    for f in files:
        m = re.fullmatch(r"(\d+)\.png", f.name)
        if not m:
            return [f"unexpected frame file name {f.name}"]
        numbers.append(int(m.group(1)))
    if not numbers:
        return ["no frame files"]
    expected = list(range(numbers[0], numbers[0] + len(numbers)))
    missing = sorted(set(expected) - set(numbers))
    return [f"frame numbers are not contiguous (first problem near {missing[0] if missing else numbers[0]})"] if numbers != expected else []


def check_capture_report(report, fps=PAL_FPS):
    """Packet-level and engine-level health recorded by capture/upic_play.py."""
    problems = []
    for kind in ("audio", "video"):
        r = report.get(kind)
        if r is None:
            continue
        for key in ("missing", "late_or_duplicate", "malformed"):
            if r.get(key):
                problems.append(f"{kind}: {key} = {r[key]}")
        if r.get("gaps"):
            problems.append(f"{kind}: {len(r['gaps'])} packet gaps")
    v = report.get("video")
    if v:
        for key in ("missing_frames", "incomplete", "frame_order", "line_order"):
            if v.get(key):
                problems.append(f"video: {key} = {v[key]}")
        expected = v.get("wall_seconds", 0) * fps
        if expected and abs(v["complete"] - expected) > FRAME_RATE_TOLERANCE * expected + 2:
            problems.append(f"video: {v['complete']} complete frames in {v['wall_seconds']:.1f} s (expected about {expected:.0f})")
    end = report.get("end") or {}
    for key in ("late_irq", "overruns", "work_skipped", "pal_err", "rejections"):
        if end.get(key):
            problems.append(f"engine: {key} = {end[key]}")
    # Every REST telemetry read stalls the CPU and can make one picture late (measured on the C64U,
    # 2026-12-03: 6 reads, 6 late pictures). The start and end snapshots are read just outside the
    # recording, and --samples adds reads inside it, so those late pictures are allowed here. A late
    # picture inside the recording also fails the strict pixel check of capture/upic_check.py.
    late_pictures = end.get("render_late", 0) - (report.get("start") or {}).get("render_late", 0)
    read_stalls = 2 + len(report.get("samples") or [])
    if late_pictures > read_stalls:
        problems.append(f"engine: render_late = {late_pictures} during capture "
                        f"(at most {read_stalls} from telemetry reads)")
    return problems


def unwrapped_pal_sent(end):
    """pal_sent is a 16-bit counter in the engine and wraps every 65,536 frames (22 minutes); a master
    recording passes it several times. The engine pushes one palette command per frame (probe reports:
    pal_sent == frames while below 65,536), so the true count is the value congruent to pal_sent modulo
    65,536 that is closest to, and not above, the engine's frame count."""
    sent, frames = end.get("pal_sent", 0), end.get("frames", 0)
    if frames > sent:
        sent += 65536 * ((frames - sent) // 65536)
    return sent


def check_palette_deadlines(report, max_fraction=MAX_PALETTE_MISS_FRACTION):
    """Palette updates that missed their raster deadline (pal_late, pal_done_late, pal_missed)."""
    end = report.get("end") or {}
    misses = sum(end.get(k, 0) for k in ("pal_late", "pal_done_late", "pal_missed"))
    sent = max(unwrapped_pal_sent(end), 1)
    if misses > max_fraction * sent:
        return [f"{misses} palette deadline misses in {sent} updates (limit {max_fraction:.2%})"]
    return []


def scan_capture(frames_dir, meta, palettes=None, limit=None):
    """One pass over the frames: per-frame change series for the fire, snow (window) and lamp areas."""
    from PIL import Image

    fire_box = tuple(meta["firebox"])
    wx0, wy0, wx1, wy1 = meta["window"]
    lamps = meta["lamps"]
    ys, xs = zip(*lamps)
    prev = None
    fire, snow, lamp = [], [], []
    for f in frame_files(frames_dir)[:limit]:
        pic = np.asarray(Image.open(f))[ROW0:ROW0 + PICTURE_ROWS]
        if prev is not None:
            x0, y0, x1, y1 = fire_box
            fire.append(int((pic[y0:y1, x0:x1] != prev[y0:y1, x0:x1]).sum()))
            snow.append(int((pic[wy0:wy1, wx0:wx1] != prev[wy0:wy1, wx0:wx1]).sum()))
            lamp.append(int((pic[list(ys), list(xs)] != prev[list(ys), list(xs)]).sum()))
        prev = pic
    series = dict(fire=np.array(fire), snow=np.array(snow), lamp=np.array(lamp))
    if palettes is not None:
        series["lamp"] = palette_change(palettes[: len(fire) + 1], (12, 13))
    return series


def duplicate_frames(*series):
    """Indices (into the difference series) where every given area is identical to the previous frame."""
    same = np.ones(len(series[0]), dtype=bool)
    for s in series:
        same &= np.asarray(s) == 0
    return np.flatnonzero(same)
