#!/usr/bin/env python3
"""Structural checks for a SIDNOEL1 REU register-stream image and its render statistics.

Image layout and stream encoding: docs/STATE.md, "Register stream format". A frame is a list of
(register index, value) pairs terminated by $FF. After the last frame a single $FE tells the player to
wrap to frame 0. Index n selects SID n // 25, register n % 25.

Usage: python tools/stream_checks.py build/cycle.reu [--stats build/cycle-stats.json]
Exits non-zero when any check fails.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zlib
from dataclasses import dataclass, field
from pathlib import Path

MAGIC = b"SIDNOEL1"
HEADER_SIZE = 256
FRAME_END = 0xFF
WRAP = 0xFE
SAMPLER = 0xFD              # version 2: $FD offset value writes the Ultimate Audio sampler at $DF20 + offset
SAMPLER_MAX_OFFSET = 0xDF
SIDS = 10
REGS_PER_SID = 25
N_REGS = SIDS * REGS_PER_SID
CONTROL_REGS = (4, 11, 18)  # voice control registers within a SID; bit 0 is the gate
MAX_WRITES_PER_FRAME = 511  # player limit (docs/STATE.md); a sampler record counts as one write
# Render statistics limits. Observed on the full cycle: worstCycles 40001, splice stateDiff 26,
# wrapStateDiff 40 registers. The limits leave a margin and catch a change of kind, not of degree.
# SIDWave runs offline. Allow the denser tutti while still rejecting trace
# runaways. Native playback has its own write budget and raster telemetry.
MAX_WORST_CYCLES = 50_000
MAX_SPLICE_DIFF = 32
MAX_WRAP_DIFF = 48
MAX_WRAP_GATE_DIFF = 2  # observed 1 (sid6 voice 2 releases at the wrap of the current cycle)


class StreamError(ValueError):
    """The image is too damaged to analyse further."""


@dataclass
class Image:
    frames: int
    stream_offset: int
    stream_length: int
    checksum: int
    build_id: int
    stream: bytes
    header: bytes


@dataclass
class Parsed:
    frames: list  # list of [(index, value), ...]; SID writes only
    wraps: int
    problems: list
    sampler: list = field(default_factory=list)  # per frame, list of (offset, value) sampler writes


def le(data, offset, size):
    return int.from_bytes(data[offset:offset + size], "little")


def parse_image(data: bytes) -> Image:
    if len(data) < HEADER_SIZE:
        raise StreamError("image shorter than the 256-byte header")
    if data[:8] != MAGIC:
        raise StreamError(f"bad magic {data[:8]!r}")
    if data[8] not in (1, 2):
        raise StreamError(f"unsupported version {data[8]}")
    offset, length = le(data, 12, 3), le(data, 15, 3)
    if offset < HEADER_SIZE or offset + length > len(data):
        raise StreamError("stream lies outside the image")
    return Image(frames=le(data, 9, 3), stream_offset=offset, stream_length=length, checksum=data[24],
                 build_id=le(data, 25, 4), stream=bytes(data[offset:offset + length]), header=bytes(data[:HEADER_SIZE]))


def parse_stream(stream: bytes) -> Parsed:
    """Split the stream into frames, collecting structural problems instead of stopping at the first."""
    frames, problems, wraps, sampler = [], [], 0, []
    cur, cur_s, pos, n = [], [], 0, len(stream)
    in_frame = False
    while pos < n:
        b = stream[pos]
        if b == FRAME_END:
            frames.append(cur)
            sampler.append(cur_s)
            cur, cur_s, in_frame = [], [], False
            pos += 1
        elif b == WRAP and not in_frame:
            wraps += 1
            if frames and pos != n - 1:
                problems.append(f"wrap marker at byte {pos} is not the last byte of the stream")
            pos += 1
        elif b == SAMPLER:
            if pos + 2 >= n:
                problems.append(f"frame {len(frames)}: stream ends inside a sampler record")
                break
            if stream[pos + 1] > SAMPLER_MAX_OFFSET:
                problems.append(f"frame {len(frames)}: sampler offset ${stream[pos + 1]:02x} outside $00-$DF")
            cur_s.append((stream[pos + 1], stream[pos + 2]))
            in_frame = True
            pos += 3
        elif b >= N_REGS:
            problems.append(f"frame {len(frames)}: register index {b} outside 0-{N_REGS - 1}")
            pos += 1
            in_frame = True
        else:
            if pos + 1 >= n:
                problems.append(f"frame {len(frames)}: stream ends inside a write")
                break
            cur.append((b, stream[pos + 1]))
            in_frame = True
            pos += 2
    if in_frame:
        problems.append(f"frame {len(frames)} has no $FF terminator")
    return Parsed(frames, wraps, problems, sampler)


def check_image(data: bytes, max_writes: int = MAX_WRITES_PER_FRAME) -> list:
    """Return a list of problem descriptions; empty means the image is sound."""
    try:
        img = parse_image(data)
    except StreamError as exc:
        return [str(exc)]
    problems = []
    if img.checksum != sum(img.stream) & 255:
        problems.append(f"additive checksum {img.checksum} != {sum(img.stream) & 255}")
    crc = zlib.crc32(img.stream)
    if img.build_id != crc:
        problems.append(f"build id {img.build_id:08x} != stream CRC32 {crc:08x}")
    if any(img.header[29:]):
        problems.append("header bytes 29-255 are not zero")
    parsed = parse_stream(img.stream)
    problems += parsed.problems[:10]
    if img.header[8] == 1 and any(parsed.sampler):
        problems.append("a version 1 stream holds sampler records ($FD)")
    if len(parsed.frames) != img.frames:
        problems.append(f"header declares {img.frames} frames, stream holds {len(parsed.frames)}")
    if parsed.wraps != 1:
        problems.append(f"expected exactly one $FE wrap marker, found {parsed.wraps}")
    elif img.stream[-1:] != bytes([WRAP]):
        problems.append("stream does not end with the $FE wrap marker")
    heavy = [i for i, f in enumerate(parsed.frames) if len(f) + len(parsed.sampler[i]) > max_writes]
    if heavy:
        problems.append(f"{len(heavy)} frames exceed {max_writes} writes (first: frame {heavy[0]}, "
                        f"{len(parsed.frames[heavy[0]]) + len(parsed.sampler[heavy[0]])} writes)")
    if parsed.frames and not parsed.frames[0]:
        problems.append("the first frame (keyframe) writes nothing")
    raises = sustain_raises(parsed.frames)
    if raises:
        by_voice = {}
        for v, f, a, b in raises:
            by_voice.setdefault(v, []).append(f"frame {f} {a}->{b}")
        problems.append(f"{len(raises)} sustain raises under a held gate (the voice goes silent): " +
                        "; ".join(f"voice {v}: {', '.join(e[:3])}{'...' if len(e) > 3 else ''}" for v, e in sorted(by_voice.items())))
    return problems


def sustain_raises(frames):
    """Sustain increases under a held gate: (voice 1-30, frame, old level, new level) for every frame in which a voice's
    gate is on at the end of the previous and of this frame while the sustain nibble of its SR register rises.

    The SID envelope only decays toward the sustain level (the comparison is "not equal"), so a raise under a held gate
    sends the envelope counter down to zero and the voice stays silent until its next gate-on. tools/render_stream.mjs
    rewrites such raises into a one-frame retrigger; any that remain are renderer bugs."""
    out = []
    prev = None
    for f, state in enumerate(replay(frames)):
        if prev is not None:
            for v in range(SIDS * 3):
                ctl = (v // 3) * REGS_PER_SID + (v % 3) * 7 + 4
                if prev[ctl] & 1 and state[ctl] & 1 and state[ctl + 2] >> 4 > prev[ctl + 2] >> 4:
                    out.append((v + 1, f, prev[ctl + 2] >> 4, state[ctl + 2] >> 4))
        prev = list(state)
    return out


def replay(frames):
    """Yield the 250-register state after each frame, starting from all zero."""
    state = [0] * N_REGS
    for frame in frames:
        for index, value in frame:
            state[index] = value
        yield state


def parse_reg_diff(entry: str):
    """'sid4.r4:16->0' -> (sid index 0-9, register, old, new)."""
    match = re.fullmatch(r"sid(\d+)\.r(\d+):(\d+)->(\d+)", entry)
    if not match:
        raise StreamError(f"unrecognised register difference {entry!r}")
    sid, reg, old, new = map(int, match.groups())
    return sid - 1, reg, old, new


def gate_differences(entries):
    """Register differences that change a voice gate bit."""
    out = []
    for entry in entries:
        sid, reg, old, new = parse_reg_diff(entry)
        if reg in CONTROL_REGS and (old ^ new) & 1:
            out.append(entry)
    return out


def check_stats(stats: dict, max_cycles: int = MAX_WORST_CYCLES, max_splice: int = MAX_SPLICE_DIFF,
                max_wrap: int = MAX_WRAP_DIFF, max_gate: int = MAX_WRAP_GATE_DIFF, max_writes: int = MAX_WRITES_PER_FRAME) -> list:
    """Checks on the statistics file written by tools/render_stream.mjs --stats."""
    problems = []
    worst = [(w["worstCycles"], i) for i, w in enumerate(stats.get("windows", []))]
    if not worst:
        problems.append("stats list no render windows")
    else:
        cycles, window = max(worst)
        if cycles >= max_cycles:
            problems.append(f"window {window}: worstCycles {cycles} >= {max_cycles}")
    for s in stats.get("splices", []):
        if s["stateDiff"] > max_splice:
            problems.append(f"splice at window {s['window']}: {s['stateDiff']} registers differ (limit {max_splice})")
    wrap = stats.get("wrapStateDiff") or []
    if len(wrap) > max_wrap:
        problems.append(f"wrapStateDiff lists {len(wrap)} registers (limit {max_wrap})")
    gates = gate_differences(wrap)
    if len(gates) > max_gate:
        problems.append("gate bit differs across the wrap: " + ", ".join(gates))
    # 2 bytes per write plus the terminator
    if stats.get("bytesPerFrame", {}).get("max", 0) > 2 * max_writes + 1:
        problems.append(f"largest frame is {stats['bytesPerFrame']['max']} bytes, above {max_writes} writes")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("image", type=Path)
    parser.add_argument("--stats", type=Path)
    args = parser.parse_args(argv)
    data = args.image.read_bytes()
    problems = check_image(data)
    if args.stats:
        problems += check_stats(json.loads(args.stats.read_text()))
    for p in problems:
        print("FAIL", p)
    print("stream checks:", "FAIL" if problems else "ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
