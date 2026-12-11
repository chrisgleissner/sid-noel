"""The uPic engine's memory map (docs/TECHNICAL.md, "Engine memory map"): every block of code that resident_init
or the loader copies out of the PRG must stay inside its own area and clear of the areas that other parts of the
engine, the KERNAL or the host use. Assembles native/upic/upic.s with 64tass and reads the label list.

Round 2 of the 1.0.2 picture copied the candle code to $0300-$03fd. That range holds the KERNAL vectors
($0314-$0319) and, from $0340, the telemetry block the host reads over REST (capture/upic_play.py TELEMETRY).
The engine wrote its state into the candle code and the host read candle code as telemetry, so the C64U probe
failed at startup. No other test copied that block or compared its range with the telemetry."""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "build/upic/scene_tables.s"

pytestmark = pytest.mark.skipif(not shutil.which("64tass") or not TABLES.exists(),
                                reason="needs 64tass and the scene tables (art/upic_build.py)")


def _symbols(path):
    out = {}
    for line in path.read_text().splitlines():
        m = re.match(r"(\w+)\s*=\s*\$([0-9a-fA-F]+)", line) or re.match(r"(\w+)\s*=\s*(\d+)$", line)
        if m:
            out[m.group(1)] = int(m.group(2), 16 if "$" in line else 10)
    return out


@pytest.fixture(scope="module")
def sym(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("memmap")
    subprocess.run(["64tass", "-D", "upic_test=0", "-D", "expected_id=0", "-D", "graphics_length=256",
                    "-D", "graphics_id=0", "-D", "stream_sum=0", "--cbm-prg", "--long-branch", "-q",
                    "-l", str(tmp / "scene.sym"), "-o", str(tmp / "scene.prg"), "upic.s"],
                   cwd=ROOT / "native/upic", check=True)
    return _symbols(tmp / "scene.sym")


def blocks(s):
    """Code copied out of the PRG: name -> (start, end exclusive, area start, area end exclusive)."""
    return {
        "resident": (s["resident_start"], s["resident_start"] + s["resident_size"], s["resident_start"], 0xFFFA),
        "renderer": (s["renderer"], s["renderer"] + s["renderer_size"], s["renderer"], s["draw_start"]),
        "snow draw A": (s["draw_start"], s["draw_start"] + s["draw_size"], s["draw_start"], s["ring"]),
        "song skip": (s["skip_start"], s["skip_start"] + s["skip_size"], s["ring"], s["ring"] + 0x200),
        "snow low": (s["low_start"], s["low_start"] + s["low_size"], s["low_start"], s["base_palette"]),
        "snow draw B": (s["drawb_start"], s["drawb_start"] + s["drawb_size"], s["wtimer"] + 2, s["low_start"]),
        "keys": (s["keys_start"], s["keys_start"] + s["keys_size"], 0x0100, 0x01C0),
        "sampler": (s["sampler_code"], s["sampler_code"] + s["sampler_size"], s["sampler_code"], s["skip_dir"]),
        "candle walk": (s["cand_zp"], s["cand_zp"] + s["candles_size"], s["cand_zp"], s["cd_busy"]),
    }


def reserved(s):
    """Areas no copied code may touch: name -> (start, end exclusive)."""
    return {
        "effects zero page": (0x0002, s["cand_zp"]),
        "candle draw flag": (s["cd_busy"], s["cd_busy"] + 1),
        "zp_a-zp_d, player pointers": (s["zp_a"], 0x0100),
        "stack": (0x01C0, 0x0200),
        "header copy": (s["res_header"], s["vars"]),
        "engine variables before the sampler code": (s["vars"], s["sampler_code"]),
        "engine variables after the sampler code": (s["skip_dir"], 0x0300),
        "KERNAL vectors and cassette buffer start": (0x0300, s["telemetry"]),
        "telemetry (host REST)": (s["telemetry"], s["pal_restore_status"] + 2),
        "snow save lists, flakes, LED bits": (s["save_lo"], s["cand_g"]),
        "effects variables": (s["cand_g"], s["wtimer"] + 2),
        "low block (palette, UCI buffers, tables)": (s["base_palette"], 0x1000),
        "picture": (0x1000, 0xD000),
        "I/O": (0xD000, 0xE000),
        "nybble table": (s["nyb"], s["nyb"] + 0x100),
        "CPU vectors": (0xFFFA, 0x10000),
    }


def test_telemetry_ends_at_the_top_of_page_3(sym):
    assert sym["telemetry"] == 0x0340
    assert sym["pal_restore_status"] + 2 == 0x0400


def test_every_block_stays_in_its_area(sym):
    for name, (start, end, lo, hi) in blocks(sym).items():
        assert lo <= start < end <= hi, f"{name} ${start:04x}-${end - 1:04x} outside ${lo:04x}-${hi - 1:04x}"


def test_no_block_overlaps_a_reserved_area(sym):
    for name, (start, end, _, _) in blocks(sym).items():
        for area, (lo, hi) in reserved(sym).items():
            assert end <= lo or start >= hi, f"{name} ${start:04x}-${end - 1:04x} overlaps {area} ${lo:04x}-${hi - 1:04x}"


def test_blocks_do_not_overlap_each_other(sym):
    spans = sorted((start, end, name) for name, (start, end, _, _) in blocks(sym).items())
    for (_, end, a), (start, _, b) in zip(spans, spans[1:]):
        assert end <= start, f"{a} overlaps {b}"


def test_effects_zero_page_ends_below_the_candle_walk(sym):
    """Every zero-page variable named in effects.s (one or more bytes) lies below cand_zp."""
    text = (ROOT / "native/upic/effects.s").read_text()
    zp = [int(v, 16) for v in re.findall(r"^\w+\s*=\s*\$([0-9a-f]{2})\b", text, re.M)]
    widths = {sym["fire_hdr"]: 8, sym["fx_t0"]: 2, sym["lf0"]: 4, sym["lx0"]: 4}
    assert max(a + widths.get(a, 1) for a in zp) <= sym["cand_zp"]
