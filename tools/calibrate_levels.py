#!/usr/bin/env python3
"""Measure the sampler-versus-SID calibration capture (tools/digi_calibrate.py scene) and derive the mixer constants.

Usage: python tools/calibrate_levels.py SEGMENTS.json LABEL=CAPTURE_DIR [LABEL=CAPTURE_DIR ...] [--json OUT]
Several captures with the same LABEL are repeats of one mixer setting (shipped, neutral); the report gives mean and
spread. Units are capture units: a full-scale digital sample is 1.0 (audio.wav / 32768).

Method. The capture start is fitted from the onsets of the scene's sounds (tools/digi_check.py). Each segment is
measured over its steady part (frames 10-90 of 100): rms with the mean removed, peak and mean per channel. The mean of
the gaps and of the leading silence is the DC level of idle or stopped voices.
Derived constants:
- SID path gain g(sid, channel): hardware tone amplitude divided by the amplitude of the same SID tone in the emulator
  (reSIDfp through pyresidfp as tools/preview.py runs it, one voice, $18 = 15).
- Sampler mixer matrix M: capture amplitude per channel per unit of the sampler's left/right output. A voice output is
  s * volume / 32 * pan gain (pan law of sampler_accu.vhd), s the PCM value (-1..1). Pan 0 plays only the sampler's left
  output (gain 7/8) and pan 15 only the right (7/8), so the two pans give the two matrix columns; pan 8 and the other
  pans check linearity and the pan law.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_checks as ac  # noqa: E402
import digi_check as dc  # noqa: E402

FPS = dc.FPS
PEAK = {"cal_sine8": 127 / 128, "cal_sine16": 32767 / 32768, "cal_sq8": 127 / 128, "cal_sq16": 32767 / 32768}


def window_stats(cap, rate, t0, frame_a, frame_b):
    """Per channel rms (mean removed), peak and mean of the capture between two frames of the scene."""
    seg = cap[int((t0 + frame_a / FPS) * rate):int((t0 + frame_b / FPS) * rate)].astype(np.float64)
    mean = seg.mean(axis=0)
    return {"rms": [float(x) for x in (seg - mean).std(axis=0)], "peak": [float(x) for x in np.abs(seg - mean).max(axis=0)],
            "mean": [float(x) for x in mean]}


def measure(cap, rate, doc):
    """{"t0", "segments": {name: stats}, "idle": {name: stats}} of one capture."""
    segs = doc["segments"]
    onsets = dc.bursts(cap, rate, 1.0, len(cap) / rate)
    t0, matched = dc.fit_offset(onsets, [s["frame"] for s in segs if s["kind"] != "idle"], tol=0.03)
    if t0 is None or matched < len([s for s in segs if s["kind"] != "idle"]) - 2:
        raise ValueError(f"capture does not match the scene: {matched} of {len(segs)} segment starts found")
    out = {"t0": t0, "matched": matched, "segments": {}, "idle": {}}
    for s in segs:
        a = s["frame"]
        if s["kind"] == "idle":
            out["idle"][s["name"]] = window_stats(cap, rate, t0, max(5, int(-t0 * FPS) + 10), a - 5)   # the capture starts late
            continue
        out["segments"][s["name"]] = window_stats(cap, rate, t0, a + 10, a + 90)
        out["idle"][s["name"] + "-after"] = window_stats(cap, rate, t0, a + s["frames"] + 12, a + s["frames"] + 30)
    return out


def combine(runs):
    """Mean and spread (max - min) of every number over repeats of one mixer setting."""
    def merge(items):
        if isinstance(items[0], dict):
            return {k: merge([i[k] for i in items]) for k in items[0]}
        arr = np.array(items, dtype=float)
        return {"mean": arr.mean(axis=0).tolist(), "spread": (arr.max(axis=0) - arr.min(axis=0)).tolist(), "n": len(items)}
    return merge([{"segments": r["segments"], "idle": r["idle"]} for r in runs])


def emulated_sid(model="8580", seconds=1.5):
    """rms (units of out/32768 as tools/preview.py) of one reSIDfp voice at $18 = 15 for each calibration waveform."""
    from datetime import timedelta

    import digi_calibrate as cal
    from pyresidfp import SoundInterfaceDevice
    from pyresidfp._pyresidfp import ChipModel

    chip = ChipModel.MOS8580 if model == "8580" else ChipModel.MOS6581
    out = {}
    for wave, bits in cal.WAVES.items():
        sid = SoundInterfaceDevice(model=chip, clock_frequency=985248, sampling_frequency=48000)
        for reg, val in ((24, 15), (0, cal.SID_FREQ & 255), (1, cal.SID_FREQ >> 8), (2, 0), (3, 8), (5, 0), (6, 0xF0), (4, bits | 1)):
            sid.write_register(reg, val)
        x = np.asarray(sid.clock(timedelta(seconds=seconds)), dtype=np.float64) / 32768.0
        x = x[len(x) // 4:]
        out[wave] = float(x.std())
    return out


def derive(setting, emulated):
    """Constants of one mixer setting from `combine` output: SID path gains, sampler matrix, laws, DC, bit depth."""
    seg, idle = setting["segments"], setting["idle"]
    res = {"sid_path_gain": {}, "sid_rms": {}}
    for sid in ("ultisid1", "ultisid2", "socket1"):
        gains = {}
        for wave, ref in emulated.items():
            m = seg[f"{sid}-{wave}"]["rms"]["mean"]
            res["sid_rms"][f"{sid}-{wave}"] = m
            gains[wave] = [m[0] / ref, m[1] / ref]
        res["sid_path_gain"][sid] = gains
    for bits in (8, 16):
        s = f"cal_sine{bits}"
        base = seg[f"{s}-v63-p8-voice0"]["rms"]["mean"]
        peak = PEAK[s]
        res[f"sine{bits}_v63_p8_rms"] = base
        left = seg[f"{s}-v63-p0-voice0"]["rms"]["mean"]
        right = seg[f"{s}-v63-p15-voice0"]["rms"]["mean"]
        k = np.sqrt(2) / (63 / 32 * 7 / 8 * peak)               # rms to amplitude per unit of the sampler output
        res[f"matrix{bits}"] = {"LL": left[0] * k, "RL": left[1] * k, "LR": right[0] * k, "RR": right[1] * k}
        res[f"pan_rms{bits}"] = {p: seg[f"{s}-v63-p{p}-voice0"]["rms"]["mean"] for p in (0, 4, 8, 12, 15)}
        res[f"volume_rms{bits}"] = {v: seg[f"{s}-v{v}-p8-voice0"]["rms"]["mean"] for v in (63, 32, 16)}
        res[f"voice3_over_voice0_{bits}"] = [a / b for a, b in zip(seg[f"{s}-v63-p8-voice3"]["rms"]["mean"], base)]
        vols = res[f"volume_rms{bits}"]
        res[f"volume_linearity{bits}"] = ([(vols[32][c] / vols[63][c]) / (32 / 63) for c in (0, 1)]
                                          + [(vols[16][c] / vols[63][c]) / (16 / 63) for c in (0, 1)])
    res["bits_16_over_8"] = [a / b for a, b in zip(res["sine16_v63_p8_rms"], res["sine8_v63_p8_rms"])]
    res["sine_over_triangle"] = {sid: [res["sine16_v63_p8_rms"][c] / res["sid_rms"][f"{sid}-triangle"][c] for c in (0, 1)]
                                for sid in ("ultisid1", "ultisid2", "socket1")}
    res["square_over_sine"] = {b: [seg[f"cal_sq{b}-v63-p8-voice0"]["rms"]["mean"][c] / res[f"sine{b}_v63_p8_rms"][c] for c in (0, 1)]
                              for b in (8, 16)}
    res["idle_dc"] = {k: v["mean"]["mean"] for k, v in idle.items()}
    res["idle_rms_max"] = max(max(v["rms"]["mean"]) for v in idle.values())
    return res


# Firmware mixer indexes ("Vol Sampler L/R": OFF = 0, -42 dB = 1 ... 0 dB = 24 ... +6 dB = 30; "Pan ...": Left 5 = 0 ...
# Center = 5 ... Right 5 = 10), the numbering of SIDWave's SamplerMixerSetting.
MIXER_INDEX = {"shipped": {"volume": 18, "panLeft": 2, "panRight": 8},        # -6 dB, Left 3, Right 3
               "neutral": {"volume": 24, "panLeft": 5, "panRight": 5}}        # 0 dB, Center, Center


def sidwave_entry(label, setting, reference, measurement):
    """One entry of SIDWave's data/sampler/calibration.json for a mixer setting.

    `reference` is the render of the reference triangle through SIDWave's engine (rms, 1.0 = 16-bit full scale).
    kappa, the capture units per render unit, comes from the two UltiSID triangles: the rms over both channels of the
    hardware tone divided by the render's rms of the (mono) SID. The matrix is then the capture amplitude per unit of the
    sampler channel value divided by kappa. The channel value is s * volume / 32 * pan gain with s the PCM value
    (8 bit: int8 / 128, 16 bit: int16 / 32768), so one full-scale 8-bit voice at volume 32 and pan 8 is 0.87."""
    d = derive(setting, {"triangle": 1.0, "sawtooth": 1.0, "pulse": 1.0})
    w = reference["triangle"]["rms"]
    kappa = np.mean([np.sqrt(sum(x * x for x in d["sid_rms"][f"{sid}-triangle"])) / (np.sqrt(2) * w) for sid in ("ultisid1", "ultisid2")])
    m = d["matrix16"]
    vol = {v: np.mean(d["volume_rms16"][v]) / np.mean(d["volume_rms16"][32]) for v in (16, 63)}
    bits = np.mean(d["bits_16_over_8"]) / (PEAK["cal_sine16"] / PEAK["cal_sine8"])
    return {
        "id": f"c64u-{label}", "target": "c64u", "evidence": "measured", "mixer": MIXER_INDEX[label],
        "matrix": {"leftToLeft": m["LL"] / kappa, "leftToRight": m["RL"] / kappa, "rightToLeft": m["LR"] / kappa,
                   "rightToRight": m["RR"] / kappa},
        "volumeLaw": [[0, 0.0], [16, float(vol[16])], [32, 1.0], [63, float(vol[63])]],
        "sixteenBitDb": float(20 * np.log10(bits)),
        "provenance": {"device": measurement["device"], "firmware": measurement["firmware"], "date": measurement["date"],
                       "method": measurement["method"], "conditions": measurement["conditions"], "kappa": float(kappa)},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("segments", type=Path)
    ap.add_argument("captures", nargs="+", help="LABEL=DIR")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--model", default="8580")
    ap.add_argument("--reference", type=Path, help="tools/sid_reference_render.mjs output: adds the SIDWave calibration entries")
    ap.add_argument("--firmware", default="1.2.1, FPGA 126")
    ap.add_argument("--date", default="2026-12-07")
    args = ap.parse_args(argv)
    doc = json.loads(args.segments.read_text())
    runs = {}
    for item in args.captures:
        label, path = item.split("=", 1)
        rate, cap = ac.read_wav(Path(path) / "audio.wav")
        runs.setdefault(label, []).append(measure(cap, rate, doc))
    emulated = emulated_sid(args.model)
    out = {"emulated_rms": emulated, "model": args.model, "settings": {}}
    for label, rs in runs.items():
        out["settings"][label] = {"repeats": len(rs), "t0": [r["t0"] for r in rs], "measured": combine(rs)}
        out["settings"][label]["derived"] = derive(out["settings"][label]["measured"], emulated)
    if args.reference:
        ref = json.loads(args.reference.read_text())[args.model]
        measurement = {
            "device": "C64 Ultimate", "firmware": args.firmware, "date": args.date,
            "method": "tools/digi_calibrate.py scene: 440 Hz full-scale sine samples (8 and 16 bit) at volume 63, 32, 16 and pan 0, 4, 8, "
                      "12, 15 against a one-voice triangle on UltiSID 1 and 2 ($18 = 15, filter off, sustain 15), captured from the audio "
                      f"stream (tools/calibrate_levels.py), {min(r['repeats'] for r in out['settings'].values())} or more repeats per setting; "
                      f"SID render reference: libsidplayfp-wasm reSIDfp {args.model}, same tone, left channel rms",
            "conditions": "UltiSID filter curve 8580 Lo, CPU 64 MHz turbo; shipped = Vol UltiSid/Socket -2 dB, Vol Sampler -6 dB, "
                          "Pan UltiSID 1 / Sampler L = Left 3, UltiSID 2 / Sampler R = Right 3; neutral = all 0 dB, Center"}
        out["sidwave"] = [sidwave_entry(k, v["measured"], ref, measurement) for k, v in out["settings"].items()]
    text = json.dumps(out, indent=1)
    if args.json:
        args.json.write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
