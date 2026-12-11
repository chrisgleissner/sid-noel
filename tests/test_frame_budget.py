"""REU work per frame (native/upic/effects.s frame_work) against the 1.0.2 master.

The frame work in the vertical blank copies one fire frame (the same columns in every frame), at most one candle
image (cd_draw) and the palette rows, and moves the snow (CPU only; tests/test_snow_model.py bounds its cycles).
The REU copies cost about one system-clock cycle per byte, so their sum is the part of the frame time that the
picture data decides.

Telemetry note: `work_peak` also contains the wait for the palette reply from the UCI. When a reply does not come
(`pal_missed`), the wait ends at the deadline, raster line $0c, about 2,690-2,700 cycles after the work started.
The 92-minute 1.0.2 master shows work_peak 2,699 with 22 missed replies and effects_peak 2,365; the round-3
probe shows 2,693 with 1 missed reply and effects_peak 2,144. The frame work itself is `effects_peak`."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "art/out/upic/scene.json"
TABLES = ROOT / "build/upic/scene_tables.s"
MASTER_BYTES = 4620 + 3 * 76 + 15            # 1.0.2 master: fire columns, three 4 x 19 candles, one palette row
PALETTE_BYTES = 2 * 12                       # palette_compose: fire row and room row


def candle_bytes(meta):
    x0, y0, x1, y1 = meta["candle_rects"][0]
    return (x1 - x0) // 2 * (y1 - y0)


def test_reu_bytes_per_frame_stay_below_the_master():
    meta = json.loads(META.read_text())
    worst = meta["fire_bytes_per_frame"] + candle_bytes(meta) + PALETTE_BYTES      # one candle per frame
    assert meta["fire_bytes_per_frame"] <= 4037                                     # trim_fire_columns
    assert worst <= MASTER_BYTES - 500, worst


def _symbols(path):
    out = {}
    for line in path.read_text().splitlines():
        m = re.match(r"(\w+)\s*=\s*\$([0-9a-fA-F]+)", line) or re.match(r"(\w+)\s*=\s*(\d+)$", line)
        if m:
            out[m.group(1)] = int(m.group(2), 16 if "$" in line else 10)
    return out


@pytest.mark.skipif(not shutil.which("64tass") or not TABLES.exists(), reason="needs 64tass and the scene tables")
def test_candles_copy_at_most_one_image_per_frame(tmp_path):
    """The candle walk and cd_draw in py65 over 6,000 frames: at most one candle's columns per frame, and every
    image the walk chooses is on screen at most four frames later (at the start all three wait their turn)."""
    from py65.devices.mpu6502 import MPU
    from py65.memory import ObservableMemory

    subprocess.run(["64tass", "-D", "upic_test=0", "-D", "expected_id=0", "-D", "graphics_length=256",
                    "-D", "graphics_id=0", "-D", "stream_sum=0", "--cbm-prg", "--long-branch", "-q",
                    "-l", str(tmp_path / "scene.sym"), "-o", str(tmp_path / "scene.prg"), "upic.s"],
                   cwd=ROOT / "native/upic", check=True)
    s = _symbols(tmp_path / "scene.sym")
    data = (tmp_path / "scene.prg").read_bytes()
    ram = bytearray(65536)
    ram[0x0801:0x0801 + len(data) - 2] = data[2:]
    for name in ("resident", "candles"):
        a, n, i = s[name + "_start"], s[name + "_size"], s[name + "_image"]
        ram[a:a + n] = ram[i:i + n]
    ram[s["lx0"]:s["lx0"] + 4] = bytes([0x12, 0x34, 0x56, 0x78])
    for k in range(3):
        ram[s["cand_sway"] + k], ram[s["cand_h"] + k], ram[s["cand_g"] + k], ram[s["cand_last"] + k] = 3, 1, 0, 0
    starts = [0]
    mem = ObservableMemory(subject=ram)
    mem.subscribe_to_write([0xDF01], lambda a, v: starts.__setitem__(0, starts[0] + 1))
    cpu = MPU(memory=mem)
    lag, worst = [0, 0, 0], 0
    for _ in range(6000):
        starts[0] = 0
        cpu.stPush(0x00)
        cpu.stPush(0x02)                                  # rts lands on $0003
        cpu.pc = s["candles"]
        while cpu.pc != 0x0003:
            cpu.step()
        assert starts[0] <= s["candle_cols"]
        for k in range(3):
            want = ram[s["cand_h"] + k] * 8 + ram[s["cand_sway"] + k] + 32 * k
            lag[k] = lag[k] + 1 if ram[s["cand_last"] + k] != want else 0
            worst = max(worst, lag[k])
    print("longest wait", worst)
    assert worst <= 4
