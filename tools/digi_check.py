#!/usr/bin/env python3
"""Measure the sampler hits of a hardware capture against the schedule in digi.json.

Usage: python tools/digi_check.py CAPTURE_DIR DIGI_DIR [--lab-at FRAME] [--json]
  CAPTURE_DIR  has audio.wav (capture/upic_play.py)       DIGI_DIR  has digi.json (hits, frames)

The capture starts at an arbitrary moment, so the capture time of frame 0 (t0) is fitted from the sampler's own
onsets: the lab segment after --lab-at has every SID voice released and the SID stream silent, so each burst of
sound is a sampler hit. t0 is the offset that puts most scheduled hits within 20 ms of a detected burst, refined
by the median residual. Each hit is then measured: onset error against the 50.12 Hz frame grid, left and right
level, pitch of a tonal sample against the divider prediction, the DC step when the voice stops, and the level
of the whole capture after the last hit (silence). Functions are pure so tests can feed synthetic audio.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_checks as ac  # noqa: E402

FPS = 985248 / 19656
FRAME = 1 / FPS
BURST_FLOOR = 0.0015          # smoothed peak level that counts as sound in the silent lab (noise floor is 0.0002)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x)))) if len(x) else 0.0


def bursts(stereo, rate, t_from, t_to, gap=0.25):
    """Start times of the bursts of sound (smoothed peak above BURST_FLOOR) in [t_from, t_to]."""
    m = np.abs(stereo).max(axis=1)
    n = max(1, int(0.002 * rate))
    env = np.convolve(m, np.ones(n) / n, mode="same")
    loud = env > BURST_FLOOR
    starts = np.nonzero(loud[1:] & ~loud[:-1])[0] + 1
    out = []
    for i in starts:
        t = i / rate
        if t_from <= t <= t_to and (not out or t - out[-1] > gap):
            out.append(t)
    return out


def fit_offset(onsets, frames, tol=0.02):
    """Capture time of frame 0: the candidate (onset - frame/FPS) with the most hits within `tol`, refined by the
    median residual. Returns (t0, matched hits) or (None, 0)."""
    times = sorted({f / FPS for f in frames})
    best, best_n = None, 0
    for o in onsets:
        for s in times[:3]:
            t0 = o - s
            n = sum(any(abs(x - (t0 + s2)) < tol for x in onsets) for s2 in times)
            if n > best_n:
                best, best_n = t0, n
    if best is None:
        return None, 0
    res = [min(onsets, key=lambda x: abs(x - (best + s))) - (best + s) for s in times]
    res = [r for r in res if abs(r) < tol]
    return best + float(np.median(res)), best_n


def onset_in(stereo, rate, t0, t1, fraction=0.1):
    """First time in [t0, t1] where the smoothed peak passes `fraction` of its maximum there, or None."""
    seg = np.abs(stereo[int(t0 * rate):int(t1 * rate)]).max(axis=1)
    if len(seg) == 0:
        return None
    n = max(1, int(0.0005 * rate))
    sm = np.convolve(seg, np.ones(n) / n, mode="same")
    if sm.max() < BURST_FLOOR:
        return None
    return t0 + int(np.argmax(sm > fraction * sm.max())) / rate


def peak_frequency(x, rate, t0, dur, lo, hi):
    """Frequency of the spectral peak in [lo, hi] Hz of x[t0:t0+dur], parabolic interpolation on a Hann FFT."""
    seg = x[int(t0 * rate):int((t0 + dur) * rate)]
    seg = seg * np.hanning(len(seg))
    n = 1 << int(np.ceil(np.log2(len(seg) * 8)))
    spec = np.abs(np.fft.rfft(seg, n))
    freqs = np.fft.rfftfreq(n, 1 / rate)
    band = np.nonzero((freqs >= lo) & (freqs <= hi))[0]
    k = band[np.argmax(spec[band])]
    a, b, c = np.log(spec[k - 1] + 1e-12), np.log(spec[k] + 1e-12), np.log(spec[k + 1] + 1e-12)
    return float((k + 0.5 * (a - c) / (a - 2 * b + c)) * rate / n)


def pan_gains(pan):
    """Left and right gain of the Ultimate Audio pan law (0 left .. 15 right), 0..1."""
    return (7 if pan < 8 else 7 - (pan - 8)) / 8, (pan if pan < 8 else 7) / 8


def played_rate(divider, bits):
    """Playback rate in Hz of a C64U sampler voice (period divider + 1.5 ticks of 6.25 MHz for 8 bit, + 2 for 16 bit)."""
    return 6_250_000 / (divider + (1.5 if bits == 8 else 2.0))


def analyse(capture, doc, lab_at, rate, tones=None):
    """Acceptance numbers of a stereo capture against the digi.json schedule. `tones` maps a sample name to
    (fundamental Hz as stored, stored sample rate) for samples whose pitch is measured."""
    out = {"problems": []}
    bad = out["problems"].append
    hits = [h for h in doc["hits"] if h["frame"] >= lab_at]
    if not hits:
        bad("no lab hits in the schedule")
        return out
    onsets = bursts(capture, rate, 1.0, len(capture) / rate)
    t0, matched = fit_offset([o for o in onsets], [h["frame"] for h in hits])
    out["onsets_found"] = len(onsets)
    if t0 is None:
        bad("no sampler burst found in the capture")
        return out
    out["t0"] = t0
    out["distinct_hit_times"] = len({h["frame"] for h in hits})
    out["matched_hit_times"] = matched
    rows = []
    for h in hits:
        t = t0 + h["frame"] / FPS
        o = onset_in(capture, rate, t - 0.03, t + 0.08)
        row = {k: h[k] for k in ("frame", "sample", "pan", "vol", "divider", "length", "bits")}
        row["onset_error_ms"] = None if o is None else (o - t) * 1000
        if o is None:
            bad(f"hit at frame {h['frame']}: no sound at its onset")
            rows.append(row)
            continue
        if abs(o - t) > FRAME:
            bad(f"hit at frame {h['frame']}: onset {(o - t) * 1000:+.1f} ms from its schedule (limit one frame)")
        seg = capture[int(o * rate):int((o + 0.1) * rate)]
        row["left_rms"], row["right_rms"] = rms(seg[:, 0]), rms(seg[:, 1])
        row["peak"] = float(np.abs(seg).max())
        row["rms"] = rms(seg.mean(axis=1))
        later = [g["frame"] / FPS for g in hits if g["frame"] > h["frame"] + 0.5]
        window = min([1.5] + [t0 + x - o - 0.02 for x in later])                  # up to the next hit
        env = np.abs(capture[int(o * rate):int((o + window) * rate)]).max(axis=1)
        sm = np.convolve(env, np.ones(max(1, int(0.004 * rate))) / max(1, int(0.004 * rate)), mode="same")
        loud = np.nonzero(sm > BURST_FLOOR)[0]
        gaps = np.nonzero(np.diff(loud) > int(0.1 * rate))[0]            # a gap of 100 ms ends the hit; later bursts are others
        row["duration_ms"] = float(loud[gaps[0] if len(gaps) else -1]) / rate * 1000 if len(loud) else 0.0
        if not h.get("fade") and h["frame"] + 1 < h["end"] and sum(1 for g in hits if abs(g["frame"] - h["frame"]) < 25) == 1:
            natural = h["length"] / (h["bits"] // 8) / played_rate(h["divider"], h["bits"])
            row["natural_ms"] = natural * 1000
            if row["duration_ms"] > natural * 1000 + 40:
                bad(f"hit at frame {h['frame']}: sounds {row['duration_ms']:.0f} ms, the sample is {natural * 1000:.0f} ms")
        end = t0 + h["end"] / FPS
        alone = sum(1 for g in hits if abs(g["frame"] - h["frame"]) < 25) == 1
        if tones and h["sample"] in tones and alone:
            f0, stored = tones[h["sample"]]
            want = f0 * played_rate(h["divider"], h["bits"]) / stored
            got = peak_frequency(capture.mean(axis=1), rate, o + 0.03, 0.4, want * 0.8, want * 1.25)
            row["pitch_hz"], row["pitch_expected_hz"] = got, want
            if abs(got / want - 1) > 0.005:
                bad(f"hit at frame {h['frame']}: pitch {got:.1f} Hz, expected {want:.1f} Hz")
        before = capture[int((o - 0.04) * rate):int((o - 0.01) * rate)].mean()
        after = capture[int((end + 0.02) * rate):int((end + 0.05) * rate)].mean() if (end + 0.05) * rate < len(capture) else None
        row["dc_before"], row["dc_after"] = float(before), None if after is None else float(after)
        rows.append(row)
    out["hits"] = rows
    groups = {}
    for r in rows:
        if "rms" in r:
            groups.setdefault((r["sample"], r["vol"], r["pan"], r["divider"]), []).append(r)
    for key, g in groups.items():
        if len({r["frame"] for r in g}) > 1 and min(r["rms"] for r in g) < 0.8 * max(r["rms"] for r in g):
            bad(f"identical hits {key} differ in level: {[round(r['rms'], 4) for r in g]}")
    last = t0 + max(h["end"] for h in doc["hits"]) / FPS + 0.3
    tail = capture[int(last * rate):int((last + 3.0) * rate)]          # before the music wraps and restarts
    out["silence_rms"] = rms(tail) if len(tail) > rate // 4 else None
    if out["silence_rms"] is not None and out["silence_rms"] > 0.001:
        bad(f"sound after the last hit: rms {out['silence_rms']:.4f}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture", type=Path)
    ap.add_argument("digi", type=Path)
    ap.add_argument("--lab-at", type=int, default=1850)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    rate, cap = ac.read_wav(args.capture / "audio.wav")
    doc = json.loads((args.digi / "digi.json").read_text())
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "music"))
    import digi
    tones = {n: (440.0 * 2 ** ((x.root - 69) / 12), x.rate) for n, x in digi.TEST_SAMPLES.items() if x.root is not None}
    res = analyse(cap, doc, args.lab_at, rate, tones)
    print(json.dumps(res, indent=1) if args.json else res)
    return 1 if res["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
