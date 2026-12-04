"""The window snow: the 6502 routine in native/upic/effects.s against the reference model art/snow_model.py."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art"))
import snow_model as m  # noqa: E402

EFFECTS = ROOT / "native/upic/effects.s"
TABLES = ROOT / "build/upic/scene_tables.s"


def test_quarter_table_in_the_engine_matches_the_model():
    src = EFFECTS.read_text()
    block = src[src.index("quarter_sine:"):].split("\n")[1:5]
    values = [int(v) for line in block if ".byte" in line for v in line.split(".byte")[1].split(";")[0].split(",")]
    assert values == m.quarter_sine()
    t = [m.signed(v) for v in m.sine_table()]
    assert t[0] == 0 and t[64] == 12 and t[128] == 0 and t[192] == -12
    assert all(t[i] == -t[(i + 128) % 256] for i in range(256))


def test_model_keeps_flakes_in_the_window_and_the_wind_gentle():
    s = m.Snow()
    wind, xs, ys = [], [], []
    for _ in range(50 * 60):
        drawn = s.step()
        assert all(0 <= x < m.WIN_W and 0 <= y < m.WIN_H for x, y, _ in drawn)
        wind.append(m.signed(s.wind >> 8))
        xs.append(list(s.x))
        ys.append(list(s.y))
    wind = np.array(wind)
    assert wind.min() >= -10 and wind.max() <= 21 and np.ptp(wind) > 8      # varies, never stormy
    d = np.diff(np.array(xs) / 256, axis=0)[:, 52:]                       # near layer
    moved = (np.diff(np.array(ys), axis=0)[:, 52:] > 0) & (np.abs(d) < 30)  # no respawn, no wrap
    assert np.abs(d[moved]).max() < 0.75                                  # px per frame
    assert len({round(v, 3) for v in d[100]}) > 6                         # flakes move differently


def test_model_respawns_and_wraps():
    s = m.Snow()
    s.wind = 0x1500                     # strong drift to the right for a while
    s.wind_t = 0x15
    seen_wrap = seen_spawn = False
    for _ in range(2000):
        before = list(s.x), list(s.y)
        s.step()
        seen_wrap |= any(b >> 8 > 50 and a >> 8 < 10 for b, a in zip(before[0], s.x))
        seen_spawn |= any(a >> 8 == 0 and b >> 8 > 100 for b, a in zip(before[1], s.y))
    assert seen_wrap and seen_spawn


def _symbols(path):
    out = {}
    for line in path.read_text().splitlines():
        mm = re.match(r"(\w+)\s*=\s*\$([0-9a-fA-F]+)", line)
        if mm:
            out[mm.group(1)] = int(mm.group(2), 16)
        mm = re.match(r"(\w+)\s*=\s*(\d+)$", line)
        if mm:
            out[mm.group(1)] = int(mm.group(2))
    return out


@pytest.mark.skipif(not shutil.which("64tass") or not TABLES.exists(),
                    reason="needs 64tass and build/upic/scene_tables.s (art/upic_build.py)")
def test_engine_snow_matches_the_model_frame_by_frame(tmp_path):
    mpu_mod = pytest.importorskip("py65.devices.mpu6502")
    prg = tmp_path / "scene.prg"
    subprocess.run(["64tass", "-D", "upic_test=0", "-D", "expected_id=0", "-D", "graphics_length=256",
                    "-D", "graphics_id=0", "-D", "stream_sum=0", "--cbm-prg", "--long-branch", "-q",
                    "-l", str(tmp_path / "scene.sym"), "-o", str(prg), "upic.s"],
                   cwd=ROOT / "native/upic", check=True)
    sym = _symbols(tmp_path / "scene.sym")
    data = prg.read_bytes()
    mem = bytearray(65536)
    mem[0x0801:0x0801 + len(data) - 2] = data[2:]
    img = sym["resident_image"]
    mem[sym["resident_start"]:sym["resident_start"] + sym["resident_size"]] = mem[img:img + sym["resident_size"]]
    still = np.load(ROOT / "art/out/upic/scene.indices.npy")
    for x in range(256, 384, 2):
        page = 0x90 + (x - 256) // 2
        mem[page * 256:page * 256 + 256] = (still[:, x] | (still[:, x + 1] << 4)).astype(np.uint8).tobytes()
    mpu = mpu_mod.MPU(memory=mem)

    def call(addr):
        mpu.sp = 0xFF
        mpu.memory[0x01FF], mpu.memory[0x01FE] = 0xFF, 0xEF         # return to $FFF0
        mpu.sp = 0xFD
        mpu.pc = addr
        start = mpu.processorCycles
        while mpu.pc != 0xFFF0:
            mpu.step()
        return mpu.processorCycles - start

    def picture():
        pic = still.copy()
        for x in range(256, 384, 2):
            col = np.frombuffer(bytes(mpu.memory[(0x90 + (x - 256) // 2) * 256:][:256]), np.uint8)
            pic[:, x], pic[:, x + 1] = col & 15, col >> 4
        return pic

    call(sym["effects_init"])
    model = m.Snow()
    n = m.FLAKES

    def arr(name):
        return list(mpu.memory[sym[name]:sym[name] + n])

    assert [lo | hi << 8 for lo, hi in zip(arr("fxl"), arr("fxh"))] == model.x
    cycles = []
    for frame in range(400):
        cycles.append(call(sym["snow"]))
        drawn = model.step()
        assert [lo | hi << 8 for lo, hi in zip(arr("fxl"), arr("fxh"))] == model.x, frame
        assert [lo | hi << 8 for lo, hi in zip(arr("fyl"), arr("fyh"))] == model.y, frame
        assert arr("fph") == model.ph, frame
        assert mpu.memory[sym["wind"]] | mpu.memory[sym["wind"] + 1] << 8 == model.wind, frame
        assert (picture() == m.draw(still, drawn)).all(), frame
    # The previous routine (72 flakes, one global wind) took up to 36,950 cycles per frame on this harness and
    # was never skipped in the 4.5-hour master capture. The new one must not cost more.
    assert max(cycles) <= 36950, max(cycles)
