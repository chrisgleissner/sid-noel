#!/usr/bin/env python3
"""Decode a SIDNOEL1 REU register stream into per-voice events (host only).

State model: frame f state = register file after applying all writes of frame f. Index n = sid*25+reg, voice v
(1..30) = sid (v-1)//3 + 1, channel (v-1)%3 (same mapping as tools/render_stream.mjs and --voice-delay).

Usage: python tools/decode_stream.py build/cycle.reu [--voice 12] [--from-frame 0 --to-frame 500]
Library: decode(path) -> Stream with .state (frames x 250 uint8), .writes (frames x 250 bool), .nframes,
         voice_events(stream, voice) -> list of dict events.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

PAL_CLOCK = 985248
PAL_FPS = 985248 / 19656
NREG = 250


@dataclass
class Stream:
    nframes: int
    state: np.ndarray          # (nframes, 250) register file after each frame
    written: np.ndarray        # (nframes, 250) bool, register written in that frame
    nwrites: np.ndarray        # (nframes,) number of writes
    wrap_marker: bool
    bad_index: list            # (frame, index) of any index >= 250 or malformed byte
    trailing: int
    sampler: list = None       # per frame, list of (offset, value) sampler writes ($FD records, version 2 streams)


def decode(path) -> Stream:
    raw = Path(path).read_bytes()
    if raw[:8] != b"SIDNOEL1":
        raise ValueError("bad magic")
    if raw[8] not in (1, 2):
        raise ValueError(f"unsupported version {raw[8]}")
    nframes = int.from_bytes(raw[9:12], "little")
    off = int.from_bytes(raw[12:15], "little")
    length = int.from_bytes(raw[15:18], "little")
    buf = np.frombuffer(raw, dtype=np.uint8, count=length, offset=off)
    state = np.zeros((nframes, NREG), dtype=np.uint8)
    written = np.zeros((nframes, NREG), dtype=bool)
    nw = np.zeros(nframes, dtype=np.int32)
    bad = []
    cur = np.zeros(NREG, dtype=np.uint8)
    f = 0
    i = 0
    n = len(buf)
    b = buf.tolist()
    wrap = False
    sampler = [[] for _ in range(nframes)]
    while i < n:
        c = b[i]
        if c == 0xFE:
            wrap = True
            i += 1
            break
        if c == 0xFF:
            state[f] = cur
            f += 1
            i += 1
            if f >= nframes:
                if i < n and b[i] == 0xFE:
                    wrap = True
                    i += 1
                break
            continue
        if c == 0xFD:                  # version 2: $FD offset value, a sampler write
            if f < nframes:
                sampler[f].append((b[i + 1], b[i + 2]))
            i += 3
            continue
        if c >= NREG:
            bad.append((f, c))
            i += 2
            continue
        cur[c] = b[i + 1]
        written[f, c] = True
        nw[f] += 1
        i += 2
    return Stream(f, state[:f], written[:f], nw[:f], wrap, bad, n - i, sampler[:f])


def voice_regs(voice: int):
    sid, ch = (voice - 1) // 3, (voice - 1) % 3
    base = sid * 25 + ch * 7
    return dict(lo=base, hi=base + 1, pwlo=base + 2, pwhi=base + 3, ctl=base + 4, ad=base + 5, sr=base + 6)


def freq_to_midi(freq):
    """SID frequency register (16 bit) to fractional MIDI pitch (PAL clock). 0 gives NaN."""
    f = np.asarray(freq, dtype=np.float64)
    hz = f * PAL_CLOCK / 16777216.0
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(f > 0, 69 + 12 * np.log2(hz / 440.0), np.nan)


def midi_to_freq(m):
    return 440.0 * 2 ** ((m - 69) / 12) * 16777216.0 / PAL_CLOCK


def voice_series(s: Stream, voice: int):
    r = voice_regs(voice)
    st = s.state
    freq = st[:, r["lo"]].astype(np.int32) | (st[:, r["hi"]].astype(np.int32) << 8)
    ctl = st[:, r["ctl"]]
    return dict(freq=freq, midi=freq_to_midi(freq), ctl=ctl, gate=(ctl & 1).astype(bool), wave=ctl >> 4,
                ad=st[:, r["ad"]], sr=st[:, r["sr"]],
                pw=st[:, r["pwlo"]].astype(np.int32) | ((st[:, r["pwhi"]].astype(np.int32) & 15) << 8))


WAVES = {1: "tri", 2: "saw", 4: "pulse", 8: "noise"}


def voice_events(s: Stream, voice: int):
    """Gate-on/off events plus waveform and ADSR changes of one voice."""
    v = voice_series(s, voice)
    ev = []
    g = v["gate"]
    prev = np.concatenate(([False], g[:-1]))
    for f in np.nonzero(g & ~prev)[0]:
        ev.append(dict(frame=int(f), kind="on", midi=float(v["midi"][f]), wave=int(v["wave"][f]), ad=int(v["ad"][f]), sr=int(v["sr"][f])))
    for f in np.nonzero(~g & prev)[0]:
        ev.append(dict(frame=int(f), kind="off"))
    for key in ("wave", "ad", "sr"):
        a = v[key]
        for f in np.nonzero(a[1:] != a[:-1])[0] + 1:
            ev.append(dict(frame=int(f), kind=key + "_change", value=int(a[f])))
    ev.sort(key=lambda e: (e["frame"], e["kind"]))
    return ev


def fmt_time(frame: float) -> str:
    sec = frame / PAL_FPS
    return f"{int(sec // 60):02d}:{sec % 60:05.2f}"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("reu")
    ap.add_argument("--voice", type=int, required=True)
    ap.add_argument("--from-frame", type=int, default=0)
    ap.add_argument("--to-frame", type=int, default=1 << 30)
    a = ap.parse_args(argv)
    s = decode(a.reu)
    for e in voice_events(s, a.voice):
        if a.from_frame <= e["frame"] < a.to_frame:
            print(fmt_time(e["frame"]), e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
