"""Small synthetic inputs with known, injectable defects for the detector tests."""

from __future__ import annotations

import json
import shutil
import subprocess
import wave
import zlib
from pathlib import Path

import numpy as np

RATE = 48_000


# --- SIDNOEL1 images -------------------------------------------------------------------------------------

def encode_frames(frames, wrap=True) -> bytes:
    out = bytearray()
    for frame in frames:
        for index, value in frame:
            out += bytes((index, value))
        out.append(0xFF)
    if wrap:
        out.append(0xFE)
    return bytes(out)


def make_image(frames=None, stream=None, frames_declared=None, fix_checksums=True) -> bytes:
    """A valid image around `frames` (or the raw `stream`), with 100 frames of a drifting note by default."""
    if stream is None:
        frames = frames if frames is not None else good_frames()
        stream = encode_frames(frames)
    header = bytearray(256)
    header[:9] = b"SIDNOEL1\x01"
    count = frames_declared if frames_declared is not None else (len(frames) if frames is not None else 0)
    for offset, value in ((9, count), (12, 0x100000), (15, len(stream)), (18, 0x100), (21, 0)):
        header[offset:offset + 3] = value.to_bytes(3, "little")
    if fix_checksums:
        header[24] = sum(stream) & 255
        header[25:29] = zlib.crc32(stream).to_bytes(4, "little")
    return bytes(header) + bytes(0x100000 - 256) + stream


def good_frames(n=100):
    """Keyframe writing every register, then a frequency sweep on SID 1 voice 1."""
    frames = [[(i, (i * 7) & 0x7F) for i in range(250)]]
    for k in range(1, n):
        frames.append([(0, k & 0x7F)])
    return frames


# --- audio -----------------------------------------------------------------------------------------------

def tone(seconds=3.0, freqs=(220.0, 330.0, 440.0), amp=0.3, rate=RATE):
    t = np.arange(int(seconds * rate)) / rate
    x = sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs)
    return (amp * x).astype(np.float64)


def with_clicks(x, times, size=0.4, rate=RATE):
    """Add a two-sample pulse at each time: an isolated spike in the first difference."""
    y = x.copy()
    for t in times:
        i = int(t * rate)
        y[i:i + 2] += size
    return y


def with_silence(x, start, length, rate=RATE):
    y = x.copy()
    y[int(start * rate): int((start + length) * rate)] = 0.0
    return y


def with_clipping(x, start, length, rate=RATE):
    y = x.copy()
    y[int(start * rate): int((start + length) * rate)] = 1.0
    return y


def write_wav(path, x, rate=RATE):
    x = np.asarray(x)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    data = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(x.shape[1])
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(data.tobytes())


def amplitude_modulated(seconds=60, rate=RATE, seed=1):
    """Noise-like 'music': tones with a slowly varying, piecewise random loudness."""
    rng = np.random.default_rng(seed)
    n = int(seconds * rate)
    gains = np.repeat(rng.uniform(0.05, 0.5, int(np.ceil(seconds * 2))), rate // 2)[:n]
    return gains * tone(seconds + 1, rate=rate)[:n]


# --- video -----------------------------------------------------------------------------------------------

def fire_sequence(n=300, shape=(40, 60), rate=0.15, seed=3):
    """Index frames where each frame re-randomises about `rate` of the pixels of the previous one.

    The difference between consecutive frames therefore wobbles smoothly around rate x pixels.
    """
    rng = np.random.default_rng(seed)
    frames = [rng.integers(0, 16, shape, dtype=np.uint8)]
    for i in range(1, n):
        f = frames[-1].copy()
        share = rate * (1 + 0.1 * np.sin(i / 20)) + rng.normal(0, 0.003)
        mask = rng.random(shape) < share
        f[mask] = rng.integers(0, 16, int(mask.sum()), dtype=np.uint8)
        frames.append(f)
    return np.stack(frames)


def with_foreign_frames(frames, at, length=2, seed=9):
    """Replace `length` frames from index `at` by unrelated frames (a wrong overlay)."""
    rng = np.random.default_rng(seed)
    out = frames.copy()
    for k in range(at, at + length):
        out[k] = rng.integers(0, 16, frames.shape[1:], dtype=np.uint8)
    return out


# --- containers ------------------------------------------------------------------------------------------

def make_mp4(path, audio_delay=0.0, audio_seconds=4.0, video_seconds=4.0):
    """A tiny MP4 from ffmpeg test sources; audio_delay shifts the audio start (container start_time)."""
    if shutil.which("ffmpeg") is None:
        raise FileNotFoundError("ffmpeg")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=size=64x48:rate=25:duration={video_seconds}",
           "-itsoffset", str(audio_delay), "-f", "lavfi", "-i", f"sine=frequency=440:duration={audio_seconds}",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(path)]
    subprocess.run(cmd, check=True)
    return Path(path)


def write_capture_dir(directory, frames, audio, palettes, meta_path, report=None, rate=RATE):
    """A miniature capture directory: frames/NNNNNN.png (picture at row 9), audio.wav, palettes.npy, report.json."""
    from PIL import Image

    directory = Path(directory)
    (directory / "frames").mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(frames):
        canvas = np.zeros((272, 384), dtype=np.uint8)
        canvas[9:9 + f.shape[0], : f.shape[1]] = f
        im = Image.fromarray(canvas, mode="P")
        im.save(directory / "frames" / f"{i:06d}.png")
    write_wav(directory / "audio.wav", audio, rate)
    np.save(directory / "palettes.npy", palettes)
    if report is not None:
        (directory / "report.json").write_text(json.dumps(report))
    return directory


def good_report(frames=6000, fps=985_248 / 19_656):
    """The parts of capture/upic_play.py's report.json that the checks read, for a healthy run."""
    return {"audio": {"missing": 0, "late_or_duplicate": 0, "malformed": 0, "gaps": []},
            "video": {"missing": 0, "late_or_duplicate": 0, "malformed": 0, "gaps": [], "missing_frames": 0,
                      "incomplete": 0, "frame_order": 0, "line_order": 0, "complete": frames,
                      "wall_seconds": frames / fps},
            "end": {"late_irq": 0, "overruns": 0, "pal_err": 0, "rejections": 0, "pal_sent": 6000, "pal_missed": 1,
                    "pal_late": 0, "pal_done_late": 0}}
