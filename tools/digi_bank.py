#!/usr/bin/env python3
"""The sample bank of the Ultimate Audio sampler: layout, manifest and placement in the REU image.

The bank is one block at a fixed REU offset (BANK_BASE, up to BANK_END). In the cycle build SIDWave makes it:
tools/render_stream.mjs writes <music>.ua.bin and <music>.ua.json next to the stream (`read_ua` reads them) and
art/upic.py packs the bytes at BANK_BASE. The `write`/`read`/`pack` functions (digi-bank.json/.bin) are the layout of the
hardware-proof harness (tools/digi_scene.py, tools/digi_calibrate.py). `check` holds the bounds rules for both.

Sampler addresses are `SAMPLER_REU_BASE + REU offset` (REU memory starts at $1000000 in sampler address space).
"""
from __future__ import annotations

import json
from pathlib import Path

BANK_BASE = 0xC00000          # REU offset of the bank
BANK_END = 0x1000000          # end of the 16 MB REU
SAMPLER_REU_BASE = 0x1000000  # sampler address of REU offset 0
ALIGN = 256                   # every sample starts on a page
TAIL = 64                     # bytes of zeros after every sample, so a finished voice rests at level 0


def align(value, step=ALIGN):
    return (value + step - 1) // step * step


def layout(sizes, base=BANK_BASE, end=BANK_END):
    """Place sample blocks one after the other. `sizes` is a list of (name, length in bytes); the returned
    entries carry the REU offset of every name. Raises ValueError when the bank would pass `end`."""
    entries, cursor = {}, base
    for name, length in sizes:
        entries[name] = cursor
        cursor += align(length)
    if cursor > end:
        raise ValueError(f"sample bank needs {cursor - base} bytes, only {end - base} fit between ${base:06x} and ${end:06x}")
    return entries, cursor


def pack(blocks, base=BANK_BASE, end=BANK_END):
    """blocks: list of (name, bytes). Returns (manifest entries {name: {offset, length}}, bank bytes). The bank
    bytes start at `base`; each block is zero-padded to a page."""
    entries, bank_end = layout([(n, len(b)) for n, b in blocks], base, end)
    data = bytearray(bank_end - base)
    out = {}
    for name, raw in blocks:
        off = entries[name]
        data[off - base:off - base + len(raw)] = raw
        out[name] = {"offset": off, "length": len(raw)}
    return out, bytes(data)


def write(directory, samples, data, base=BANK_BASE):
    """Write digi-bank.json (layout; `samples` = {name: {offset, length, bits, divider, ...}}) and digi-bank.bin."""
    directory = Path(directory)
    manifest = {"base": base, "size": len(data), "samples": samples}
    (directory / "digi-bank.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    (directory / "digi-bank.bin").write_bytes(data)


def read(directory):
    """(manifest, bank bytes) written by `write`, or (None, b"") when the directory has no bank."""
    directory = Path(directory)
    manifest_path = directory / "digi-bank.json"
    if not manifest_path.exists():
        return None, b""
    manifest = json.loads(manifest_path.read_text())
    data = (directory / "digi-bank.bin").read_bytes()
    check(manifest, data)
    return manifest, data


def ua_paths(music_path):
    """(bin, json) next to a music image: `build/cycle.reu` -> `build/cycle.ua.bin`, `build/cycle.ua.json`."""
    stem = Path(music_path).with_suffix("")
    return stem.with_suffix(".ua.bin"), stem.with_suffix(".ua.json")


def read_ua(music_path):
    """(manifest, bank bytes) of the SIDWave bank next to a music image, or (None, b"") when there is none. The
    manifest has the layout `check` validates: `base`, `size` and `samples` {name: {offset (REU offset), length, ...}}."""
    bin_path, json_path = ua_paths(music_path)
    if not json_path.exists():
        return None, b""
    ua = json.loads(json_path.read_text())
    data = bin_path.read_bytes()
    if ua.get("load") != "external":
        raise ValueError(f"{json_path}: bank load is {ua.get('load')!r}, not external")
    manifest = {"base": ua["base"], "size": ua["size"],
                "samples": {e["name"]: {**e, "offset": ua["base"] + e["offset"]} for e in ua["entries"]}}
    check(manifest, data)
    return manifest, data


def check(manifest, data, music_end=None):
    """Validate a manifest against its bytes and, when given, the end of the music stream in the REU."""
    base = manifest["base"]
    if base != BANK_BASE:
        raise ValueError(f"bank base ${base:06x} is not ${BANK_BASE:06x}")
    if base + len(data) > BANK_END:
        raise ValueError(f"bank ends at ${base + len(data):06x}, past ${BANK_END:06x}")
    if manifest["size"] != len(data):
        raise ValueError("manifest size and bank bytes differ")
    if music_end is not None and music_end > base:
        raise ValueError(f"music stream ends at ${music_end:06x}, past the sample bank at ${base:06x}")
    for name, e in manifest["samples"].items():
        if e["offset"] % ALIGN or e["offset"] < base or e["offset"] + e["length"] > base + len(data):
            raise ValueError(f"sample {name}: offset ${e['offset']:06x} length {e['length']} lies outside the bank")


def place(image, manifest, data, music_end):
    """Return `image` (bytes) extended so that the bank sits at BANK_BASE. Asserts the music ends below it."""
    check(manifest, data, music_end)
    if len(image) > manifest["base"]:
        raise ValueError(f"image is {len(image)} bytes, longer than the bank base ${manifest['base']:06x}")
    return bytes(image).ljust(manifest["base"], b"\0") + data
