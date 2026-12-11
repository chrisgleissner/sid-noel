"""The Ultimate Audio sampler in the native player (native/upic/resident.s sampler_record, sampler.s) on the 6502
in py65: the $FD stream record, sampler detection and silencing. Needs 64tass and build/upic/scene_tables.s."""
import re
import shutil
import subprocess
from pathlib import Path

import digi_merge as dm
import pytest

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "build/upic/scene_tables.s"
RETURN = 0x0003
SID_BASES = [0xD400, 0xD480, 0xD500, 0xD580, 0xD420, 0xD4A0, 0xD520, 0xD5A0, 0xD440, 0xD460]

pytestmark = pytest.mark.skipif(not shutil.which("64tass") or not TABLES.exists(),
                                reason="needs 64tass and the scene tables (art/upic_build.py)")


def symbols(path):
    out = {}
    for line in path.read_text().splitlines():
        m = re.match(r"(\w+)\s*=\s*\$([0-9a-fA-F]+)", line) or re.match(r"(\w+)\s*=\s*(\d+)$", line)
        if m:
            out[m.group(1)] = int(m.group(2), 16 if "$" in line else 10)
    return out


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """The assembled engine: (program bytes, symbols). Scratch copy of native/ so the build tree stays untouched."""
    tmp = tmp_path_factory.mktemp("native")
    shutil.copytree(ROOT / "native", tmp / "native")
    (tmp / "build/upic").mkdir(parents=True)
    shutil.copy(TABLES, tmp / "build/upic/scene_tables.s")
    prg = tmp / "scene.prg"
    subprocess.run(["64tass", "-D", "upic_test=0", "-D", "expected_id=0", "-D", "graphics_length=256", "-D", "graphics_id=0",
                    "-D", "stream_sum=0", "--cbm-prg", "--long-branch", "-q", "-l", str(tmp / "scene.sym"), "-o", str(prg), "upic.s"],
                   cwd=tmp / "native/upic", check=True)
    return prg.read_bytes(), symbols(tmp / "scene.sym")


class Machine:
    """Resident engine as the loader leaves it, a synthetic REU image, SIDs and a sampler window at $DF20-$DFFF."""

    def __init__(self, built, stream, base=0x100000, bus=None):
        from py65.devices.mpu6502 import MPU
        from py65.memory import ObservableMemory

        data, self.sym = built
        ram = bytearray(65536)
        ram[0x0801:0x0801 + len(data) - 2] = data[2:]
        sym = self.sym
        start, size, image = sym["resident_start"], sym["resident_size"] % 65536, sym["resident_image"]
        ram[start:start + size] = ram[image:image + size]
        self.nframes = len(dm.parse_stream(stream)[0])
        header = bytearray(256)
        header[:9] = b"SIDNOEL1\x02"
        for off, value in ((9, self.nframes), (12, base), (15, len(stream))):
            header[off:off + 3] = value.to_bytes(3, "little")
        self.reu = bytearray(base) + stream + bytes(512)
        self.reu[:256] = header
        ram[0x0200:0x0240] = header[:64]
        ram[sym["vars"]:sym["vars"] + 0xC0] = bytes(0xC0)
        ram[sym["sampler_code"]:sym["sampler_code"] + sym["sampler_size"]] = ram[sym["sampler_image"]:sym["sampler_image"] + sym["sampler_size"]]
        last_page = (base + len(stream) - 1) >> 8
        ram[sym["res_end_mid"]], ram[sym["res_end_bank"]] = last_page & 0xFF, last_page >> 8
        self.ram = ram
        self.mem = mem = ObservableMemory(subject=ram)
        self.sampler_log, self.sid_log, self.sampler_reads = [], [], []
        self.bus = bus or (lambda addr: 0)                      # what a read of an unmapped sampler address returns
        sid_index = {b + r: s * 25 + r for s, b in enumerate(SID_BASES) for r in range(25)}

        def reu_command(_, value):
            if value & 0x80 and value & 3 == 1:
                c64 = ram[0xDF02] | ram[0xDF03] << 8
                reu = ram[0xDF04] | ram[0xDF05] << 8 | ram[0xDF06] << 16
                n = (ram[0xDF07] | ram[0xDF08] << 8) or 65536
                ram[c64:c64 + n] = self.reu[reu:reu + n]
                reu += n
                ram[0xDF04], ram[0xDF05], ram[0xDF06] = reu & 0xFF, reu >> 8 & 0xFF, reu >> 16 & 0xFF

        mem.subscribe_to_write([0xDF01], reu_command)
        mem.subscribe_to_write(range(0xDF20, 0xE000), lambda a, v: self.sampler_log.append((a - 0xDF20, v)))
        mem.subscribe_to_write(range(0xD400, 0xD600), lambda a, v: self.sid_log.append((sid_index[a], v)) if a in sid_index else None)
        mem.subscribe_to_read(range(0xDF20, 0xE000), self._read)
        self.mpu = MPU(memory=mem)
        self.call(sym["restart_stream"])

    def _read(self, addr):
        self.sampler_reads.append(addr)
        return self.bus(addr)

    def call(self, addr):
        mpu = self.mpu
        mpu.memory[0x01FF], mpu.memory[0x01FE] = (RETURN - 1) >> 8, (RETURN - 1) & 0xFF
        mpu.sp, mpu.pc = 0xFD, addr
        start = mpu.processorCycles
        while mpu.pc != RETURN:
            mpu.step()
            assert mpu.processorCycles - start < 50_000_000, f"no return from ${addr:04x}: pc ${mpu.pc:04x}"
        return mpu.processorCycles - start

    def var(self, name, n=1):
        return int.from_bytes(self.ram[self.sym[name]:self.sym[name] + n], "little")

    def run_frames(self, n):
        """n calls of stream_frame, the way music_frame makes them; returns the cycles of each."""
        cycles = []
        for _ in range(n):
            self.mpu.y = self.var("cursor")
            cycles.append(self.call(self.sym["stream_frame"]))
            assert not self.mpu.p & 1, "stream_frame reported a bad stream"
            self.ram[self.sym["cursor"]] = self.mpu.y
        return cycles


def make_stream(frames):
    """frames: list of (sid writes, sampler writes)."""
    out = bytearray()
    for sid, sampler in frames:
        for i, v in sid:
            out += bytes((i, v))
        for off, v in sampler:
            out += bytes((0xFD, off, v))
        out.append(0xFF)
    out.append(0xFE)
    return bytes(out)


def frames_with_records(n=120):
    """SID writes and sampler hits whose records land on every offset of a 256-byte page over the stream."""
    frames = []
    for f in range(n):
        sid = [((f * 7 + k) % 250 if (f * 7 + k) % 25 != 24 else 0, (f + k) & 0x7F) for k in range(f % 5)]
        sampler = [((f * 13 + k * 32) % 0xE0, (f * 3 + k) & 0xFF) for k in range(f % 4)]
        frames.append((sid, sampler))
    return frames


def test_sampler_records_are_executed_in_order_when_the_sampler_is_present(built):
    frames = frames_with_records()
    m = Machine(built, make_stream(frames))
    m.ram[m.sym["sampler_ok"]] = 0x80
    m.run_frames(len(frames))
    assert m.sampler_log == [(o, v) for _, s in frames for o, v in s]
    assert m.sid_log == [w for s, _ in frames for w in s]
    assert m.var("sampler_n", 2) == len(m.sampler_log)


def test_sampler_records_are_skipped_when_the_sampler_is_absent(built):
    frames = frames_with_records()
    m = Machine(built, make_stream(frames))
    m.run_frames(len(frames))
    assert m.sampler_log == [] and m.var("sampler_n", 2) == 0
    assert m.sid_log == [w for s, _ in frames for w in s]            # the music plays unchanged


def test_records_straddling_page_boundaries(built):
    # every alignment of a record against the 256-byte page edge: pad the stream with empty frames
    for pad in range(0, 6):
        frames = [([], [])] * (250 + pad) + [([(0, 1)], [(0x41, 7), (0x2F, 200)])] + [([], [])] * 300
        stream = make_stream(frames)
        m = Machine(built, stream)
        m.ram[m.sym["sampler_ok"]] = 0x80
        m.run_frames(len(frames))
        assert m.sampler_log == [(0x41, 7), (0x2F, 200)] and m.sid_log == [(0, 1)], pad


def test_a_record_at_the_very_end_of_the_stream(built):
    frames = [([], [])] * 3 + [([], [(0, 0), (1, 0)])]
    m = Machine(built, make_stream(frames))
    m.ram[m.sym["sampler_ok"]] = 0x80
    m.run_frames(4)
    assert m.sampler_log == [(0, 0), (1, 0)]
    m.run_frames(2)                                                  # the wrap: frame 0 again
    assert m.var("wraps", 2) == 1


def test_a_frame_with_many_records_stays_within_the_write_budget(built):
    cycles = {}
    for present in (True, False):
        frames = [([(0, 1)], [(o, 5) for o in range(0, 19)])] * 40       # one hit: 19 register writes
        m = Machine(built, make_stream(frames))
        m.ram[m.sym["sampler_ok"]] = 0x80 if present else 0
        cycles[present] = max(m.run_frames(40))
    assert cycles[True] > cycles[False]
    print("worst frame: stream_frame CPU cycles with a 19-write hit", cycles)
    # at 64 MHz one microsecond is 64 CPU cycles: the hit adds well under 100 us to the music part of the IRQ
    assert (cycles[True] - cycles[False]) / 64 < 100 and cycles[True] / 64 < 100


def run_detect(built, bus):
    m = Machine(built, make_stream([([], [])]), bus=bus)
    m.ram[m.sym["sampler_ok"]] = 0x55                                 # must be overwritten
    m.call(m.sym["detect_sampler"])
    return m


def mapped(addr):
    return 0x10 if addr & 1 else 0x00


def test_detection_finds_the_mapped_sampler_and_silences_the_voices(built):
    m = run_detect(built, mapped)
    assert m.var("sampler_ok") == 0x80
    assert m.sampler_log == [(32 * v + r, 0) for v in range(7) for r in (0, 1)] + [(0x1F, 0xFF)]   # then clear the IRQs
    assert len([a for a in m.sampler_reads if a == 0xDF21]) == 256 and len([a for a in m.sampler_reads if a == 0xDF23]) == 256


def test_detection_rejects_open_bus(built):
    flaky = iter(range(10 ** 6))
    # open bus that reads $10 now and then, and one that is constant $10 or $00
    for bus in (lambda a: 0x10 if next(flaky) % 1500 == 0 else 0x8D,
                lambda a: 0x10,                     # a screen that makes the VIC fetch $10: the even reads give it away
                lambda a: 0x00,
                lambda a: 0x85):
        m = run_detect(built, bus)
        assert m.var("sampler_ok") == 0 and m.sampler_log == []


def test_detection_needs_every_one_of_256_reads(built):
    counter = {"n": 0}

    def bus(addr):                                   # all correct except one odd read among the 512
        if addr in (0xDF21, 0xDF23):
            counter["n"] += 1
            if counter["n"] == 500:
                return 0x11
        return mapped(addr)
    assert run_detect(built, bus).var("sampler_ok") == 0
    assert run_detect(built, lambda a: 0x10 if a & 1 else (0x04 if a == 0xDF22 else 0)).var("sampler_ok") == 0   # IRQ pending


def test_off_does_nothing_without_a_sampler_and_silences_everything_with_one(built):
    m = Machine(built, make_stream([([], [])]))
    m.call(m.sym["sampler_off"])
    assert m.sampler_log == []
    m.ram[m.sym["sampler_ok"]] = 0x80
    m.call(m.sym["sampler_off"])
    assert m.sampler_log == [(32 * v + r, 0) for v in range(7) for r in (0, 1)] + [(0x1F, 0xFF)]   # then clear the IRQs


@pytest.mark.parametrize("version, accepted", [(1, True), (2, True), (0, False), (3, False)])
def test_the_loader_accepts_stream_versions_1_and_2_only(built, version, accepted):
    """Regression: the loader compared the version byte with 1, so the first version 2 image was rejected as
    "INVALID OR WRONG SIDNOEL.REU" on hardware."""
    m = Machine(built, make_stream([([], [])]))
    m.reu[8] = version
    m.call(m.sym["read_header"])
    assert bool(m.mpu.p & 2) is accepted                          # Z set: the header is a SID Noel image
    m.reu[0] ^= 1                                                 # a wrong magic is refused for every version
    m.call(m.sym["read_header"])
    assert not m.mpu.p & 2


def test_effects_init_leaves_the_sampler_variables_and_code_alone(built):
    """Regression: the sampler variables and code first sat at $0293-$02d5, inside the effects telemetry that
    effects_init clears ($0280-$029f). On hardware detection then never found the sampler (sampler_ok read 0)
    and the first ten bytes of detect_sampler were zero."""
    m = Machine(built, make_stream([([], [])]))
    sym = m.sym
    m.ram[sym["sampler_ok"]] = 0x80
    m.ram[sym["sampler_n"]:sym["sampler_n"] + 2] = b"\x34\x12"
    code = bytes(m.ram[sym["sampler_code"]:sym["sampler_code"] + sym["sampler_size"]])
    assert code == bytes(m.ram[sym["sampler_image"]:sym["sampler_image"] + sym["sampler_size"]])
    m.call(sym["effects_init"])
    assert m.ram[sym["sampler_ok"]] == 0x80 and m.var("sampler_n", 2) == 0x1234
    assert bytes(m.ram[sym["sampler_code"]:sym["sampler_code"] + sym["sampler_size"]]) == code


def test_the_sampler_variables_do_not_overlap_other_variable_users(built):
    sym = built[1]
    used = {range(0x0280, 0x02a0): "effects telemetry", range(sym["vars"], sym["vars"] + 0x50): "engine variables"}
    mine = [sym["sampler_ok"], sym["sampler_n"], sym["sampler_n"] + 1, sym["sampler_code"], sym["sampler_code"] + sym["sampler_size"] - 1]
    for address in mine:
        for area, name in used.items():
            assert address not in area, f"{address:#06x} is in the {name}"
    assert sym["sampler_code"] + sym["sampler_size"] <= sym["skip_dir"]
