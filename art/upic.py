#!/usr/bin/env python3
"""Package uPic (384x256, 16 colours) REU images for native/upic.

REU layout (UPC1):
  $000000  SIDNOEL1 v1/v2 header (v2: stream has $FD sampler records); tag "UPC1" at 29, graphics CRC32 at 33
  $010000  picture, 192 byte columns x 256 rows, column-major, low nybble = even pixel
  $01C000  low block, 3 KiB, loaded to $0400-$0FFF (palette, effect tables)
  $01D000  palette animation and effect data (scene builds)
  $020000  fire frames (scene builds)
  music    stream copied byte for byte from a SIDNOEL1 music image
  $C00000  sample bank of the Ultimate Audio sampler (tools/digi_bank.py; only when the music is a version 2 image)
"""

import argparse
import os
import sys
from pathlib import Path
from zlib import crc32

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import digi_bank  # noqa: E402

W, H = 384, 256
ART_BASE = 0x010000
LOW_OFFSET = 0xC000             # relative to ART_BASE
LOW_SIZE = 0x0C00
DATA_OFFSET = 0xD000
FIRE_OFFSET = 0x10000

ULTIMATE = bytes.fromhex(
    "000000 f7f7f7 8d2f34 6ad4cd 9835a4 4cb442 2c29b1 efef5d "
    "984e20 5b3800 d1676d 4a4a4a 7b7b7b 9fef93 6d6aef b2b2b2")


def pack_picture(indices):
    """indices: (256, 384) uint8 0-15 -> 49152 bytes column-major."""
    idx = np.asarray(indices, dtype=np.uint8)
    assert idx.shape == (H, W) and idx.max() < 16
    pairs = idx[:, 0::2] | (idx[:, 1::2] << 4)      # (256, 192)
    return pairs.T.copy().tobytes()                 # column c: 256 rows


def unpack_picture(data):
    cols = np.frombuffer(data, dtype=np.uint8).reshape(192, 256).T
    out = np.empty((H, W), dtype=np.uint8)
    out[:, 0::2] = cols & 15
    out[:, 1::2] = cols >> 4
    return out


def padded(data, length):
    if len(data) > length:
        raise ValueError(f"{len(data)} bytes exceed section capacity {length}")
    return bytes(data).ljust(length, b"\0")


def read_music(path):
    image = Path(path).read_bytes()
    header = bytearray(image[:256])
    if len(header) != 256 or header[:8] != b"SIDNOEL1" or header[8] not in (1, 2):
        raise ValueError("expected a SIDNOEL1 v1 or v2 music image")
    offset, length = (int.from_bytes(header[i:i + 3], "little") for i in (12, 15))
    stream = image[offset:offset + length]
    if offset < 256 or offset % 256 or len(stream) != length or not length:
        raise ValueError("score is truncated")
    return header, stream


def read_bank(header, bank_dir=None, music=None):
    """(manifest, bytes) of the sample bank next to the music, or (None, b""). The bank belongs to a version 2 music
    image and to nothing else: a version 2 stream without a bank, or a bank beside a version 1 stream, is an error.
    The cycle's bank is SIDWave's <music>.ua.bin/.ua.json (tools/render_stream.mjs); the hardware-proof harness
    (tools/digi_scene.py) keeps digi-bank.json/.bin in the build directory."""
    bank_dir = Path(bank_dir or os.environ.get("SIDNOEL_BUILD_DIR") or Path(__file__).resolve().parents[1] / "build")
    manifest, blob = digi_bank.read_ua(music) if music else (None, b"")
    where = f"{music} has no .ua.json" if music else f"{bank_dir} has no digi-bank.json"
    if manifest is None:
        manifest, blob = digi_bank.read(bank_dir)
        where = f"neither its .ua.json nor {bank_dir}/digi-bank.json exists"
    if header[8] == 2 and manifest is None:
        raise ValueError(f"the music stream has sampler records (version 2) but {where}")
    if header[8] == 1 and manifest is not None:
        raise ValueError("a sample bank exists but the music stream is version 1: remove the stale bank")
    return manifest, blob


def write_image(music_path, output, picture, low, data=b"", fire=b"", music_base=None, bank_dir=None):
    header, stream = read_music(music_path)
    bank, bank_data = read_bank(header, bank_dir, music_path)
    graphics = padded(picture, LOW_OFFSET) + padded(low, LOW_SIZE)
    if data or fire:
        graphics = padded(graphics, DATA_OFFSET) + data
    if fire:
        graphics = padded(graphics, FIRE_OFFSET) + fire
    graphics = padded(graphics, (len(graphics) + 255) // 256 * 256)
    end = ART_BASE + len(graphics)
    if music_base is None:
        music_base = max(0x100000, (end + 0xFFFF) // 0x10000 * 0x10000)
    if bank:
        digi_bank.check(bank, bank_data, music_end=music_base + len(stream))
    if end > music_base or music_base + len(stream) > 16 * 1024 ** 2:
        raise ValueError(f"REU layout overflow: graphics end at ${end:06x}, music base ${music_base:06x}, "
                         f"music {len(stream)} bytes, limit {16 * 1024 ** 2} bytes")
    for start, value in ((12, music_base), (18, ART_BASE), (21, len(graphics))):
        header[start:start + 3] = value.to_bytes(3, "little")
    # the identity covers the sample bank too, so a changed bank reloads the REU image although the stream CRC is equal
    header[29:37] = b"UPC1" + crc32(bank_data, crc32(graphics)).to_bytes(4, "little")
    with Path(output).open("wb") as release:
        release.write(padded(header, ART_BASE))
        release.write(padded(graphics, music_base - ART_BASE))
        release.write(stream)
        if bank:
            release.write(bytes(bank["base"] - music_base - len(stream)))
            release.write(bank_data)
    return dict(graphics=len(graphics), music_base=music_base, stream=len(stream),
                total=music_base + len(stream), bank=len(bank_data), bank_base=bank["base"] if bank else None)


def test_picture():
    """Edge frame, single-dot stripes at both edges, 16 bars, ramps."""
    p = np.zeros((H, W), dtype=np.uint8)
    for i in range(16):
        p[32:224, 24 * i:24 * i + 24] = i
    # single-dot vertical stripes at both edges, rows 0-31
    x = np.arange(W)
    stripes = np.where(x % 2 == 0, 1, 0).astype(np.uint8)
    p[0:32, 0:32] = stripes[0:32]
    p[0:32, W - 32:] = np.where((x[W - 32:] % 2) == 1, 7, 2)
    # horizontal single-row stripes, bottom left/right
    rows = np.arange(224, 256)
    p[224:256, 0:32] = np.where(rows % 2 == 0, 3, 6)[:, None]
    p[224:256, W - 32:] = np.where(rows % 2 == 0, 5, 4)[:, None]
    # diagonal and a pixel ramp in the middle strips
    for y in range(32):
        p[y, 64 + y] = 1
        p[224 + y, 64 + 2 * y: 66 + 2 * y] = 13
    for i in range(256):
        p[8:24, 128 + i // 2 * 0 + i // 1 * 0 + i // 2 + 0] = (i // 16) & 15
    # 1-pixel frame in colour 1 around the whole picture
    p[0, :] = 1
    p[-1, :] = 1
    p[:, 0] = 1
    p[:, -1] = 1
    # palette-test patch in colour 15
    p[100:156, 168:216] = 15
    return p


def preview(indices, palette, path, scale=2):
    from PIL import Image
    pal = np.frombuffer(palette, dtype=np.uint8).reshape(16, 3)
    rgb = pal[indices]
    Image.fromarray(rgb).resize((W * scale, H * scale), Image.NEAREST).save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("test", help="U1 test picture with the score")
    t.add_argument("music", type=Path)
    t.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "test":
        pic = test_picture()
        low = ULTIMATE
        info = write_image(args.music, args.output, pack_picture(pic), low)
        np.save(args.output.with_suffix(".indices.npy"), pic)
        preview(pic, ULTIMATE, args.output.with_suffix(".png"))
        print(info)


if __name__ == "__main__":
    main()
