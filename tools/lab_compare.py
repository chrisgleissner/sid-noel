#!/usr/bin/env python3
"""Compare a hardware recording of a sid_lab.py stream with its host emulation, note by note.

For every note: the inter-harmonic noise floor (energy outside the harmonics of the played pitch, relative to
the harmonic energy) of the hardware and of the emulation, and the hardware's short-time burst measure (how
impulsive the energy above 2 kHz is between the harmonics: rain-like crackle raises it). Writes a table and,
with --png, one spectrogram per configuration (emulation above, hardware below).

Usage: lab_compare.py HW.wav EMU.wav lab.json [--rate 47983] [--png DIR]
"""
from __future__ import annotations

import argparse
import json
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, correlate, sosfiltfilt

SR = 48000


def read(path, rate=None):
    w = wave.open(str(path))
    sr = rate or w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, w.getnchannels()).mean(1)
    a /= 32768
    if abs(sr - SR) > 0.01:
        t = np.arange(int(len(a) * SR / sr)) * sr / SR
        a = np.interp(t, np.arange(len(a)), a)
    return a


def envelope(a, hz=100):
    h = SR // hz
    n = len(a) // h
    return np.log(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-5)


def onset(a, thr=0.01):
    e = np.abs(a)
    return int(np.argmax(e > thr * e.max()))


def _specs(a, n, hop=2400, win=4096):
    f = np.fft.rfftfreq(win, 1 / SR)
    band = (f > 60) & (f < 3000)
    out = np.array([np.log(np.abs(np.fft.rfft(a[k:k + win] * np.hanning(win)))[band] + 1e-6)
                    for k in range(0, min(n, len(a) - win), hop)])
    return out - out.mean(1, keepdims=True)


def align(hw, emu, search_s=30):
    """Sample offset of emu inside hw (negative: the recording started after the stream). Spectral frames
    (50 ms hop) are matched over +-search_s, then refined by waveform cross-correlation."""
    hop = 2400
    n = SR * 40
    E = _specs(emu, n)
    H = _specs(np.concatenate([np.zeros(SR * search_s), hw[:n + SR * search_s]]), n + 2 * SR * search_s)
    best, bo = -1e9, 0
    for o in range(0, len(H) - len(E)):
        sc = float((H[o:o + len(E)] * E).sum())
        if sc > best:
            best, bo = sc, o
    coarse = bo * hop - SR * search_s
    pad = np.concatenate([np.zeros(SR * search_s), hw])
    k0 = coarse + SR * search_s
    seg = pad[k0 - 2400:k0 + 2400 + SR * 10]
    e = emu[SR * 10:SR * 20]
    c = correlate(pad[k0 + SR * 10 - 2400:k0 + SR * 20 + 2400], e, "valid", method="fft")
    return coarse + int(np.argmax(np.abs(c))) - 2400


def shifted(hw, off, n):
    """hw samples aligned to emu sample 0, zero where the recording has none."""
    if off >= 0:
        x = hw[off:off + n]
    else:
        x = np.concatenate([np.zeros(-off), hw[:n + off]])
    return np.pad(x, (0, max(0, n - len(x))))


def interharmonic(x, f0):
    win = 8192
    P = 0
    for k in range(0, len(x) - win, win // 2):
        P = P + np.abs(np.fft.rfft(x[k:k + win] * np.hanning(win))) ** 2
    f = np.fft.rfftfreq(win, 1 / SR)
    mask = np.zeros_like(f, bool)
    for h in range(1, int(20000 / f0) + 1):
        mask |= np.abs(f - h * f0) < max(18, 0.012 * h * f0)
    sel = (f > 80) & (f < 20000)
    return 10 * np.log10(P[sel & ~mask].sum() / (P[sel & mask].sum() + 1e-20) + 1e-20)


def bursts(x):
    """Kurtosis of 2 ms energies of the signal above 2 kHz: a steady tone gives about 1-3, crackle more."""
    h = sosfiltfilt(butter(6, 2000, "hp", fs=SR, output="sos"), x)
    m = SR // 500
    e = (h[:len(h) // m * m].reshape(-1, m) ** 2).mean(1)
    return float(((e - e.mean()) ** 4).mean() / (e.var() ** 2 + 1e-30))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("hw")
    ap.add_argument("emu")
    ap.add_argument("lab")
    ap.add_argument("--rate", type=float)
    ap.add_argument("--png")
    a = ap.parse_args(argv)
    lab = json.loads(Path(a.lab).read_text())
    hw, emu = read(a.hw, a.rate), read(a.emu)
    off = align(hw, emu)
    hw = shifted(hw, off, len(emu))
    fps = lab["fps"]
    rows = []
    print(f"aligned at hw sample {off}")
    print(f"{'config':22s} midi  interharm dB EMU    HW   delta | HF bursts EMU   HW")
    for n in lab["notes"]:
        s0, s1 = int((n["on"] + 15) / fps * SR), int((n["off"] - 5) / fps * SR)
        f0 = 440 * 2 ** ((n["midi"] - 69) / 12)
        e, h = emu[s0:s1], hw[s0:s1]
        ie, ih = interharmonic(e, f0), interharmonic(h, f0)
        be, bh = bursts(e), bursts(h)
        rows.append(dict(config=n["config"], midi=n["midi"], ih_emu=ie, ih_hw=ih, burst_emu=be, burst_hw=bh))
        print(f"{n['config']:22s} {n['midi']:4d}  {ie:8.1f} {ih:7.1f} {ih - ie:6.1f} | {be:8.1f} {bh:6.1f}")
    if a.png:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        out = Path(a.png)
        out.mkdir(parents=True, exist_ok=True)
        for cfg in dict.fromkeys(n["config"] for n in lab["notes"]):
            ns = [n for n in lab["notes"] if n["config"] == cfg]
            s0, s1 = int((ns[0]["on"] - 5) / fps * SR), int((ns[-1]["off"] + 15) / fps * SR)
            fig, ax = plt.subplots(2, 1, figsize=(16, 8), sharex=True)
            for axis, x, name in ((ax[0], emu[s0:s1], "emulation"), (ax[1], hw[s0:s1], "C64U hardware")):
                axis.specgram(x, NFFT=1024, Fs=SR, noverlap=896, cmap="magma", vmin=-140, vmax=-30)
                axis.set_ylim(0, 8000)
                axis.set_title(f"{cfg}: {name}, notes {[n['midi'] for n in ns]}")
            plt.tight_layout()
            plt.savefig(out / f"{cfg}.png", dpi=60)
            plt.close(fig)
    if a.png:
        (Path(a.png) / "notes.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
