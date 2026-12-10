"""The song skip on the 6502 (native/upic/keys.s, skip.s) in py65, with an emulated REU, SIDs and keyboard,
against the decoded stream of the scene image. Needs 64tass and the scene build (art/upic_build.py)."""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCENE = ROOT / "build/upic/scene.reu"
TABLES = ROOT / "build/upic/scene_tables.s"
SID_BASES = [0xD400, 0xD480, 0xD500, 0xD580, 0xD420, 0xD4A0, 0xD520, 0xD5A0, 0xD440, 0xD460]
VOLUME = {s * 25 + 24 for s in range(10)}
RETURN = 0x0003                               # call() returns when the PC gets here (zero page, never code)
KEYS = {"space": (7, 4), "f7": (0, 3), "crsr": (0, 2), "f1": (0, 4), "left_arrow": (7, 1),
        "lshift": (1, 7), "rshift": (6, 4)}

pytestmark = pytest.mark.skipif(not shutil.which("64tass") or not SCENE.exists() or not TABLES.exists()
                                or "seek_frames_left" not in TABLES.read_text(),
                                reason="needs 64tass and the scene build with seek records (art/upic_build.py)")


def _symbols(path):
    out = {}
    for line in path.read_text().splitlines():
        m = re.match(r"(\w+)\s*=\s*\$([0-9a-fA-F]+)", line) or re.match(r"(\w+)\s*=\s*(\d+)$", line)
        if m:
            out[m.group(1)] = int(m.group(2), 16 if "$" in line else 10)
    return out


class Machine:
    """Resident engine, keys and REU-stored skip code as the loader leaves them; music started."""

    def __init__(self, tmp_path):
        from py65.devices.mpu6502 import MPU
        from py65.memory import ObservableMemory

        prg = tmp_path / "scene.prg"
        subprocess.run(["64tass", "-D", "upic_test=0", "-D", "expected_id=0", "-D", "graphics_length=256",
                        "-D", "graphics_id=0", "-D", "stream_sum=0", "--cbm-prg", "--long-branch", "-q",
                        "-l", str(tmp_path / "scene.sym"), "-o", str(prg), "upic.s"],
                       cwd=ROOT / "native/upic", check=True)
        self.sym = sym = _symbols(tmp_path / "scene.sym")
        data = prg.read_bytes()
        ram = bytearray(65536)
        ram[0x0801:0x0801 + len(data) - 2] = data[2:]
        self.reu = bytearray(SCENE.read_bytes())
        for name in ("resident", "keys"):
            start, size, image = sym[name + "_start"], sym[name + "_size"], sym[name + "_image"]
            ram[start:start + size] = ram[image:image + size]
        stash = sym["skip_stash_bank"] << 16 | sym["skip_stash_mid"] << 8
        self.reu[stash:stash + sym["skip_size"]] = ram[sym["skip_image"]:sym["skip_image"] + sym["skip_size"]]
        ram[0x0200:0x0240] = self.reu[:64]                                       # res_header
        length = int.from_bytes(self.reu[15:18], "little")
        self.base = int.from_bytes(self.reu[12:15], "little")
        last_page = (self.base + length - 1) >> 8
        ram[sym["vars"]:sym["vars"] + 0xC0] = bytes(0xC0)
        n = sym["sampler_size"]                                                  # resident_init copies the sampler code
        ram[sym["sampler_code"]:sym["sampler_code"] + n] = ram[sym["sampler_image"]:sym["sampler_image"] + n]
        ram[sym["res_end_mid"]], ram[sym["res_end_bank"]] = last_page & 0xFF, last_page >> 8
        self.ram = ram
        self.mem = mem = ObservableMemory(subject=ram)
        self.sid = bytearray(250)
        self.sid_log = []
        self.pressed, self.joy1, self.joy2, self.columns = set(), 0, 0, 0xFF
        sid_index = {b + r: s * 25 + r for s, b in enumerate(SID_BASES) for r in range(25)}

        def sid_write(addr, value):
            if addr in sid_index:
                self.sid[sid_index[addr]] = value
                self.sid_log.append((sid_index[addr], value))

        def reu_command(_, value):
            if value & 0x80:
                c64 = ram[0xDF02] | ram[0xDF03] << 8
                reu = ram[0xDF04] | ram[0xDF05] << 8 | ram[0xDF06] << 16
                n = (ram[0xDF07] | ram[0xDF08] << 8) or 65536
                if value & 3 == 1:
                    ram[c64:c64 + n] = self.reu[reu:reu + n]
                elif value & 3 == 0:
                    self.reu[reu:reu + n] = ram[c64:c64 + n]
                reu += n
                ram[0xDF04], ram[0xDF05], ram[0xDF06] = reu & 0xFF, reu >> 8 & 0xFF, reu >> 16 & 0xFF

        def port_a_write(_, value):
            self.columns = value

        mem.subscribe_to_write(range(0xD400, 0xD600), sid_write)
        mem.subscribe_to_write([0xDF01], reu_command)
        mem.subscribe_to_write([0xDC00], port_a_write)
        mem.subscribe_to_read([0xDC00], lambda _: self.columns & ~self.joy2 & 0xFF)
        mem.subscribe_to_read([0xDC01], lambda _: self._rows())
        self.mpu = MPU(memory=mem)
        self.call(sym["restart_stream"])

    def _rows(self):
        driven = self.columns & ~self.joy2
        rows = 0xFF & ~self.joy1
        for col, row in (KEYS[k] for k in self.pressed):
            if not driven >> col & 1:
                rows &= ~(1 << row)
        return rows

    def call(self, addr):
        mpu = self.mpu
        mpu.memory[0x01FF], mpu.memory[0x01FE] = (RETURN - 1) >> 8, (RETURN - 1) & 0xFF
        mpu.sp, mpu.pc = 0xFD, addr
        start = mpu.processorCycles
        while mpu.pc != RETURN:
            mpu.step()
            assert mpu.processorCycles - start < 50_000_000, f"no return from ${addr:04x}: pc ${mpu.pc:04x}"
        return mpu.processorCycles - start

    def word(self, name, n=2):
        return int.from_bytes(self.ram[self.sym[name]:self.sym[name] + n], "little")

    def irq_target(self):
        return self.word("music_call") >> 8 | self.ram[self.sym["music_call"] + 2] << 8

    def frame(self):
        """One video frame: the IRQ's music call, then the main loop's key scan. Returns the key scan's cycles."""
        self.call(self.irq_target())
        return self.call(self.sym["keys"])

    def frames_left(self):
        return self.word("frames_left", 3)


@pytest.fixture(scope="module")
def stream():
    import decode_stream

    return decode_stream.decode(SCENE)


@pytest.fixture(scope="module")
def starts():
    sym_text = TABLES.read_text()
    left = [int(v) for v in re.search(r"seek_frames_left = \[([^\]]*)\]", sym_text).group(1).split(",")]
    return [left[0] - v for v in left]


def _matches(machine, state, volume=True):
    regs = [i for i in range(250) if volume or i not in VOLUME]
    return [i for i in regs if machine.sid[i] != state[i]]


def _skip(machine, *keys):
    """Press the keys until the skip lands, release them; returns the IRQ frames the skip took."""
    machine.pressed = set(keys)
    music = machine.sym["music_frame"]
    n = 0
    while machine.irq_target() == music:
        machine.frame()
        n += 1
        assert n < 5, "the key did not start a skip"
    frames = 0
    while machine.irq_target() != music:
        machine.frame()
        frames += 1
        assert frames < 20
    machine.pressed = set()
    machine.frame()                                      # released: the next press acts again
    machine.frame()
    return frames


def test_playing_through_writes_the_stream_unchanged(tmp_path, stream):
    m = Machine(tmp_path)
    cycles = [m.frame() for _ in range(300)]
    assert m.irq_target() == m.sym["music_frame"]
    assert not _matches(m, stream.state[299])
    raw = SCENE.read_bytes()
    tokens, i = [], m.base
    while len(tokens) < len(m.sid_log):                  # every SID write in stream order (volume after the ramp)
        c = raw[i]
        if c == 0xFF:
            i += 1
            continue
        if c not in VOLUME:
            tokens.append((c, raw[i + 1]))
        i += 2
    assert [w for w in m.sid_log if w[0] not in VOLUME] == tokens[:len([w for w in m.sid_log if w[0] not in VOLUME])]
    assert max(cycles) < 2500, max(cycles)               # key scan per frame, at 64 MHz under 40 us
    print("key scan cycles", max(cycles))


def test_next_and_previous_follow_the_cycle(tmp_path, stream, starts):
    m = Machine(tmp_path)
    n = stream.nframes
    for _ in range(40):
        m.frame()
    wt = m.sym["wtimer"]
    m.ram[wt], m.ram[wt + 1] = 0x34, 0x12
    plan = [(("f1",), 9), (("space",), 0), (("lshift", "crsr"), 9), (("left_arrow",), 8), (("crsr",), 9),
            (("f7",), 0), (("rshift", "crsr"), 9), (("space",), 0), (("space",), 1), (("f7",), 2)]
    for keys, region in plan:
        fade = _skip(m, *keys)
        weather = m.sym["skip_weather"]
        assert fade < weather - 2, fade                  # new snow targets only after the skip has landed
        assert m.ram[wt] | m.ram[wt + 1] << 8 == weather
        played = 2                                       # the two frames of _skip after landing
        assert m.frames_left() == n - starts[region] - played, (keys, region)
        for _ in range(20):
            m.frame()
        played += 20
        assert not _matches(m, stream.state[starts[region] + played - 1]), (keys, region)
        m.ram[wt], m.ram[wt + 1] = 0x34, 0x12


def test_voices_fade_by_envelope_and_the_volume_stays(tmp_path, stream, starts):
    """The UltiSID volume register moves a DC offset more than it scales the voices (measured on the C64U),
    so the skip fades the envelopes and leaves the volumes alone: no volume write changes a volume."""
    m = Machine(tmp_path)
    for _ in range(100):
        m.frame()
    volumes = {i: m.sid[i] for i in VOLUME}
    m.sid_log.clear()
    _skip(m, "space")
    for _ in range(20):
        m.frame()
    assert all(v & 0x0F == volumes[i] & 0x0F for i, v in m.sid_log if i in VOLUME)    # bits 4-7: filter mode
    assert {i: m.sid[i] & 0x0F for i in VOLUME} == {i: v & 0x0F for i, v in volumes.items()}
    log = m.sid_log
    fade = [k for k, (i, v) in enumerate(log) if i % 25 in (5, 6, 12, 13, 19, 20) and v == 0x03]
    assert fade[:60] == list(range(fade[0], fade[0] + 60))   # first, AD and SR of all 30 voices
    gates_off = [k for k, (i, v) in enumerate(log) if i % 25 in (4, 11, 18) and v == 0]
    assert gates_off and min(gates_off) > 59
    releases = [(i, v) for i, v in log if i % 25 in (6, 13, 20) and i < 250]
    assert (6, 0) in releases                            # release 0 before the new register file


def test_held_keys_and_joysticks(tmp_path):
    m = Machine(tmp_path)
    for _ in range(5):
        m.frame()
    music = m.sym["music_frame"]
    for joy in (0x04, 0x08, 0x10):                       # port 1 left, right, fire read as CRSR, F7, F1 + SPACE
        m.joy1 = joy
        for _ in range(10):
            m.frame()
            assert m.irq_target() == music, joy
    m.joy1, m.joy2 = 0, 0x01                             # up in port 2 selects column 0 (F7, F1, CRSR)
    for _ in range(10):
        m.frame()
        assert m.irq_target() == music
    m.joy2 = 0
    m.pressed = {"space", "f1"}                          # next and previous at once: nothing
    for _ in range(10):
        m.frame()
        assert m.irq_target() == music
    m.pressed = set()
    m.frame()
    m.frame()
    m.pressed = {"space"}                                # held for a second: one skip
    skips, was = 0, music
    for _ in range(50):
        m.frame()
        if m.irq_target() != music and was == music:
            skips += 1
        was = m.irq_target()
    assert skips == 1


def test_loader_copies_all_of_keys_into_the_stack_page(tmp_path):
    """The loader's copy loop itself: keys.s is larger than 128 bytes, so a DEX/BPL loop copied one byte
    and the engine ran into a BRK on the first key scan (found on the C64U)."""
    m = Machine(tmp_path)
    sym, mpu = m.sym, m.mpu
    size = sym["keys_size"]
    assert size > 128
    m.ram[0x0100:0x0100 + size] = bytes(size)
    mpu.pc, mpu.x = sym["keys_copy"], 0
    steps = 0
    while mpu.pc != sym["keys_copied"]:
        mpu.step()
        steps += 1
        assert steps < 10000
    assert m.ram[0x0100:0x0100 + size] == m.ram[sym["keys_image"]:sym["keys_image"] + size]
