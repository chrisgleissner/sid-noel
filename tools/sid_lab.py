#!/usr/bin/env python3
"""Isolated SID timbre experiments: write a SIDNOEL1 REU stream that plays one test voice at a time.

Each configuration plays the same note sequence on one voice with every other voice silent, so a hardware
recording (capture/play.py) and the host emulation (tools/preview.py) of the same stream can be compared note by
note. Used to locate the roughness of the Region 7 aria lead on the C64 Ultimate (docs/reviews/timbre-lab.md).

Usage: sid_lab.py OUT.reu [--json OUT.json]   (the JSON lists every note's frame range and configuration)
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

CLOCK = 985_248
FPS = CLOCK / 19656
STREAM_OFFSET = 0x100000
REGISTER_ORDER = [r for r in range(25) if r not in (4, 11, 18)] + [4, 11, 18]
NOTES = (55, 60, 62, 64, 67, 72, 79)
NOTE_FRAMES = 80
GAP_FRAMES = 20
CONFIG_GAP = 50


def freq_word(midi):
    return round(440 * 2 ** ((midi - 69) / 12) * 2**24 / CLOCK)


# A configuration: voice (1..30), wave ("pulse", "tri", "saw"), pw (fraction), pwm (lo, hi, frames each way) or
# None, vib (depth semitones, rate Hz, delay frames) or None, saw_frame (one sawtooth frame at the attack),
# ad, sr, sid_filter (cutoff register 0..2047, resonance 0..15, route bits, mode bits) or None, volume.
ARIA = dict(wave="pulse", pw=0.40, pwm=(0.36, 0.48, 70), vib=(0.18, 5.0, 24), saw_frame=True, ad=0x27, sr=0x98)
CONFIGS = [
    ("aria_ulti", dict(ARIA, voice=12)),
    ("pulse40_plain_ulti", dict(ARIA, voice=12, pwm=None, vib=None, saw_frame=False)),
    ("pulse40_pwm_ulti", dict(ARIA, voice=12, vib=None, saw_frame=False)),
    ("pulse40_vib_ulti", dict(ARIA, voice=12, pwm=None, saw_frame=False)),
    ("pulse50_plain_ulti", dict(ARIA, voice=12, pw=0.5, pwm=None, vib=None, saw_frame=False)),
    ("pulse25_plain_ulti", dict(ARIA, voice=12, pw=0.25, pwm=None, vib=None, saw_frame=False)),
    ("tri_plain_ulti", dict(ARIA, voice=12, wave="tri", pwm=None, vib=None, saw_frame=False)),
    ("saw_plain_ulti", dict(ARIA, voice=12, wave="saw", pwm=None, vib=None, saw_frame=False)),
    ("aria_filtered_ulti", dict(ARIA, voice=10, sid_filter=(400, 2, 1, 0x10))),
    ("echo_path_ulti", dict(ARIA, voice=2, sid_filter=(85, 2, 7, 0x10), volume=5)),
    ("aria_socket", dict(ARIA, voice=28)),
    ("pulse40_plain_socket", dict(ARIA, voice=28, pwm=None, vib=None, saw_frame=False)),
    ("tri_plain_socket", dict(ARIA, voice=28, wave="tri", pwm=None, vib=None, saw_frame=False)),
]
WAVE_BITS = {"tri": 0x10, "saw": 0x20, "pulse": 0x40}


def schedule():
    """Per-frame register targets and a note list."""
    notes, frame = [], 25
    for name, c in CONFIGS:
        for m in NOTES:
            notes.append(dict(config=name, midi=m, on=frame, off=frame + NOTE_FRAMES, **{k: v for k, v in c.items()}))
            frame += NOTE_FRAMES + GAP_FRAMES
        frame += CONFIG_GAP
    return notes, frame + 25


def encode(notes, total):
    sids = [[0] * 25 for _ in range(10)]
    for regs in sids:
        regs[24] = 0x0F
    prev = [[-1] * 25 for _ in range(10)]
    by_frame = {}
    for n in notes:
        for f in range(n["on"] - 2, n["off"] + 40):
            by_frame[f] = n
    stream = bytearray()
    for f in range(total):
        n = by_frame.get(f)
        for regs in sids:
            for r in (4, 11, 18):
                regs[r] &= 0xF0  # gate off everywhere else
        if n is not None:
            sid, ch = (n["voice"] - 1) // 3, (n["voice"] - 1) % 3
            regs = sids[sid]
            base = ch * 7
            t = f - n["on"]
            bits = WAVE_BITS[n["wave"]]
            gate = 0 <= t < NOTE_FRAMES
            midi = n["midi"]
            if n["vib"] and t >= n["vib"][2]:
                depth, rate, delay = n["vib"]
                fade = min(1.0, (t - delay) / 30)
                midi = midi + depth * fade * math.sin(2 * math.pi * rate * (t - delay) / FPS)
            w = freq_word(midi)
            pw = n["pw"]
            if n["pwm"] and t >= 0:
                lo, hi, span = n["pwm"]
                ph = (t % (2 * span)) / span
                pw = lo + (hi - lo) * (ph if ph <= 1 else 2 - ph)
            pw12 = round(pw * 4095)
            if t == -2:
                regs[base + 4] = bits | 0x08                      # test bit: hard restart, phase reset
                regs[base + 5], regs[base + 6] = 0x00, 0x00
            elif t == -1:
                regs[base + 4] = bits
            regs[base + 0], regs[base + 1] = w & 255, w >> 8
            regs[base + 2], regs[base + 3] = pw12 & 255, pw12 >> 8
            if t >= 0:
                regs[base + 5], regs[base + 6] = n["ad"], n["sr"]
                if gate:
                    regs[base + 4] = (0x20 if (n["saw_frame"] and t == 0) else bits) | 1
                else:
                    regs[base + 4] = bits
            filt = n.get("sid_filter")
            if filt:
                cut, res, route, mode = filt
                regs[21], regs[22] = cut & 7, cut >> 3
                regs[23] = (res << 4) | route
                regs[24] = mode | n.get("volume", 15)
            else:
                regs[21] = regs[22] = regs[23] = 0
                regs[24] = n.get("volume", 15)
        for s, regs in enumerate(sids):
            for r in REGISTER_ORDER:
                if regs[r] != prev[s][r]:
                    stream.extend((s * 25 + r, regs[r]))
                    prev[s][r] = regs[r]
        stream.append(0xFF)
    stream.append(0xFE)
    return stream


def write_image(path, stream, nframes):
    header = bytearray(b"SIDNOEL1\x01")
    for field in (nframes, STREAM_OFFSET, len(stream), 0, 0):
        header.extend(field.to_bytes(3, "little"))
    header.append(sum(stream) & 255)
    with Path(path).open("wb") as out:
        out.write(header)
        out.seek(STREAM_OFFSET)
        out.write(stream)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    notes, total = schedule()
    write_image(a.out, encode(notes, total), total)
    if a.json:
        Path(a.json).write_text(json.dumps(dict(frames=total, fps=FPS, notes=notes), indent=1))
    print(f"{a.out}: {total} frames ({total / FPS:.1f} s), {len(notes)} notes")


if __name__ == "__main__":
    main()
