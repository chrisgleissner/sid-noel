#!/usr/bin/env python3
"""Assemble lossless indexed PNG frames from the Ultimate VIC UDP stream."""

import argparse
import json
from pathlib import Path
import struct
import time
import zlib

from capture_audio import Sequence, udp_stream

WIDTH = 384
HEIGHTS = {"pal": 272, "ntsc": 240}
PALETTE = bytes.fromhex(
    "000000 FFFFFF 9F4E44 6ABFC6 A057A3 5CAB5E 50459B C9D487 "
    "A1683C 6D5412 CB7E75 626262 898989 9AE29B 887ECB ADADAD"
)
ULTIMATE_PALETTE = bytes.fromhex(
    "000000 f7f7f7 8d2f34 6ad4cd 9835a4 4cb442 2c29b1 efef5d "
    "984e20 5b3800 d1676d 4a4a4a 7b7b7b 9fef93 6d6aef b2b2b2"
)
PALETTES = {"capture": PALETTE, "ultimate": ULTIMATE_PALETTE}

# The VIC sends the left pixel in the low nibble. PNG packs it in the high nibble.
SWAP_NIBBLES = bytes(((i & 15) << 4) | (i >> 4) for i in range(256))


def chunk(kind, payload):
    return (struct.pack(">I", len(payload)) + kind + payload
            + struct.pack(">I", zlib.crc32(kind + payload)))


def write_png(output, blocks, height, palette=PALETTE):
    pixels = b"".join(blocks[i] for i in range(0, height, 4)).translate(SWAP_NIBBLES)
    row_bytes = WIDTH // 2
    rows = b"".join(b"\x00" + pixels[i:i + row_bytes] for i in range(0, len(pixels), row_bytes))
    header = struct.pack(">IIBBBBB", WIDTH, height, 4, 3, 0, 0, 0)
    output.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                       + chunk(b"PLTE", palette) + chunk(b"IDAT", zlib.compress(rows))
                       + chunk(b"IEND", b""))


def capture_video(host, ip, port, output, count, mode, *, seconds=None, cancel=None, palette=PALETTE):
    if seconds is None and (count is None or count <= 0):
        raise ValueError("frame count must be positive")
    if seconds is not None and seconds <= 0:
        raise ValueError("capture seconds must be positive")
    height = HEIGHTS[mode]
    sequence = Sequence()
    frame = None
    blocks = {}
    first = last_saved = None
    packets = complete = incomplete = missing_frames = malformed = frame_order = line_order = 0
    if seconds is None:
        output.parent.mkdir(parents=True, exist_ok=True)
    else:
        output.mkdir(parents=True, exist_ok=True)
    with udp_stream(host, "video", ip, port) as (receiver, device_ip):
        deadline = time.monotonic() + 5 + (count or 0) / 20
        while complete != count and (remaining := deadline - time.monotonic()) > 0:
            if cancel is not None and cancel.is_set():
                break
            receiver.settimeout(min(remaining, 0.25) if cancel is not None else remaining)
            try:
                packet, source = receiver.recvfrom(2048)
            except TimeoutError:
                continue
            now = time.monotonic()
            if source[0] != device_ip:
                continue
            if len(packet) != 780:
                malformed += 1
                continue
            seq, number, line_flags, width, lines, depth, kind = struct.unpack_from("<HHHHBBH", packet)
            line = line_flags & 0x7fff
            last = bool(line_flags & 0x8000)
            if ((width, lines, depth, kind) != (WIDTH, 4, 4, 0) or line % 4
                    or line >= height or last != (line == height - 4)):
                malformed += 1
                continue
            if sequence.accept(seq) < 0:
                continue
            packets += 1
            if first is None:
                if line != 0:
                    continue
                first = now
                if seconds is not None:
                    deadline = first + seconds
            if frame is not None and number != frame:
                step = (number - frame) % 65536
                if step > 32767:
                    frame_order += 1
                    continue
                missing_frames += step - 1
                incomplete += bool(blocks)
                blocks.clear()
            frame = number
            if line != 4 * len(blocks):
                line_order += 1
            blocks[line] = packet[12:]
            if last and len(blocks) == height // 4:
                if seconds is not None:
                    name = output / f"{complete:06d}.png"
                else:
                    name = output if count == 1 else output.with_stem(f"{output.stem}-{complete:04d}")
                write_png(name, blocks, height, palette)
                complete += 1
                last_saved = now
                blocks.clear()
    report = dict(**sequence.report(), packets=packets, complete=complete, incomplete=incomplete,
                  trailing_partial=bool(blocks),
                  missing_frames=missing_frames, malformed=malformed, frame_order=frame_order,
                  line_order=line_order, last_frame=frame, width=WIDTH, height=height,
                  first_monotonic=first, last_monotonic=last_saved,
                  wall_seconds=last_saved - first if complete else 0)
    print(json.dumps(report), flush=True)
    if count is not None and complete != count:
        raise RuntimeError(f"wanted {count} complete frames, saved {complete}")
    if not complete:
        raise RuntimeError("no complete Ultimate video frames")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", default="c64u")
    parser.add_argument("--ip")
    parser.add_argument("--port", type=int, default=11000)
    parser.add_argument("--frames", type=int, default=1)
    parser.add_argument("--mode", choices=HEIGHTS, default="pal")
    args = parser.parse_args()
    capture_video(args.host, args.ip, args.port, args.output, args.frames, args.mode)
