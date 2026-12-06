"""Detectors for playback problems in audio: silence gaps, clipping, DC offset, clicks, loudness range,
agreement between a hardware capture and its emulation, and audio/video sync in an MP4.

All sample-domain functions take float arrays in [-1, 1] shaped (samples,) or (samples, channels) and
the sample rate. The same functions run on host previews (tools/preview.py) and hardware captures.
The detectors return findings; the `check_*` functions turn them into lists of problem strings.

Calibration (measured on this project's previews and C64U captures, 2026-11-29):
  - DC offset: 0.006 on host previews, 0.027 on hardware captures (the SID output has a DC component).
  - Click ratio: peak |first difference| over the local RMS of the first difference (0.25 s window).
    A sine gives 1.4, synthetic clicks give 20-40, SID music with note attacks reaches 25-30.
    Hardware clicks are therefore best judged against the emulation: see check_clicks_against_reference.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import wave

import numpy as np

SILENCE_DB = -60.0
MAX_SILENCE_S = 1.0
MAX_DC = 0.05
CLIP_LEVEL = 0.999
CLICK_RATIO = 40.0
MAX_LOUDNESS_RANGE_DB = 24.0  # 5-second fade-in of region 1 reaches 19.7, captures 13
MIN_ENVELOPE_CORRELATION = 0.8
MAX_AV_OFFSET_S = 0.04  # about two PAL frames
MAX_AV_DRIFT_S = 0.1


def read_wav(path):
    """Return (rate, samples as float32 shaped (n, channels)). 16-bit PCM only."""
    with wave.open(str(path)) as w:
        if w.getsampwidth() != 2:
            raise ValueError(f"{path}: only 16-bit PCM is supported")
        data = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        return w.getframerate(), (data.reshape(-1, w.getnchannels()).astype(np.float32) / 32768.0)


def mono(x):
    x = np.asarray(x, dtype=np.float64)
    return x if x.ndim == 1 else x.mean(axis=1)


def block_rms_db(x, rate, block=0.01):
    """RMS level in dBFS per block of `block` seconds."""
    m = mono(x)
    n = max(1, int(block * rate))
    k = len(m) // n
    rms = np.sqrt((m[: k * n].reshape(k, n) ** 2).mean(axis=1))
    return 20 * np.log10(rms + 1e-9)


# --- silence ---------------------------------------------------------------------------------------------

def silence_gaps(x, rate, threshold_db=SILENCE_DB, min_seconds=MAX_SILENCE_S, block=0.01):
    """Return [(start_s, duration_s)] of stretches quieter than threshold_db and at least min_seconds long.

    Leading and trailing silence is included; callers decide whether it matters.
    """
    quiet = np.concatenate(([False], block_rms_db(x, rate, block) < threshold_db, [False]))
    edges = np.flatnonzero(quiet[1:] != quiet[:-1])
    runs = zip(edges[0::2], edges[1::2])
    # A block is a whole number of samples, which at a rate such as 47,983 Hz is not exactly `block`
    # seconds; time the runs by the samples actually used.
    step = max(1, int(block * rate)) / rate
    return [(a * step, (b - a) * step) for a, b in runs if (b - a) * step >= min_seconds]


def check_silence(x, rate, max_seconds=MAX_SILENCE_S, threshold_db=SILENCE_DB):
    total = len(x) / rate
    problems = []
    for start, length in silence_gaps(x, rate, threshold_db, max_seconds):
        if length >= total - 0.05:
            problems.append("the whole signal is silent")
        elif start > 0.05 and start + length < total - 0.05:  # a gap inside the performance
            problems.append(f"silence of {length:.2f} s at {start:.2f} s (limit {max_seconds} s)")
    return problems


# --- clipping and DC -------------------------------------------------------------------------------------

def clipped_samples(x, level=CLIP_LEVEL, min_run=2):
    """Number of samples in runs of at least min_run consecutive samples at or beyond +-level."""
    over = np.abs(np.asarray(x)) >= level
    if over.ndim == 2:
        over = over.any(axis=1)
    padded = np.concatenate(([False], over, [False]))
    edges = np.flatnonzero(padded[1:] != padded[:-1])
    runs = edges[1::2] - edges[0::2]
    return int(runs[runs >= min_run].sum())


def dc_offset(x):
    """Mean value per channel."""
    x = np.asarray(x, dtype=np.float64)
    return np.atleast_1d(x.mean(axis=0))


def check_levels(x, max_dc=MAX_DC):
    problems = []
    clipped = clipped_samples(x)
    if clipped:
        problems.append(f"{clipped} samples are clipped")
    dc = np.abs(dc_offset(x)).max()
    if dc > max_dc:
        problems.append(f"DC offset {dc:.4f} exceeds {max_dc}")
    return problems


# --- clicks ----------------------------------------------------------------------------------------------

def click_ratios(x, rate, window=0.25):
    """|first difference| divided by its RMS over a centred window, per sample."""
    d = np.diff(mono(x))
    n = max(3, int(window * rate))
    csum = np.concatenate(([0.0], np.cumsum(d * d)))
    idx = np.arange(len(d))
    lo, hi = np.clip(idx - n // 2, 0, len(d)), np.clip(idx + n // 2 + 1, 0, len(d))
    local = np.sqrt((csum[hi] - csum[lo]) / np.maximum(hi - lo, 1)) + 1e-9
    return np.abs(d) / local


def find_clicks(x, rate, limit=CLICK_RATIO, window=0.25, merge=0.005, edge=0.05):
    """Return [(time_s, ratio)] of isolated spikes above `limit`; spikes within `merge` seconds merge.

    The first and last `edge` seconds are ignored: playback starts and stops with a step.
    """
    ratio = click_ratios(x, rate, window)
    first, last_i = int(edge * rate), len(ratio) - int(edge * rate)
    hits = np.flatnonzero(ratio > limit)
    hits = hits[(hits >= first) & (hits < last_i)]
    clicks, last = [], -1e9
    for i in hits:
        t = (i + 1) / rate
        if t - last > merge:
            clicks.append([t, float(ratio[i])])
        elif ratio[i] > clicks[-1][1]:
            clicks[-1][1] = float(ratio[i])
        last = t
    return [tuple(c) for c in clicks]


def check_clicks(x, rate, limit=CLICK_RATIO, max_clicks=0):
    clicks = find_clicks(x, rate, limit)
    if len(clicks) > max_clicks:
        t, r = max(clicks, key=lambda c: c[1])
        return [f"{len(clicks)} clicks above ratio {limit} (worst {r:.1f} at {t:.2f} s)"]
    return []


def check_clicks_against_reference(x, rate, reference, ref_rate, limit=15.0, slack=1.5, extra=3):
    """The capture may have at most slack x (clicks in the emulation) + extra clicks above `limit`.

    Both signals must cover comparable durations; compare per second.
    """
    c = len(find_clicks(x, rate, limit)) / (len(x) / rate)
    r = len(find_clicks(reference, ref_rate, limit)) / (len(reference) / ref_rate)
    allowed = slack * r + extra / (len(x) / rate)
    return [f"{c:.3f} clicks/s above ratio {limit} against {r:.3f} in the emulation"] if c > allowed else []


# --- loudness --------------------------------------------------------------------------------------------

def loudness_range(x, rate, window=3.0, gate_db=-60.0):
    """(p10 dBFS, p95 dBFS, range dB) of the short-term RMS level in `window`-second blocks."""
    window = min(window, len(x) / rate / 8)  # short signals: keep at least eight blocks
    levels = block_rms_db(x, rate, window)
    levels = levels[levels > gate_db]
    if len(levels) < 2:
        return (float("nan"),) * 3
    lo, hi = np.percentile(levels, [10, 95])
    return float(lo), float(hi), float(hi - lo)


def check_loudness_range(x, rate, max_range_db=MAX_LOUDNESS_RANGE_DB):
    lo, hi, span = loudness_range(x, rate)
    if np.isnan(span):
        return ["not enough signal to measure the loudness range"]
    return [f"loudness range {span:.1f} dB ({lo:.1f} to {hi:.1f} dBFS) exceeds {max_range_db} dB"] if span > max_range_db else []


def loudness_by_region(x, rate, spans):
    """spans: {name: (start_s, end_s)} -> {name: (p10, p95, range)}."""
    return {name: loudness_range(x[int(a * rate): int(b * rate)], rate) for name, (a, b) in spans.items()}


# --- capture against emulation ---------------------------------------------------------------------------

def log_envelope(x, rate, hop=0.1):
    """Log-energy envelope (dB) with one value per `hop` seconds."""
    return block_rms_db(x, rate, hop)


DRIFT_PPM = 400       # clock drift searched between the capture and the emulated reference
DRIFT_STEP_PPM = 25


def envelope_correlation(capture, cap_rate, reference, ref_rate, hop=0.1, drift_ppm=DRIFT_PPM,
                         drift_step_ppm=DRIFT_STEP_PPM):
    """(correlation, offset in seconds of the capture relative to the reference).

    FFT-based sliding Pearson correlation over every alignment; fast enough for a 45-minute reference.
    The C64U's audio clock and the emulated reference differ by up to a few hundred ppm (a 2026-12-06
    master drifted 0.3 s over 45 minutes, enough to blur 100 ms envelope hops in rhythmic passages), so the
    reference rate is also scaled over +-drift_ppm around the best offset and the best correlation is kept.
    """
    a, b = log_envelope(capture, cap_rate, hop), log_envelope(reference, ref_rate, hop)
    corr, offset = _fft_corr(b, a, hop, invert=True) if len(a) > len(b) else _fft_corr(a, b, hop)
    if drift_ppm <= 0 or corr < -1:
        return corr, offset
    k0 = int(round(offset / hop))
    for ppm in np.arange(-drift_ppm, drift_ppm + drift_step_ppm / 2, drift_step_ppm):
        if abs(ppm) < 1e-9:
            continue
        bs = log_envelope(reference, ref_rate * (1 + ppm * 1e-6), hop)
        for k in range(k0 - 20, k0 + 21):
            c = _pearson_at(a, bs, k)
            if c > corr:
                corr, offset = c, k * hop
    return corr, offset


def _pearson_at(a, b, k):
    """Pearson correlation of capture envelope `a` with reference envelope `b`, capture index i at reference
    index i + k (the convention of envelope_correlation's offset), over the overlap."""
    lo_a, lo_b = max(0, -k), max(0, k)
    length = min(len(a) - lo_a, len(b) - lo_b)
    if length < max(2, int(0.8 * min(len(a), len(b)))):
        return -2.0
    sa, sb = a[lo_a: lo_a + length], b[lo_b: lo_b + length]
    if sa.std() < 1e-9 or sb.std() < 1e-9:
        return -2.0
    return float(np.corrcoef(sa, sb)[0, 1])


def _fft_corr(a, b, hop, invert=False):
    n, m = len(a), len(b)
    min_overlap = max(2, int(0.8 * n))
    size = 1 << int(np.ceil(np.log2(n + m)))
    cross = np.fft.irfft(np.fft.rfft(b, size) * np.conj(np.fft.rfft(a, size)), size)  # cross[k] = sum a[i] b[i+k]
    best, best_off = -2.0, 0
    c1, c2 = np.concatenate(([0.0], np.cumsum(b))), np.concatenate(([0.0], np.cumsum(b * b)))
    for off in range(-(n - min_overlap), m - min_overlap + 1):
        lo_a, lo_b = max(0, -off), max(0, off)
        length = min(n - lo_a, m - lo_b)
        if length < min_overlap:
            continue
        sa = a[lo_a: lo_a + length]
        sum_a, sum_aa = sa.sum(), (sa * sa).sum()
        sum_b, sum_bb = c1[lo_b + length] - c1[lo_b], c2[lo_b + length] - c2[lo_b]
        sum_ab = _window_dot(a, b, lo_a, lo_b, length, cross, off)
        var_a, var_b = sum_aa - sum_a**2 / length, sum_bb - sum_b**2 / length
        if var_a < 1e-9 or var_b < 1e-9:
            continue
        c = (sum_ab - sum_a * sum_b / length) / np.sqrt(var_a * var_b)
        if c > best:
            best, best_off = float(c), off
    return best, (-best_off if invert else best_off) * hop


def _window_dot(a, b, lo_a, lo_b, length, cross, off):
    # The FFT gives the full-overlap dot product for a shift of `off`; when part of `a` hangs over the
    # edge of `b` the partial dot product is the same sum restricted to the overlap, computed directly.
    if off >= 0 and length == len(a):
        return cross[off]
    return float(np.dot(a[lo_a: lo_a + length], b[lo_b: lo_b + length]))


SEGMENT_SECONDS = 60.0   # window of the segment-wise correlation
SEGMENT_SLACK = 0.5      # each window may shift this much (s) against the global alignment


def segment_correlations(capture, cap_rate, reference, ref_rate, offset, hop=0.1, seconds=SEGMENT_SECONDS,
                         slack=SEGMENT_SLACK):
    """Envelope correlation per `seconds` window of the reference, each window aligned on its own within
    +-slack of the global `offset` (capture time = reference time - offset, as envelope_correlation returns).
    Long captures drift slowly against the emulated reference; a window-wise alignment follows that drift."""
    a, b = log_envelope(capture, cap_rate, hop), log_envelope(reference, ref_rate, hop)
    k0, w, sl = int(round(offset / hop)), int(round(seconds / hop)), int(round(slack / hop))
    out = []
    for s in range(0, len(b) - w + 1, w):
        best = -2.0
        for k in range(-sl, sl + 1):
            lo = s - k0 + k
            if lo < 0 or lo + w > len(a):
                continue
            sa, sb = a[lo: lo + w], b[s: s + w]
            if sa.std() > 1e-9 and sb.std() > 1e-9:
                best = max(best, float(np.corrcoef(sa, sb)[0, 1]))
        if best > -2.0:
            out.append(best)
    return out


def check_envelope_correlation(capture, cap_rate, reference, ref_rate, minimum=MIN_ENVELOPE_CORRELATION, hop=0.1):
    """The capture must follow the emulated reference. Short captures use the single best alignment. When the
    reference holds at least three segment windows (a full cycle), the median of the window-wise correlations
    is used instead, so slow clock drift between the C64U and the emulation over 45 minutes does not count as
    a mismatch."""
    corr, offset = envelope_correlation(capture, cap_rate, reference, ref_rate, hop)
    segs = segment_correlations(capture, cap_rate, reference, ref_rate, offset, hop)
    if len(segs) >= 3:
        med = float(np.median(segs))
        if med < minimum:
            return [f"envelope correlation with the emulation is {med:.3f} (median of {len(segs)} windows of "
                    f"{SEGMENT_SECONDS:.0f} s; minimum {minimum}; global {corr:.3f}, best offset {offset:.1f} s)"]
        return []
    if corr < minimum:
        return [f"envelope correlation with the emulation is {corr:.3f} (minimum {minimum}, best offset {offset:.1f} s)"]
    return []


# --- audio/video sync in a container ---------------------------------------------------------------------

def ffprobe_streams(path):
    if shutil.which("ffprobe") is None:
        raise FileNotFoundError("ffprobe is not installed")
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,start_time,duration",
                          "-of", "json", str(path)], check=True, capture_output=True, text=True).stdout
    streams = {}
    for s in json.loads(out)["streams"]:
        streams.setdefault(s["codec_type"], {k: float(s[k]) for k in ("start_time", "duration") if k in s})
    return streams


def av_offset_and_drift(path):
    """(start offset audio - video in s, duration difference audio - video in s) from container timing."""
    s = ffprobe_streams(path)
    if "audio" not in s or "video" not in s:
        raise ValueError(f"{path}: needs one audio and one video stream")
    return (s["audio"]["start_time"] - s["video"]["start_time"],
            s["audio"].get("duration", 0.0) - s["video"].get("duration", 0.0))


def check_av_sync(path, max_offset=MAX_AV_OFFSET_S, max_drift=MAX_AV_DRIFT_S):
    offset, drift = av_offset_and_drift(path)
    problems = []
    if abs(offset) > max_offset:
        problems.append(f"audio starts {offset * 1000:+.0f} ms from the video (limit {max_offset * 1000:.0f} ms)")
    if abs(drift) > max_drift:
        problems.append(f"audio and video durations differ by {drift:+.2f} s (limit {max_drift} s)")
    return problems
