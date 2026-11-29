#!/usr/bin/env python3
"""Check ten note entries, loop timing, and wrap continuity in the proof WAVs."""

import argparse
import json
from pathlib import Path
import sys
import wave

import numpy as np
from scipy.signal import fftconvolve

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from test_stream import CLOCK, FRAMES, NOTES, frequency_word


def db_ratio(numerator, denominator):
    return float(20 * np.log10(max(numerator, 1e-12) / max(denominator, 1e-12)))


def tone(pcm, rate, midpoint, hz):
    start, end = (round((midpoint + delta) * rate) for delta in (-0.10, 0.10))
    signal = pcm[start:end]
    window = np.hanning(len(signal))
    basis = window * np.exp(-2j * np.pi * hz / rate * np.arange(len(signal)))
    return float(np.max(np.abs(basis @ signal)) * 2 / sum(window))


def locate_entry(pcm, rate, expected, hz):
    start, end = (round((expected + delta) * rate) for delta in (-0.35, 0.35))
    signal = pcm[start:end]
    # Measure the known partial on either channel to reject other sustained notes.
    length = round(0.060 * rate) | 1
    basis = np.hanning(length) * np.exp(-2j * np.pi * hz / rate * np.arange(length))
    envelope = np.max(np.abs(fftconvolve(signal, basis[:, None], mode="same", axes=0)), axis=1)
    before = np.median(envelope[round(0.06 * rate):round(0.19 * rate)])
    after = np.median(envelope[round(0.49 * rate):round(0.62 * rate)])
    if after < 3 * before:
        raise RuntimeError(f"could not locate {hz:.2f} Hz entry near {expected:.3f} s")
    crossing = np.flatnonzero(envelope[round(0.19 * rate):] > (before + after) / 2)[0]
    return (start + round(0.19 * rate) + crossing) / rate


def wrap_test(pcm, rate, when):
    def around(a, b):
        return pcm[round((when + a) * rate):round((when + b) * rate)]

    # Only the anchor voice should sound here. Check a 100 ms bridge, relative
    # to its waveform just outside the bridge, and 10 ms windows for muting.
    bridge = around(-0.050, 0.050)
    sides = (around(-0.15, -0.05), around(0.05, 0.15))

    def peak_step(samples):
        return np.max(np.abs(np.diff(samples, axis=0)))

    # Remove DC in each 10 ms window when checking the sustained tone.
    def rms(samples):
        return np.sqrt(np.mean((samples - samples.mean(axis=0)) ** 2))

    return {
        "estimated_seconds": when,
        "peak_step": int(peak_step(bridge)),
        "outside_peak_step": int(max(peak_step(s) for s in sides)),
        "min_10ms_rms_db": db_ratio(min(map(rms, np.array_split(bridge, 10))),
                                    sum(map(rms, sides)) / len(sides)),
    }


def analyze(report_path):
    data = json.loads(report_path.read_text())
    with wave.open(str(report_path.with_suffix(".wav"))) as source:
        pcm = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2").reshape(-1, 2)
    pcm = pcm.astype(np.float64)
    before, after, audio = data["start"], data["end"], data["audio"]
    rate = audio["sample_rate"]
    clock = CLOCK if before["latch"] == 0x4cc7 else 1_022_727
    tick_rate = clock / (before["latch"] + 1)
    cycle = FRAMES / tick_rate
    counters_per_second = (after["frames"] - before["frames"]) / (after["when"] - before["when"])
    guess = ((FRAMES - before["frames"]) / tick_rate + before["when"]
             - audio["first_monotonic"])
    frequencies = [frequency_word(note) * clock / 2**24 for note in NOTES]
    markers = [locate_entry(pcm, rate, guess + cycle * i + 50 / tick_rate, frequencies[1])
               for i in range(2)]
    wraps = [marker - 50 / tick_rate for marker in markers]
    entries = []
    for slot, hz in enumerate(frequencies):
        center = wraps[0] + 50 * slot / tick_rate
        before_level = tone(pcm, rate, center - 0.22, hz)
        after_level = tone(pcm, rate, center + 0.22, hz)
        entries.append(dict(sid=slot + 1, hz=round(hz, 3),
                            after_dbfs=round(db_ratio(after_level, 32768), 2),
                            after_vs_before_db=round(db_ratio(after_level, before_level), 2)))
    result = dict(counter_hz=counters_per_second,
                  audio_loop_seconds=markers[1] - markers[0],
                  expected_loop_seconds=cycle, wraps=[wrap_test(pcm, rate, w) for w in wraps],
                  entries=entries, clipped_samples=int(np.sum(np.abs(pcm) >= 32767)))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    analyze(parser.parse_args().report)
