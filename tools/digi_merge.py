#!/usr/bin/env python3
"""Merge the sampler writes of build/digi.json into a rendered SIDNOEL register stream (version 2).

A frame of the stream is a list of records ended by $FF: `index value` (SID register, index 0-249) or
`$FD offset value` (write `value` to $DF20 + offset, the Ultimate Audio sampler; native/upic/resident.s executes it
only when the sampler was detected). After the last frame a single $FE wraps to frame 0.

Sampler records are appended after the SID writes of their frame. The merge runs after SIDWave rendering and
splicing, so the SID writes are byte for byte the ones of the rendered stream. Version 2 is set in the header,
and the additive checksum (offset 24) and build id (CRC32 of the stream, offset 25) are recomputed as
tools/render_stream.mjs writes them. The stream offset stays where it was (page aligned), and the player's
256-byte pages and the REU layout need no other change because the stream length is the only thing that grows.

  .venv/bin/python tools/digi_merge.py build/cycle.reu build/digi.json [-o build/cycle.reu]
"""
from __future__ import annotations

import argparse
import json
import sys
import zlib
from pathlib import Path

MAGIC = b"SIDNOEL1"
SAMPLER = 0xFD            # record: offset, value
FRAME_END = 0xFF
WRAP = 0xFE
N_REGS = 250
HEADER_SIZE = 256
MAX_OFFSET = 0xDF         # $DF20 + $DF = $DFFF
VOICES = 7


def parse_stream(stream):
    """Split a stream into frames. Each frame is a list of records: (index, value) for SID registers and
    (0xFD, offset, value) for sampler writes. Returns (frames, wrapped)."""
    frames, cur, i, n = [], [], 0, len(stream)
    while i < n:
        c = stream[i]
        if c == FRAME_END:
            frames.append(cur)
            cur = []
            i += 1
        elif c == WRAP and not cur:
            return frames, i == n - 1
        elif c == SAMPLER:
            if i + 2 >= n:
                raise ValueError(f"frame {len(frames)}: stream ends inside a sampler record")
            cur.append((SAMPLER, stream[i + 1], stream[i + 2]))
            i += 3
        elif c < N_REGS:
            if i + 1 >= n:
                raise ValueError(f"frame {len(frames)}: stream ends inside a write")
            cur.append((c, stream[i + 1]))
            i += 2
        else:
            raise ValueError(f"frame {len(frames)}: bad token ${c:02x} at byte {i}")
    if cur:
        raise ValueError(f"frame {len(frames)} has no $FF terminator")
    return frames, False


def encode_stream(frames):
    """The inverse of parse_stream, with the $FE wrap token at the end."""
    out = bytearray()
    for frame in frames:
        for rec in frame:
            out += bytes(rec)
        out.append(FRAME_END)
    out.append(WRAP)
    return bytes(out)


def sampler_records(events, nframes):
    """{frame: [(offset, value), ...]} (JSON keys are strings) -> {frame: [(0xFD, offset, value), ...]}."""
    out = {}
    for key, writes in events.items():
        frame = int(key)
        if not 0 <= frame < nframes:
            raise ValueError(f"sampler event at frame {frame} is outside the stream ({nframes} frames)")
        for offset, value in writes:
            if not (0 <= offset <= MAX_OFFSET and offset // 32 < VOICES + 1 and 0 <= value <= 255):
                raise ValueError(f"frame {frame}: bad sampler write offset ${offset:x} value {value}")
            out.setdefault(frame, []).append((SAMPLER, offset, value))
    return out


def header_fields(stream, nframes, header):
    """Header with version 2, the stream length, checksum and build id of `stream`."""
    h = bytearray(header)
    h[8] = 2
    h[9:12] = nframes.to_bytes(3, "little")
    h[15:18] = len(stream).to_bytes(3, "little")
    h[24] = sum(stream) & 255
    h[25:29] = zlib.crc32(stream).to_bytes(4, "little")
    return bytes(h)


def read_image(image):
    """(header, stream offset, stream bytes, frame count) of a version 1 or 2 image."""
    if image[:8] != MAGIC or image[8] not in (1, 2):
        raise ValueError(f"not a SIDNOEL version 1 or 2 image (magic {image[:9]!r})")
    nframes = int.from_bytes(image[9:12], "little")
    offset = int.from_bytes(image[12:15], "little")
    length = int.from_bytes(image[15:18], "little")
    if offset < HEADER_SIZE or offset % 256 or offset + length > len(image):
        raise ValueError("stream offset or length is invalid")
    return bytes(image[:HEADER_SIZE]), offset, bytes(image[offset:offset + length]), nframes


def merge(image, events):
    """Return a version 2 image with the sampler `events` merged in. Sampler records already in the image are
    replaced, so merging twice gives the same image. With no events the SID writes are kept and the stream
    still becomes version 2."""
    header, offset, stream, nframes = read_image(image)
    frames, wrapped = parse_stream(stream)
    if len(frames) != nframes or not wrapped:
        raise ValueError(f"stream holds {len(frames)} frames (header {nframes}) or lacks its $FE wrap")
    extra = sampler_records(events, nframes)
    merged = [[r for r in frame if r[0] != SAMPLER] + extra.get(f, []) for f, frame in enumerate(frames)]
    new = encode_stream(merged)
    if offset + len(new) > 0x1000000:
        raise ValueError("merged stream does not fit the 16 MB REU")
    return header_fields(new, nframes, header) + bytes(image[HEADER_SIZE:offset]) + new


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("image", type=Path)
    ap.add_argument("digi", type=Path, help="build/digi.json")
    ap.add_argument("-o", "--out", type=Path)
    args = ap.parse_args(argv)
    doc = json.loads(args.digi.read_text())
    image = args.image.read_bytes()
    nframes = int.from_bytes(image[9:12], "little")
    if doc["frames"] != nframes:
        raise SystemExit(f"{args.digi} was made for {doc['frames']} frames, {args.image} has {nframes}: "
                         "rebuild the score and the stream together")
    out = merge(image, doc["events"])
    (args.out or args.image).write_bytes(out)
    n = sum(len(w) for w in doc["events"].values())
    print(f"{args.out or args.image}: version 2, {n} sampler writes in {len(doc['events'])} frames, "
          f"stream {len(out) - int.from_bytes(out[12:15], 'little')} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
