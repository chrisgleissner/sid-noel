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
# The VIC sends the left pixel in the low nibble. PNG packs it in the high nibble.
SWAP_NIBBLES = bytes(((i & 15) << 4) | (i >> 4) for i in range(256))


def chunk(kind, payload):
    return (struct.pack(">I", len(payload)) + kind + payload
            + struct.pack(">I", zlib.crc32(kind + payload)))


def write_png(output, blocks, height):
    pixels = b"".join(blocks[i] for i in range(0, height, 4)).translate(SWAP_NIBBLES)
    row_bytes = WIDTH // 2
    rows = b"".join(b"\x00" + pixels[i:i + row_bytes] for i in range(0, len(pixels), row_bytes))
    header = struct.pack(">IIBBBBB", WIDTH, height, 4, 3, 0, 0, 0)
    output.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                       + chunk(b"PLTE", PALETTE) + chunk(b"IDAT", zlib.compress(rows))
                       + chunk(b"IEND", b""))


def capture_video(host, ip, port, output, count, mode):
    if count <= 0:
        raise ValueError("frame count must be positive")
    height = HEIGHTS[mode]
    sequence = Sequence()
    frame = None
    blocks = {}
    synchronized = False
    complete = incomplete = missing_frames = malformed = frame_order = line_order = 0
    output.parent.mkdir(parents=True, exist_ok=True)
    with udp_stream(host, "video", ip, port) as (receiver, device_ip):
        deadline = time.monotonic() + 5 + count / 20
        while complete < count and (remaining := deadline - time.monotonic()) > 0:
            receiver.settimeout(remaining)
            try:
                packet, source = receiver.recvfrom(2048)
            except TimeoutError:
                break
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
            if not synchronized:
                if line != 0:
                    continue
                synchronized = True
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
                name = output if count == 1 else output.with_stem(f"{output.stem}-{complete:04d}")
                write_png(name, blocks, height)
                complete += 1
                blocks.clear()
    report = dict(**sequence.report(), complete=complete, incomplete=incomplete + bool(blocks),
                  missing_frames=missing_frames, malformed=malformed, frame_order=frame_order,
                  line_order=line_order, last_frame=frame, width=WIDTH, height=height)
    print(json.dumps(report), flush=True)
    if complete != count:
        raise RuntimeError(f"wanted {count} complete frames, saved {complete}")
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
