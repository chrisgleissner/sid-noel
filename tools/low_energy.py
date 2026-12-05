#!/usr/bin/env python3
"""Low-frequency energy share of each region of a rendered cycle (an audio measure for the region NOTES).

For each region a stretch of `--seconds` from its middle is rendered with tools/preview.py (reSID, 8580) and the
share of the spectral energy below `--cutoff` Hz (default 120 Hz: the pedal and bass octaves) is reported.

    tools/low_energy.py build/cycle.reu --regions build/region-*.yaml [--seconds 30] [--json out.json]
"""
import argparse
import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_checks as sc  # noqa: E402


def region_spans(paths):
    """(name, start second, end second) of each region, from the region scores in cycle order."""
    spans, t = [], 0.0
    for p in paths:
        sec = sc.score_minutes(yaml.safe_load(open(p))) * 60
        spans.append((Path(p).stem, t, t + sec))
        t += sec
    return spans


def low_share(samples, rate, cutoff=120.0):
    """Share of the energy below `cutoff` Hz in a mono signal."""
    spec = np.abs(np.fft.rfft(samples * np.hanning(len(samples)))) ** 2
    freqs = np.fft.rfftfreq(len(samples), 1 / rate)
    total = spec[freqs > 15].sum()
    return float(spec[(freqs > 15) & (freqs < cutoff)].sum() / total) if total else 0.0


def read_mono(path):
    with wave.open(str(path)) as w:
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
        return raw.reshape(-1, w.getnchannels()).mean(axis=1), w.getframerate()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("reu")
    ap.add_argument("--regions", nargs="+", required=True, help="the region scores, in cycle order")
    ap.add_argument("--seconds", type=float, default=30)
    ap.add_argument("--cutoff", type=float, default=120)
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, s0, s1 in region_spans(a.regions):
            start = max(s0, (s0 + s1 - a.seconds) / 2)
            wav = Path(tmp) / f"{name}.wav"
            subprocess.run([sys.executable, str(Path(__file__).parent / "preview.py"), a.reu, "-o", str(wav),
                            "--start", f"{start:.2f}", "--seconds", str(a.seconds)], check=True, stdout=subprocess.DEVNULL)
            x, rate = read_mono(wav)
            out[name] = round(low_share(x, rate, a.cutoff), 3)
            print(name, out[name], flush=True)
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
