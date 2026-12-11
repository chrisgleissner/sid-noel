#!/usr/bin/env python3
"""Seek records for the uPic player's song skip (native/upic/skip.s).

A "song" is one region of the cycle (music/cycle.py REGIONS). For the first frame F of every region the
record holds what the player needs to continue the stream from F:

  bytes   0-249  register file after frame F-1 (index n = sid*25 + reg; all zero for F = 0, as at power-on)
  bytes 250-252  frames_left at F (frame count - F), little endian
  bytes 253-254  REU page of the first token of frame F (middle byte, bank)
  byte      255  offset of that token within the page

The stream writes deltas, so the snapshot is the only way to enter it in the middle. Region start frames
come from the score (the sum of each block's frames), and the build fails when the score and the stream
disagree on the cycle's frame count.

  .venv/bin/python tools/seek_table.py build/cycle.reu      # print the table
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

import digi_merge

ROOT = Path(__file__).resolve().parents[1]
NREG = 250
RECORD = 256
FPS = 985248 / 19656
SAMPLER = 0xFD
SAMPLER_VOICES = 7
RAMP_FRAMES = 16          # native/upic/resident.s: volume writes go to vol_target while volume_limit < 16


def read_image(path_or_bytes):
    """(stream bytes, frame count, music base) of a SIDNOEL1 image."""
    raw = Path(path_or_bytes).read_bytes() if not isinstance(path_or_bytes, (bytes, bytearray)) else bytes(path_or_bytes)
    if raw[:8] != b"SIDNOEL1" or raw[8] not in (1, 2):
        raise ValueError("expected a SIDNOEL1 v1 or v2 image")
    nframes = int.from_bytes(raw[9:12], "little")
    base = int.from_bytes(raw[12:15], "little")
    length = int.from_bytes(raw[15:18], "little")
    stream = raw[base:base + length]
    if len(stream) != length or base % 256:
        raise ValueError("stream truncated or not page aligned")
    return stream, nframes, base


def walk(stream: bytes, nframes: int, wanted):
    """Decode the stream once. Returns (offsets, snapshots, volume_frames):
    offsets[f] = byte offset of frame f's first token for f in wanted, snapshots[f] = register file before
    frame f, volume_frames = frames that change the volume nibble (bits 0-3) of a mode/volume register
    (index sid*25+24); writes that change only the filter mode (bits 4-7) are not listed."""
    wanted = set(wanted)
    regs = bytearray(NREG)
    offsets, snapshots, volume_frames = {}, {}, set()
    f, i, n = 0, 0, len(stream)
    if 0 in wanted:
        offsets[0], snapshots[0] = 0, bytes(regs)
    while i < n:
        c = stream[i]
        if c == 0xFE:
            break
        if c == 0xFF:
            f += 1
            i += 1
            if f in wanted:
                offsets[f], snapshots[f] = i, bytes(regs)
            continue
        if c == SAMPLER:                     # version 2: $FD offset value, a sampler write (not part of the snapshot)
            i += 3
            continue
        if c >= NREG or i + 1 >= n:
            raise ValueError(f"bad token {c} at offset {i} (frame {f})")
        if c % 25 == 24 and (stream[i + 1] ^ regs[c]) & 0x0F:
            volume_frames.add(f)             # the volume nibble changes; filter-mode bits 4-7 alone do not count
        regs[c] = stream[i + 1]
        i += 2
    if f != nframes:
        raise ValueError(f"stream holds {f} frames, header says {nframes}")
    return offsets, snapshots, volume_frames


def sampler_sounding(stream: bytes, boundaries):
    """{frame: [voices]} of the sampler voices that are not silent (control 0 and volume 0) before each boundary
    frame, i.e. after the writes of the frame ahead of it. A boundary may be the frame count (the wrap)."""
    frames, _ = digi_merge.parse_stream(stream)
    wanted = set(boundaries)
    control, volume, out = {}, {}, {}
    for f in range(len(frames) + 1):
        if f in wanted:
            out[f] = sorted(v for v in range(SAMPLER_VOICES) if control.get(v, 0) or volume.get(v, 0))
        if f == len(frames):
            break
        for rec in frames[f]:
            if rec[0] == SAMPLER:
                _, offset, value = rec
                voice, reg = divmod(offset, 32)
                if reg == 0:
                    control[voice] = value
                elif reg == 1:
                    volume[voice] = value
    return out


def records(stream: bytes, nframes: int, base: int, starts) -> bytes:
    """One 256-byte record per region start frame."""
    starts = list(starts)
    if not starts or starts[0] != 0 or sorted(set(starts)) != starts or starts[-1] >= nframes:
        raise ValueError(f"region starts must begin at 0, increase and stay below {nframes}: {starts}")
    offsets, snapshots, volume_frames = walk(stream, nframes, starts)
    late = sorted(v for v in volume_frames if v >= RAMP_FRAMES)
    if late:
        # skip_land takes the volume nibble from vol_target, which only follows the stream during the ramp.
        # The filter-mode bits come from the seek record, so they may change after the ramp.
        raise ValueError(f"volume register written after the start ramp (frames {late[:5]}): the skip needs "
                         "vol_target to hold the current volume")
    # The record holds SID registers only. A song entered by a skip (or by the wrap) starts with every sampler
    # voice silent: control 0 and volume 0 before its first frame. native/upic/skip.s silences the live voices.
    loud = {f: v for f, v in sampler_sounding(stream, [*starts[1:], nframes]).items() if v}
    if loud:
        raise ValueError("sampler voices sound across a song start or the wrap (frame: voices): " +
                         ", ".join(f"{f}: {v}" for f, v in sorted(loud.items())))
    out = bytearray()
    for f in starts:
        page, offset = divmod(base + offsets[f], 256)
        rec = bytearray(snapshots[f])
        rec += (nframes - f).to_bytes(3, "little")
        rec += bytes((page & 0xFF, page >> 8, offset))
        assert len(rec) == RECORD
        out += rec
    return bytes(out)


def replay(image: bytes, record: bytes):
    """Play a SIDNOEL1 image from a seek record the way native/upic/skip.s does: load the snapshot, start
    reading at the record's REU page and offset with its frames_left, stop at the wrap token. Returns
    (register file after the last frame, frames played)."""
    stream, nframes, base = read_image(image)
    regs = bytearray(record[:NREG])
    frames_left = int.from_bytes(record[250:253], "little")
    i = (record[253] | record[254] << 8) * 256 + record[255] - base
    played = 0
    while True:
        c = stream[i]
        if c == 0xFE:
            if frames_left:
                raise ValueError("wrap token before the last frame")
            return bytes(regs), played
        if c == 0xFF:
            if not frames_left:
                raise ValueError("frame after the last frame")
            frames_left -= 1
            played += 1
            i += 1
            continue
        if c == SAMPLER:
            i += 3
            continue
        regs[c] = stream[i + 1]
        i += 2


def region_starts(out_dir=None):
    """First frame of every region, from the score: the frames of the blocks before it (music/kit.py)."""
    sys.path[:0] = [str(ROOT / "tools")]
    import score_checks

    if out_dir is None:
        with tempfile.TemporaryDirectory() as tmp:
            return region_starts(tmp)
    regions = score_checks.build_cycle(Path(out_dir))
    starts, total = [], 0
    for r in regions:
        starts.append(total)
        total += r.frames
    return starts, total


def build(music, starts=None, total=None, base=None):
    """Records for the music image, with the stream at REU address `base` (default: where the image has it);
    region starts from the score unless given. Returns (records, frames_left)."""
    stream, nframes, image_base = read_image(music)
    base = image_base if base is None else base
    if starts is None:
        starts, total = region_starts()
    if total is not None and total != nframes:
        raise SystemExit(f"score and stream disagree: the score has {total} frames, {music} has {nframes}; "
                         "rebuild the stream (./build.sh render)")
    return records(stream, nframes, base, starts), [nframes - f for f in starts]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("music", type=Path)
    args = parser.parse_args(argv)
    data, frames_left = build(args.music)
    nframes = frames_left[0]
    for k, left in enumerate(frames_left):
        rec = data[k * RECORD:(k + 1) * RECORD]
        start = nframes - left
        print(f"region {k + 1:2d}  frame {start:6d}  {start / FPS:7.1f} s  page ${rec[254]:02x}{rec[253]:02x} "
              f"offset {rec[255]:3d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
