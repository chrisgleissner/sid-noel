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
The mixer level between the sampler and the SIDs is measured on the C64U: CALIBRATION (below) holds the SID path gains
and the sampler matrix for the shipped and a neutral mixer setting. `level` (default 1.0) scales the sampler output
before the matrix and is only for experiments.
"""
from __future__ import annotations

import numpy as np

CLOCK = 6_250_000
VOICES = 7

# Mixer calibration measured on a C64U (firmware 1.2.1, FPGA 126, 2026-12-07; docs/STATE.md "Calibration"), in capture
# units (1.0 = digital full scale of the audio stream):
# - sid_gain: capture rms of a SID divided by the rms of the same tone in tools/preview.py's reSIDfp 8580, as (left,
#   right), for UltiSID 1 (SIDs 1-4), UltiSID 2 (SIDs 5-8) and the socket SIDs (mean of triangle, sawtooth, pulse; the
#   three agree within 1 %).
# - matrix: capture amplitude of one unit of the sampler's left (L) or right (R) channel value on the left (L) or
#   right (R) output, e.g. "RL" = sampler left channel to the right output. The channel value of one voice is
#   s * volume / 32 * pan gain, s the PCM value (8 bit int8 / 128, 16 bit int16 / 32768), which `SamplerModel.render`
#   returns as (left, right) at level 1.0.
CALIBRATION = {
    "shipped": {   # native/sidnoel.cfg: UltiSIDs -2 dB Left 3 / Right 3, sampler -6 dB Left 3 / Right 3
        "sid_gain": {"ultisid1": (1.3431, 0.4344), "ultisid2": (0.4336, 1.3428), "socket": (1.6755, 1.6755)},
        "matrix": {"LL": 0.11714, "RL": 0.03709, "LR": 0.03709, "RR": 0.11714},
    },
    "neutral": {   # every SID and sampler channel 0 dB, Center
        "sid_gain": {"ultisid1": (1.2593, 1.2593), "ultisid2": (1.2589, 1.2589), "socket": (2.0944, 2.0944)},
        "matrix": {"LL": 0.1757, "RL": 0.1757, "LR": 0.1757, "RR": 0.1757},
    },
}


def sid_gains(mixer, sid):
    """(left, right) gain of the 0-based stream SID index `sid` (0-3 UltiSID 1, 4-7 UltiSID 2, 8-9 sockets)."""
    return CALIBRATION[mixer]["sid_gain"]["ultisid1" if sid < 4 else "ultisid2" if sid < 8 else "socket"]


def mix_sampler(mixer, left, right):
    """Sampler channel values (left, right) to the (left, right) outputs through the measured mixer matrix."""
    m = CALIBRATION[mixer]["matrix"]
    return left * m["LL"] + right * m["LR"], left * m["RL"] + right * m["RR"]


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
            if voice.pcm is None or len(voice.pcm) == 0:
                continue        # never started, or an address outside the bank (zero-length read): silent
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
