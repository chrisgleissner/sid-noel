"""Host model of the Ultimate Audio sampler for tools/preview.py: voices driven by the `$FD` stream records.

What is modelled, and where it comes from (c64bridge data/ultimate/hardware.md and fpga/io/sampler/vhdl_source,
read in source; the measured C64U facts are marked):
- 7 voices at $DF20 + 32 n; registers as music/digi.py writes them. A voice starts when control bit 0 is set
  (position 0, output level 0) and stops when control becomes 0; a stopped or finished voice keeps its last
  level, and volume 0 silences it (sampler2.vhd states idle and finished).
- Rate: period = divider + 1 + 0.5 (8-bit) or + 1.0 (16-bit) ticks of 6.25 MHz (measured on the C64U). Output
  is sample and hold of the PCM at that rate (no interpolation, as the FPGA).
- Per voice gain: PCM * volume / 32 (sampler_accu.vhd: sample * volume >> 5). Pan 0-15: pan < 8 gives left 7 and
  right = pan, else left = 7 - (pan - 8) and right 7, each divided by 8 (sampler_accu.vhd, a linear law).
- Repeat: when the position reaches repeat B the voice continues at repeat A (control bit 1), positions are bytes.
ASSUMED, not documented: the mixer scale between the sampler's L/R output and a SID. `level` (default 1.0) is
the amplitude of the sampler's left/right output relative to a SID at full scale; the C64U mixer (Vol/Pan Sampler
L/R) then applies the same kind of gain and pan as for a SID. The value is calibrated on hardware (docs/STATE.md).
"""
from __future__ import annotations

import numpy as np

CLOCK = 6_250_000
VOICES = 7


def period(divider, bits):
    return divider + 1 + (0.5 if bits == 8 else 1.0)


def pan_gains(pan):
    """(left, right) gain of the sampler's pan register, 0-15."""
    if pan < 8:
        return 7 / 8, pan / 8
    return (7 - (pan - 8)) / 8, 7 / 8


class Voice:
    def __init__(self):
        self.regs = bytearray(32)
        self.playing = False
        self.start_time = 0.0       # seconds since the model's origin
        self.level = 0.0            # last PCM value (-1..1) the voice holds
        self.pcm = None

    def divider(self):
        return self.regs[0x0E] << 8 | self.regs[0x0F]

    def bits(self):
        return 16 if self.regs[0] & 0x30 else 8

    def volume(self):
        return self.regs[1] & 0x3F

    def pan(self):
        return self.regs[2] & 0x0F

    def length(self):
        return int.from_bytes(self.regs[9:12], "big")

    def address(self):
        return (self.regs[4] & 3) << 24 | int.from_bytes(self.regs[5:8], "big")

    def repeat(self):
        return int.from_bytes(self.regs[0x11:0x14], "big"), int.from_bytes(self.regs[0x15:0x18], "big")


class SamplerModel:
    """`read(address, length, bits)` returns the PCM of a voice as floats -1..1 (one per sample)."""

    def __init__(self, read, level=1.0, rate=48000):
        self.read, self.level, self.rate = read, level, rate
        self.voices = [Voice() for _ in range(VOICES)]
        self.time = 0.0             # seconds at the start of the next render
        self.writes = 0

    def write(self, offset, value):
        v, reg = divmod(offset, 32)
        if v >= VOICES:
            return
        voice = self.voices[v]
        was = voice.regs[0] & 1
        voice.regs[reg] = value
        self.writes += 1
        if reg == 0:
            if value & 1 and not was:
                voice.playing, voice.start_time, voice.level = True, self.time, 0.0
                voice.pcm = self.read(voice.address(), voice.length(), voice.bits())
            elif not value & 1 and not value & 2:
                voice.playing = False        # idle: holds its level

    def render(self, n):
        """n output samples starting at self.time: (left, right) float arrays, before the mixer pan."""
        t = self.time + np.arange(1, n + 1) / self.rate
        left, right = np.zeros(n), np.zeros(n)
        for voice in self.voices:
            if voice.pcm is None:
                continue
            if voice.playing:
                per = period(voice.divider(), voice.bits()) / CLOCK
                k = np.floor((t - voice.start_time) / per).astype(np.int64)   # samples latched so far
                size = voice.bits() // 8
                last = voice.length() // size
                if voice.regs[0] & 2:
                    a, b = (r // size for r in voice.repeat())
                    if b > a:
                        k = np.where(k > b, a + (k - a) % (b - a), k)
                k = np.minimum(k, last)
                ok = k >= 1
                vals = np.where(ok, voice.pcm[np.clip(k - 1, 0, len(voice.pcm) - 1)], 0.0)
                voice.level = float(vals[-1])
            else:
                vals = np.full(n, voice.level)
            g = vals * voice.volume() / 32
            gl, gr = pan_gains(voice.pan())
            left += g * gl
            right += g * gr
        self.time += n / self.rate
        return left * self.level, right * self.level


def bank_reader(data, base=0xC00000, sampler_base=0x1000000):
    """A `read` function over the bank bytes (placed at REU offset `base`) or a whole REU image (base 0)."""
    def read(address, length, bits):
        off = address - sampler_base - base
        raw = bytes(data[off:off + length])
        if bits == 8:
            return np.frombuffer(raw, np.int8).astype(np.float64) / 128
        return np.frombuffer(raw[:len(raw) // 2 * 2], "<i2").astype(np.float64) / 32768
    return read
