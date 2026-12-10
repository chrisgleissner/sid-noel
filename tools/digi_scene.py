#!/usr/bin/env python3
"""Hardware test scene for the Ultimate Audio sampler: an excerpt of a rendered stream plus a fixed schedule of
placeholder-sample hits (music/digi.py TEST_SAMPLES, never shipped), built into a scene REU image.

Timeline (frames at 50.12 Hz): the excerpt's music plays to LAB_AT with sparse hits over it (for the envelope
correlation and onset timing). At LAB_AT every SID voice is released and the stream writes no more SID registers,
so the following "lab" segment holds the sampler alone: pitch, pan, volume, fade and polyphony hits, then a
silence check. The scene image is an existing uPic scene image with its music stream replaced by the excerpt
(version 2, with `$FD` records) and the sample bank at $C00000.

  .venv/bin/python tools/digi_scene.py --scene build/upic/scene.reu --music build/cycle.reu --out build/digi-scene
Writes OUT/{music.reu, digi.json, digi-bank.*, scene.reu}. native/upic/build.sh then builds the PRG.
"""
from __future__ import annotations

import argparse
import json
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "music")]
import digi as D  # noqa: E402
import digi_bank  # noqa: E402
import digi_merge  # noqa: E402

NREG = 250
LAB_AT = 1850          # frame at which the SID voices are released
LAB_START = 1950       # first lab hit
REUSE_AT = 3300        # first frame of the voice reuse section
TOTAL = 3800           # frames of the excerpt (about 76 s)
FPS = 985248 / 19656


def excerpt(image, start, frames, release_at=None):
    """A version 1 image of `frames` frames of `image` from frame `start`. Frame 0 is a keyframe of the register
    state at `start` (controls last, as the renderer writes them); later frames repeat the source's writes. From
    `release_at` on every voice gate is closed with release 0 and the SID is not written again."""
    header, offset, stream, nframes = digi_merge.read_image(image)
    parsed, _ = digi_merge.parse_stream(stream)
    if start + frames > len(parsed):
        raise ValueError(f"the stream has {len(parsed)} frames, the excerpt needs {start + frames}")
    regs = [0] * NREG
    for fr in parsed[:start + 1]:
        for rec in fr:
            if rec[0] != digi_merge.SAMPLER:
                regs[rec[0]] = rec[1]
    controls = [s * 25 + c for s in range(10) for c in (4, 11, 18)]
    key = [(i, regs[i]) for i in range(NREG) if i not in controls] + [(i, regs[i]) for i in controls]
    out = [key]
    for f in range(1, frames):
        fr = [r for r in parsed[start + f] if r[0] != digi_merge.SAMPLER]
        for rec in fr:
            regs[rec[0]] = rec[1]
        if release_at is not None and f >= release_at:
            fr = []
        out.append(fr)
    if release_at is not None:
        # release every voice at release_at: SR release nibble 0, gate off
        out[release_at] = [(s * 25 + 6 + 7 * v, regs[s * 25 + 6 + 7 * v] & 0xF0) for s in range(10) for v in range(3)] + \
                         [(s * 25 + 4 + 7 * v, regs[s * 25 + 4 + 7 * v] & 0xFE) for s in range(10) for v in range(3)]
    new = digi_merge.encode_stream(out)
    h = bytearray(header)
    h[8] = 1
    h[9:12] = frames.to_bytes(3, "little")
    h[15:18] = len(new).to_bytes(3, "little")
    h[24] = sum(new) & 255
    h[25:29] = zlib.crc32(new).to_bytes(4, "little")
    return bytes(h) + bytes(image[256:offset]) + new


def schedule(sched, total=TOTAL):
    """The test hits: sparse ones over the music, then the lab segment."""
    pans = [2, 13, 8, 5, 10, 7]
    notes = [57, 69, 81]
    for k in range(12):
        f = 150 + k * 130
        if k % 2:
            sched.add(f, "test_noise", vol=24 + 2 * (k % 4), pan=pans[k % 6], fade=8 if k % 4 == 3 else None)
        else:
            sched.add(f, "test_bell", vol=32 + (k % 3) * 4, pan=pans[k % 6], note=notes[(k // 2) % 3])
    for k, n in enumerate((57, 69, 81)):                      # pitch
        sched.add(LAB_START + 140 * k, "test_bell", vol=40, pan=8, note=n)
    for k, p in enumerate((0, 15, 8, 4, 12)):                 # pan
        sched.add(2400 + 60 * k, "test_noise", vol=40, pan=p)
    for k, v in enumerate((16, 32, 63)):                      # volume
        sched.add(2760 + 60 * k, "test_noise", vol=v, pan=8)
    sched.add(3000, "test_bell", vol=63, pan=8, fade=30)      # fade
    for n in (57, 61, 64, 69):                                # four voices at once
        sched.add(3150, "test_bell", vol=20, pan=8, note=n)
    # voice reuse on voice 0 without a stop between hits (see strip_stops): a looped hit, then one-shots of both widths
    sched.add(REUSE_AT, "test_tone", vol=40, pan=8, fade=40, voice=0)
    sched.add(REUSE_AT + 60, "test_noise", vol=40, pan=8, voice=0)
    sched.add(REUSE_AT + 120, "test_noise", vol=40, pan=8, voice=0)       # re-trigger after the one-shot finished
    sched.add(REUSE_AT + 180, "test_bell", vol=40, pan=8, voice=0)        # 16 bit after 8 bit
    sched.add(REUSE_AT + 300, "test_noise", vol=40, pan=8, voice=0)
    return sched


def strip_stops(doc, from_frame=REUSE_AT):
    """Remove the stop writes (control 0 and volume 0 on the hit's voice) at the end of every hit from `from_frame`
    on, so that the next start on the voice meets a finished one-shot or a looped voice still enabled."""
    last = max(h["frame"] for h in doc["hits"])                     # the last hit keeps its stop: nothing may sound at the wrap
    for h in doc["hits"]:
        if h["frame"] < from_frame or h["frame"] == last:
            continue
        key = str(h["end"])
        b = h["voice"] * 32
        ev = doc["events"].get(key, [])
        for i in range(len(ev) - 1):
            if ev[i] == [b, 0] and ev[i + 1] == [b + 1, 0]:
                del ev[i:i + 2]
                break
    return doc


class _Piece:
    def __init__(self, frames):
        self.blocks = [type("B", (), {"frames": frames})()]


def build_scene(scene, music, out, start=12000):
    out.mkdir(parents=True, exist_ok=True)
    sched = schedule(D.Schedule(D.TEST_SAMPLES))
    short = excerpt(Path(music).read_bytes(), start, TOTAL, release_at=LAB_AT)
    doc = strip_stops(D.emit_harness(out, "master.yaml", _Piece(TOTAL), [0], sched))
    merged = digi_merge.merge(short, doc["events"])
    (out / "music.reu").write_bytes(merged)
    manifest, bank = digi_bank.read(out)
    image = bytearray(Path(scene).read_bytes())
    if image[8] != 1 or image[29:33] != b"UPC1":
        raise ValueError("expected a UPC1 scene image with a version 1 header")
    base = int.from_bytes(image[12:15], "little")
    old_len = int.from_bytes(image[15:18], "little")
    gfx_off, gfx_len = int.from_bytes(image[18:21], "little"), int.from_bytes(image[21:24], "little")
    graphics = bytes(image[gfx_off:gfx_off + gfx_len])
    _, off, stream, _ = digi_merge.read_image(merged)
    img = bytearray(merged[:256])
    img[12:15] = base.to_bytes(3, "little")
    img[18:24] = gfx_off.to_bytes(3, "little") + gfx_len.to_bytes(3, "little")
    img[29:37] = b"UPC1" + zlib.crc32(bank, zlib.crc32(graphics)).to_bytes(4, "little")
    body = bytes(image[256:base])
    del old_len
    result = digi_bank.place(bytes(img) + body + stream, manifest, bank, base + len(stream))
    (out / "scene.reu").write_bytes(result)
    return doc


def build_full_scene(music, out, total=TOTAL):
    """Build a complete scene with art/upic_build.py around the excerpt (scene products, tables and seek record in
    OUT; the repository's art/out is not touched). Slow: it renders the fire video."""
    import os

    sys.path.insert(0, str(ROOT / "art"))
    import seek_table
    import upic_build
    import upic_scene

    upic_scene.OUT = out / "art"
    seek_table.region_starts = lambda out_dir=None: ([0], total)       # one song: the excerpt
    previous = os.environ.get("SIDNOEL_BUILD_DIR")
    os.environ["SIDNOEL_BUILD_DIR"] = str(out)                         # art/upic.py reads digi-bank.* here
    try:
        upic_build.build(Path(music), out / "scene.reu", tables_path=out / "scene_tables.s")
    finally:
        if previous is None:
            os.environ.pop("SIDNOEL_BUILD_DIR")
        else:
            os.environ["SIDNOEL_BUILD_DIR"] = previous


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scene", type=Path, help="existing UPC1 scene image to take the graphics from")
    ap.add_argument("--full-build", action="store_true", help="build the whole scene with art/upic_build.py instead")
    ap.add_argument("--music", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--start", type=int, default=12000)
    args = ap.parse_args(argv)
    if args.full_build:
        args.out.mkdir(parents=True, exist_ok=True)
        sched = schedule(D.Schedule(D.TEST_SAMPLES))
        doc = strip_stops(D.emit_harness(args.out, "master.yaml", _Piece(TOTAL), [0], sched))
        short = excerpt(args.music.read_bytes(), args.start, TOTAL, release_at=LAB_AT)
        (args.out / "music.reu").write_bytes(digi_merge.merge(short, doc["events"]))
        build_full_scene(args.out / "music.reu", args.out)
    else:
        if not args.scene:
            ap.error("--scene is required without --full-build")
        doc = build_scene(args.scene, args.music, args.out, args.start)
    print(json.dumps({"hits": len(doc["hits"]), "frames": doc["frames"], "lab_at": LAB_AT, "out": str(args.out / "scene.reu")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
