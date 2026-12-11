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


MOOD = bytes([8] * (m.CYCLE_FRAMES // 1024 + 1))


def test_weather_eases_towards_targets_far_away():
    assert m.Snow.ease(100 << 8, 235) > 100 << 8                           # a 9-bit difference
    assert m.Snow.ease(235 << 8, 64) < 235 << 8
    assert m.Snow.ease(0xF900, 15, signed_values=True) == 0xF916           # breeze -7 towards +15
    assert m.Snow.ease(15 << 8, 0xF9, signed_values=True) == 0x0EEA        # and back
    v = 64 << 8
    for _ in range(2000):
        v = m.Snow.ease(v, 235)
    assert v >> 8 in (234, 235)


def test_tables_for_the_low_block():
    t = [m.signed(v) for v in m.sine_table()]
    assert t[0] == 0 and t[64] == 12 and t[128] == 0 and t[192] == -12
    assert all(t[i] == -t[(i + 128) % 256] for i in range(256))
    tables = m.low_tables(MOOD)
    ends = sorted((o, o + len(v)) for o, v in tables.items())
    assert all(e <= o for (_, e), (o, _) in zip(ends, ends[1:])) and ends[-1][1] <= 0x380                     # $0f80: the fire's burn table


def test_model_keeps_flakes_in_the_window_and_the_wind_gentle():
    s = m.Snow(MOOD)
    wind, xs, ys = [], [], []
    for _ in range(50 * 60):
        drawn = s.step()
        assert all(0 <= x <= m.WIN_W and -1 <= y <= m.WIN_H for x, y, _, _ in drawn)
        wind.append(m.signed(s.wind >> 8))
        xs.append(list(s.x))
        ys.append(list(s.y))
    wind = np.array(wind)
    assert wind.min() >= -22 and wind.max() <= 30 and np.ptp(wind) > 8      # varies, never stormy
    near = m.LAYER_FIRST[3]
    d = np.diff(np.array(xs) / 256, axis=0)[:, near:]
    moved = (np.diff(np.array(ys), axis=0)[:, near:] > 0) & (np.abs(d) < 30)  # no respawn, no wrap
    assert np.abs(d[moved]).max() < 1.0                                   # px per frame
    assert len({round(v, 3) for v in d[100]}) > 6                         # flakes move differently


def test_model_respawns_and_wraps():
    s = m.Snow(MOOD)
    s.wind = 0x1500                     # strong drift to the right for a while
    s.wind_t = 0x15
    seen_wrap = seen_spawn = False
    for _ in range(2000):
        before = list(s.x), list(s.y)
        s.step()
        seen_wrap |= any(b >> 8 > 50 and a >> 8 < 10 for b, a in zip(before[0], s.x))
        seen_spawn |= any(a >> 8 == 0 and b >> 8 > 100 for b, a in zip(before[1], s.y))
    assert seen_wrap and seen_spawn


def test_weather_changes_slowly_and_follows_the_music_a_little():
    s = m.Snow(MOOD)
    d = []
    for f in range(50 * 60 * 20):
        s.step()
        if f % 50 == 0:
            d.append(s.den >> 8)
    assert np.abs(np.diff(d)).max() <= 2                                   # at most 2 ranks per second
    assert np.ptp(d) > 30                                                  # but it does change
    quiet, full = m.Snow(bytes([0] * len(MOOD))), m.Snow(bytes([15] * len(MOOD)))     # same chance, different music
    for s in (quiet, full):
        s.weather_timer = 1
        s.step()
    assert full.den_t - quiet.den_t == 60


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


WEATHER = {                                       # state set in both after init: RAM name -> (model attr, value)
    "default": {},
    "heavy_gusty": {"den": 235 << 8, "den_t": 235, "gu": 30 << 8, "gu_t": 30, "wtimer": 40},
    "calm_light": {"den": 90 << 8, "den_t": 90, "gu": 8 << 8, "gu_t": 8, "wtimer": 300},
    "big_change": {"den": 70 << 8, "den_t": 235, "wb": 0xF900, "wb_t": 15, "gu": 30 << 8, "gu_t": 6,
                   "wtimer": 2000},
}
MODEL_ATTR = {"den": "den", "den_t": "den_t", "gu": "gu", "gu_t": "gu_t", "wb": "wb", "wb_t": "wb_t",
              "wtimer": "weather_timer"}
WIDE = {"den", "gu", "wb", "wtimer"}


def _engine(tmp_path):
    """The assembled scene in py65 with the snow code and tables in place: (mpu, sym, call, picture, still, mood)."""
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
    for block in ("low", "draw", "drawb"):
        start, size = sym[block + "_start"], sym[block + "_size"]
        mem[start:start + size] = mem[sym[block + "_image"]:][:size]
    mood = (ROOT / "art/out/upic/snow-mood.bin").read_bytes()
    for offset, table in m.low_tables(mood).items():
        mem[0x0C00 + offset:0x0C00 + offset + len(table)] = table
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
            assert mpu.processorCycles - start < 50_000_000, f"no return from ${addr:04x}: pc ${mpu.pc:04x}"
        return mpu.processorCycles - start

    def picture():
        pic = still.copy()
        for x in range(256, 384, 2):
            col = np.frombuffer(bytes(mpu.memory[(0x90 + (x - 256) // 2) * 256:][:256]), np.uint8)
            pic[:, x], pic[:, x + 1] = col & 15, col >> 4
        return pic

    return mpu, sym, call, picture, still, mood


@pytest.mark.skipif(not shutil.which("64tass") or not TABLES.exists(),
                    reason="needs 64tass and build/upic/scene_tables.s (art/upic_build.py)")
@pytest.mark.parametrize("weather", WEATHER)
def test_engine_snow_matches_the_model_frame_by_frame(tmp_path, weather):
    mpu, sym, call, picture, still, mood = _engine(tmp_path)
    call(sym["effects_init"])
    model = m.Snow(mood, frames_left=60000)
    n = m.FLAKES
    for name, value in WEATHER[weather].items():
        setattr(model, MODEL_ATTR[name], value)
        mpu.memory[sym[name]] = value & 0xFF
        if name in WIDE:
            mpu.memory[sym[name] + 1] = value >> 8

    def arr(name):
        return list(mpu.memory[sym[name]:sym[name] + n])

    assert [lo | hi << 8 for lo, hi in zip(arr("fxl"), arr("fxh"))] == model.x
    cycles = []
    fl = sym["vars"] + 4
    for frame in range(400):
        nxt = model.frames_left - 1 if model.frames_left > 1 else m.CYCLE_FRAMES
        mpu.memory[fl:fl + 3] = nxt.to_bytes(3, "little")
        cycles.append(call(sym["snow"]))
        drawn = model.step()
        assert [lo | hi << 8 for lo, hi in zip(arr("fxl"), arr("fxh"))] == model.x, frame
        assert [lo | hi << 8 for lo, hi in zip(arr("fyl"), arr("fyh"))] == model.y, frame
        assert arr("fph") == model.ph, frame
        assert mpu.memory[sym["wind"]] | mpu.memory[sym["wind"] + 1] << 8 == model.wind, frame
        for name in ("den", "wb", "gu"):
            assert mpu.memory[sym[name]] | mpu.memory[sym[name] + 1] << 8 == getattr(model, name), (name, frame)
        assert (picture() == m.draw(still, drawn)).all(), frame
    # The picture and the music run in the raster interrupt, which the snow never masks, and the snow stops
    # at the deadline line before each layer (test_engine_snow_stops_at_the_deadline), so a slow frame can
    # only leave distant flakes out for that frame. The first routine (72 flakes) peaked at 36,950 cycles on
    # this harness, with frame work up to 2,461 of the 2,770 PHI2 cycles of the blank in the 4.5-hour master.
    # This routine, on the 60 s hardware probe of 2026-12-04 in typical weather (about 24,000 cycles here),
    # peaked at 2,276. The densest, gustiest weather costs about 10,000 cycles more than that, which fits the
    # remaining 494 PHI2 cycles at 64 MHz with room to spare; snow_skipped counts any frame that does not.
    cycles = cycles[10:]                    # forced weather makes every parked flake join in the first frames
    print(weather, "cycles max", max(cycles), "mean", sum(cycles) // len(cycles))
    assert max(cycles) <= 40000, max(cycles)


def test_capture_check_accepts_every_snow_pixel_and_nothing_else():
    sys.path.insert(0, str(ROOT / "capture"))
    import upic_check
    still = np.load(ROOT / "art/out/upic/scene.indices.npy")
    win = (slice(m.WIN_Y0, m.WIN_Y0 + m.WIN_H), slice(m.WIN_X0, m.WIN_X0 + m.WIN_W))
    s = m.Snow(MOOD)
    s.den, s.den_t, s.gu, s.gu_t = 230 << 8, 230, 30 << 8, 30
    for _ in range(300):
        pic = m.draw(still, s.step())
        assert upic_check.window_ok(pic[win], still[win]).all()
    bad = still.copy()
    bad[win][still[win] == 14] = 7                                          # a fire colour in the sky
    assert not upic_check.window_ok(bad[win], still[win]).all()


@pytest.mark.skipif(not shutil.which("64tass") or not TABLES.exists(), reason="needs 64tass and build/upic/scene_tables.s")
@pytest.mark.parametrize("variant", [0, 1])
def test_both_engine_variants_assemble(tmp_path, variant):
    subprocess.run(["64tass", "-D", f"upic_test={variant}", "-D", "expected_id=0", "-D", "graphics_length=256",
                    "-D", "graphics_id=0", "-D", "stream_sum=0", "--cbm-prg", "--long-branch", "-q",
                    "-o", str(tmp_path / "t.prg"), "upic.s"], cwd=ROOT / "native/upic", check=True)


def test_distant_flakes_land_behind_the_firs():
    s = m.Snow(MOOD)
    s.den, s.den_t = 230 << 8, 230
    lowest = {}
    for _ in range(3000):
        for i in range(m.FLAKES):
            if s.y[i] >> 8 < m.WIN_H:
                lay = m.layer_of(i)
                lowest[lay] = max(lowest.get(lay, 0), s.y[i] >> 8)
        s.step()
    assert lowest[0] < 116 and lowest[1] < 122        # among the trees, never below the trunks (row 122)
    assert 138 <= lowest[2] <= 144 and lowest[3] >= 140


@pytest.mark.skipif(not shutil.which("64tass") or not TABLES.exists(), reason="needs 64tass and build/upic/scene_tables.s")
def test_engine_snow_stops_at_the_deadline(tmp_path):
    mpu, sym, call, picture, still, _ = _engine(tmp_path)
    call(sym["effects_init"])
    for _ in range(5):
        call(sym["snow"])
    assert (picture() != still).any()
    y = bytes(mpu.memory[sym["fyh"]:sym["fyh"] + m.FLAKES])
    mpu.memory[0xD011], mpu.memory[0xD012] = 0x1B, 0x20                    # raster line $20: past the deadline
    cycles = call(sym["snow"])
    assert mpu.memory[sym["snow_skipped"]] == 1
    assert bytes(mpu.memory[sym["fyh"]:sym["fyh"] + m.FLAKES]) == y        # no flake moved
    assert (picture() == still).all() and cycles < 6000                    # restored, nothing drawn
