"""Digitised audio for the score: the Ultimate Audio sampler, carried by SIDWave (`sidwave: 1.7`, `sampler:` block).

Score interface (regions call `digi`, the library lives in SAMPLES):

    digi(block, beat, sample, vol=32, pan=8, note=None, fade=None, voice=None)

    block   a music/expr.py Block (its start frame and per-bar tempo give the frame of `beat`)
    beat    beats from the start of the block (int, float or Fraction; whole frames are rounded to nearest)
    sample  a key of SAMPLES
    vol     sampler volume 0-63 (32 is unity; the sampler mixes with vol/32)
    pan     0 = left ... 15 = right (the C64U mixer places the sampler's L and R outputs, docs/STATE.md)
    note    MIDI note: repitches the sample through the rate divider (needs Sample.root)
    fade    frames; the voice volume ramps linearly from `vol` to 0 over `fade` frames, then the voice stops.
            Required for a looped sample (it sounds for `fade` frames)
    voice   pin sampler voice 0-6; by default voices are allocated round-robin, never taking over a voice that
            still sounds (a pinned voice does: the earlier hit is cut at the new hit's frame)

Rules for the composer (docs/briefs/release-1.0.2.md): no sample carries an essential part; every hit is
musically intended; a hit may not sound across a song boundary (emit raises); the crackle is sparse and seeded.

Pipeline. `digi` records the hit. `kit.emit` calls `add_to_score`, which writes the hits into the score document
(build/master.yaml, region yaml): `sidwave: 1.7`, a `sampler:` block (definitions from music/samples/library.json,
bank base REU $C00000, `load: external`, target c64u) and one sampler voice `u<n>` per hardware voice n-1 that a hit
uses. Each score voice owns exactly one hardware voice, so SIDWave's allocation of a hit is fixed; this module's
Schedule still picks the hardware voice of an unpinned hit (round-robin, never over a voice that still sounds), which
is the part of the old allocation the score language cannot express (one pool shared with stealing is not in
SIDWave 0.12). Each hit is a groove note of the voice's pattern in the section that contains its frame: frame-exact
rests, `vol`/`pan`, `note` (pitched) or `kitNote: true` (unpitched), and a volume ramp `{from, to: 0}` with the note
length equal to `fade`. tools/render_stream.mjs takes the register writes from `sidwaveSamplerEvents` for the whole
document and the bank from SIDWave (`<name>.ua.bin`/`.ua.json`). Register offsets are relative to $DF20; voice n is at
offset 32*n.
"""
from __future__ import annotations

import functools
import json
import math
import sys
import wave
from dataclasses import dataclass, field
from fractions import Fraction as F
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import digi_bank  # noqa: E402

CLOCK = 6_250_000            # sampler tick rate
FPS = 985248 / 19656         # PAL frames per second
VOICES = tuple(range(7))     # voices 0-6 are reachable at $DF20-$DFFF; voice 7 is not
VOICE_STRIDE = 32
MIN_DIVIDER = 100            # measured range on the C64U is 100-1776; smaller dividers are not verified
MAX_DIVIDER = 0xFFFF
SAMPLES_DIR = Path(__file__).resolve().parent / "samples"

# register offsets inside a voice
CONTROL, VOLUME, PAN = 0x00, 0x01, 0x02
START = 0x04                 # +4 bits 1-0 = address bits 25-24, +5..+7 bits 23-0
LENGTH = 0x09                # +9..+B, high byte first
DIVIDER = 0x0E               # +E high, +F low
REPEAT_A, REPEAT_B = 0x11, 0x15   # 3 bytes each, high byte first, positions in bytes


# ---------------------------------------------------------------------------------------------------------------------
# Rate math

def fetch_ticks(bits):
    """f*k of the period formula on the C64U."""
    if bits not in (8, 16):
        raise ValueError(f"bits must be 8 or 16, not {bits}")
    return 0.5 if bits == 8 else 1.0


def period(divider, bits):
    """Sample period in ticks of 6.25 MHz."""
    return divider + 1 + fetch_ticks(bits)


def rate(divider, bits):
    """Playback rate in Hz of a divider."""
    return CLOCK / period(divider, bits)


def divider_for_rate(hz, bits):
    """The divider whose rate is nearest to `hz` (rounded in the period, as the converter does)."""
    d = round(CLOCK / hz - 1 - fetch_ticks(bits))
    if not MIN_DIVIDER <= d <= MAX_DIVIDER:
        raise ValueError(f"{hz:.0f} Hz needs divider {d}, outside {MIN_DIVIDER}-{MAX_DIVIDER} "
                         f"(rates {rate(MAX_DIVIDER, bits):.1f}-{rate(MIN_DIVIDER, bits):.0f} Hz)")
    return d


# ---------------------------------------------------------------------------------------------------------------------
# The library

@dataclass(frozen=True)
class Sample:
    """One library entry. `file` is a WAV in music/samples/ (or None for a generated test sample, `synth`)."""
    file: str | None
    bits: int = 8
    rate: float = 22050.0        # Hz the stored PCM plays at when `note` is None (the divider is derived from it)
    loop: tuple | None = None    # (start, end) in samples; end < number of samples
    root: int | None = None      # MIDI note the sample was recorded at, needed for `note`
    gain: float = 1.0            # applied when packing
    synth: str | None = None     # test samples: generator name


SAMPLES: dict[str, Sample] = {}   # the library: music/samples/library.json, one entry per WAV (PROVENANCE.md lists sources)

_NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def note_number(name):
    """MIDI number of a note name such as 'F3' or 'G#5' (C4 = 60)."""
    n = _NOTE[name[0]] + (1 if "#" in name else -1 if name[1:2] == "b" else 0)
    return n + 12 * (int(name.lstrip("ABCDEFG#b")) + 1)


def load_library(path=None):
    """Read library.json into Sample entries keyed by file name without extension. The root is base_note plus
    tuning_cents; gain_db becomes the pack-time gain (WAV 8-bit data is unsigned, 16-bit signed)."""
    path = Path(path or SAMPLES_DIR / "library.json")
    out = {}
    for e in json.loads(path.read_text()):
        root = None if e.get("base_note") is None else note_number(e["base_note"]) + (e.get("tuning_cents") or 0) / 100
        out[Path(e["file"]).stem] = Sample(e["file"], bits=e["bits"], rate=float(e["rate"]), loop=tuple(e["loop"]) if e.get("loop") else None,
                                           root=root, gain=10 ** ((e.get("gain_db") or 0) / 20))
    return out


def _init_library():
    if (SAMPLES_DIR / "library.json").exists():
        SAMPLES.update(load_library())


def _bell():
    t = np.arange(int(22050 * 0.8)) / 22050.0
    x = sum(a * np.sin(2 * math.pi * f * t) * np.exp(-t * d) for f, a, d in ((440.0, 1.0, 5.0), (1187.0, 0.5, 8.0), (1763.0, 0.3, 11.0)))
    x = x * np.minimum(1.0, t / 0.002) * np.minimum(1.0, (t[-1] - t) / 0.01)     # 2 ms attack, 10 ms release to zero
    return x / np.abs(x).max()


def _noise():
    rng = np.random.default_rng(1225)
    t = np.arange(int(22050 * 0.25)) / 22050.0
    x = rng.uniform(-1, 1, len(t)) * np.exp(-t * 14.0)
    x = x * np.minimum(1.0, (t[-1] - t) / 0.01)
    return x / np.abs(x).max()


def _tone():
    t = np.arange(2205) / 22050.0                                               # 100 ms, 44 whole cycles of 441 Hz
    return 0.8 * np.sin(2 * math.pi * 441.0 * t)


SYNTH = {"bell": _bell, "noise": _noise, "tone": _tone}

# Placeholders for tests and the hardware proof only. They are never in SAMPLES and never shipped as music.
TEST_SAMPLES: dict[str, Sample] = {
    "test_bell": Sample(None, bits=16, rate=22050.0, root=69, gain=0.9, synth="bell"),
    "test_noise": Sample(None, bits=8, rate=22050.0, gain=0.9, synth="noise"),
    "test_tone": Sample(None, bits=8, rate=22050.0, loop=(0, 2205 - 1), root=69, gain=0.8, synth="tone"),
}


_init_library()


def load_wav(path):
    """(mono float samples -1..1, sample rate) of a PCM WAV (8, 16 or 24 bit; stereo is averaged)."""
    with wave.open(str(path), "rb") as w:
        n, ch, width, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    if width == 1:
        x = (np.frombuffer(raw, np.uint8).astype(np.float64) - 128) / 128
    elif width == 2:
        x = np.frombuffer(raw, "<i2").astype(np.float64) / 32768
    elif width == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | b[:, 1] << 8 | b[:, 2] << 16
        x = np.where(v >= 1 << 23, v - (1 << 24), v) / float(1 << 23)
    else:
        raise ValueError(f"{path}: {8 * width}-bit WAV is not supported")
    return x.reshape(-1, ch).mean(axis=1), sr


def resample(x, src, dst):
    if abs(src - dst) < 1e-9:
        return x
    try:
        from scipy.signal import resample_poly
        g = math.gcd(int(round(src)), int(round(dst)))
        return resample_poly(x, int(round(dst)) // g, int(round(src)) // g)
    except ImportError:
        n = int(len(x) * dst / src)
        return np.interp(np.arange(n) * src / dst, np.arange(len(x)), x)


def source_audio(sample):
    """Float samples at the sample's playback rate, before gain."""
    if sample.synth:
        return SYNTH[sample.synth]()
    x, sr = load_wav(SAMPLES_DIR / sample.file)
    return resample(x, sr, sample.rate)


@functools.cache
def pcm(sample):
    """Signed PCM bytes of a sample as the sampler reads them (8-bit centred at 0, 16-bit little endian), with
    the library gain applied (clipping is an error) and a zero tail so a finished voice rests at level 0."""
    x = source_audio(sample) * sample.gain
    if np.abs(x).max() > 1.0:
        raise ValueError(f"gain {sample.gain} clips the sample {sample.file or sample.synth}")
    if sample.bits == 8:
        q = np.round(x * 127).astype(np.int8).tobytes()
        tail = bytes(digi_bank.TAIL)
    else:
        q = np.round(x * 32767).astype("<i2").tobytes()
        tail = bytes(2 * digi_bank.TAIL)
    return q + tail


def sample_count(sample):
    """Samples the voice plays: the PCM including its tail."""
    return len(pcm(sample)) // (sample.bits // 8)


# ---------------------------------------------------------------------------------------------------------------------
# Time

def whole(frames):
    """A frame count that must be a whole number (blocks of 4-frame sixteenths always are)."""
    if F(frames).denominator != 1:
        raise ValueError(f"{frames} frames is not a whole number")
    return int(frames)


def block_start_frame(block):
    """Absolute frame at which `block` starts: the frames of the blocks added before it to its Piece."""
    total = F(0)
    for b in block.piece.blocks:
        if b is block:
            return whole(total)
        total += b.frames
    raise ValueError(f"block {block.name} is not part of its piece")


def frame_in_block(block, beat):
    """Frame offset of `beat` inside the block, following the per-bar tempo (Block.fpb_at)."""
    rem, frames = F(beat), F(0)
    if rem < 0 or rem >= block.beats:
        raise ValueError(f"beat {beat} is outside block {block.name} ({block.beats} beats)")
    for k in range(block.bars):
        bb, fpb = block.bar_beats, block.fpb_at(k)
        if rem >= bb:
            frames += bb * fpb
            rem -= bb
        else:
            frames += rem * fpb
            break
    return int(frames + F(1, 2))  # nearest whole frame


# ---------------------------------------------------------------------------------------------------------------------
# Hits and register sequences

@dataclass
class Hit:
    frame: int
    voice: int | None
    sample: str
    vol: int
    pan: int
    divider: int
    length: int                  # bytes
    bits: int
    loop: tuple | None           # (repeat A, repeat B) in bytes
    fade: int | None
    end: int = 0                 # frame in which the stop is written
    pinned: bool = False
    note: float | None = None    # MIDI note of a pitched hit


def split(value, n):
    return list(value.to_bytes(n, "big"))


ONE_SHOT_REPEAT = 0xFFFFFF   # repeat A and B of a one-shot: a stale repeat B equal to the new length would play past the end


def start_writes(hit, address):
    """Register writes of one hit. FPGA behaviour (sampler_regs.vhd, sampler.vhd, verified on the C64U):
    a finished one-shot stays `finished` with enable set and its position only resets on idle -> enable, so control 0
    is written first, unconditionally; every register is written, repeat A and B included; control follows them;
    volume and pan come after control (a volume written before the enable multiplies the held last sample)."""
    b = hit.voice * VOICE_STRIDE
    w = [(b + CONTROL, 0)]
    w += [(b + START + i, v) for i, v in enumerate(split(address, 4))]
    w += [(b + LENGTH + i, v) for i, v in enumerate(split(hit.length, 3))]
    w += [(b + DIVIDER + i, v) for i, v in enumerate(split(hit.divider, 2))]
    control = 0x01 | (0x10 if hit.bits == 16 else 0)
    if hit.loop:
        if not hit.loop[0] <= hit.loop[1] < hit.length:
            raise ValueError(f"loop {hit.loop} must satisfy a <= b < length {hit.length}")
        rep_a, rep_b = hit.loop
        control |= 0x02
    else:
        rep_a = rep_b = ONE_SHOT_REPEAT
    w += [(b + REPEAT_A + i, v) for i, v in enumerate(split(rep_a, 3))]
    w += [(b + REPEAT_B + i, v) for i, v in enumerate(split(rep_b, 3))]
    return w + [(b + CONTROL, control), (b + VOLUME, hit.vol), (b + PAN, hit.pan)]


def stop_writes(voice):
    """A voice stops with control 0 and volume 0 (a stopped voice keeps its last level otherwise)."""
    b = voice * VOICE_STRIDE
    return [(b + CONTROL, 0), (b + VOLUME, 0)]


def fade_volume(vol, fade, k):
    """Volume after k of `fade` frames of a linear ramp from vol to 0."""
    return round(vol * (1 - k / fade))


class Schedule:
    """The hits of a score. Voices are allocated in time order by `finalize`, so the order in which a score calls
    `digi` does not matter."""

    def __init__(self, library=None):
        self.library = library
        self.hits: list[Hit] = []
        self._final = False

    def sample(self, name):
        lib = self.library if self.library is not None else SAMPLES
        if name not in lib:
            raise KeyError(f"unknown sample {name!r}; library: {sorted(lib)}")
        return lib[name]

    def add(self, frame, name, vol=32, pan=8, note=None, fade=None, voice=None):
        s = self.sample(name)
        if not 1 <= vol <= 63:
            raise ValueError(f"vol {vol} outside 1-63")
        if not 0 <= pan <= 15:
            raise ValueError(f"pan {pan} outside 0-15")
        if voice is not None and voice not in VOICES:
            raise ValueError(f"voice {voice} outside 0-6")
        if fade is not None and fade < 1:
            raise ValueError("fade must be at least 1 frame")
        if frame < 0:
            raise ValueError("negative frame")
        div = divider_for_rate(s.rate, s.bits)
        if note is not None:
            if s.root is None:
                raise ValueError(f"sample {name} has no root note, `note` cannot repitch it")
            div = divider_for_rate(rate(div, s.bits) * 2 ** ((note - s.root) / 12), s.bits)
        n = sample_count(s)
        width = s.bits // 8
        loop = None
        if s.loop:
            if not 0 <= s.loop[0] < s.loop[1] < n:
                raise ValueError(f"sample {name}: loop {s.loop} must satisfy 0 <= start < end < {n}")
            if fade is None:
                raise ValueError(f"sample {name} loops: give `fade` (frames) to say how long it sounds")
            loop = (s.loop[0] * width, s.loop[1] * width)
        natural = math.ceil(n / rate(div, s.bits) * FPS)
        dur = fade if loop else min(natural, fade) if fade else natural
        hit = Hit(frame, voice, name, vol, pan, div, n * width, s.bits, loop, fade, end=frame + max(1, dur),
                  pinned=voice is not None, note=note)
        self.hits.append(hit)
        self._final = False
        return hit

    def finalize(self):
        """Allocate voices round-robin in time order. A voice that still sounds is never taken unless the new
        hit is pinned to it; the earlier hit is then cut at the new hit's frame. Returns the hits in time order."""
        if self._final:
            return self.hits
        order = sorted(range(len(self.hits)), key=lambda i: (self.hits[i].frame, not self.hits[i].pinned, i))
        last: dict[int, Hit] = {}
        pointer = 0
        for i in order:
            h = self.hits[i]
            if h.pinned:
                prev = last.get(h.voice)
                if prev is not None and prev.end > h.frame:
                    prev.end = h.frame
            else:
                for k in range(len(VOICES)):
                    v = VOICES[(pointer + k) % len(VOICES)]
                    if v not in last or last[v].end <= h.frame:
                        h.voice, pointer = v, (v + 1) % len(VOICES)
                        break
                else:
                    raise ValueError(f"all {len(VOICES)} sampler voices sound at frame {h.frame} (sample {h.sample}); "
                                     "thin the hits or pin a voice")
            last[h.voice] = h
        self.hits = [self.hits[i] for i in order]
        self._final = True
        return self.hits

    def events(self, addresses):
        """{frame: [(offset, value), ...]} in frame order: in one frame the stops come first, then fade volumes,
        then the starts. `addresses` maps a sample name to its sampler start address."""
        stops, fades, starts = {}, {}, {}
        for h in self.finalize():
            starts.setdefault(h.frame, []).extend(start_writes(h, addresses[h.sample]))
            stops.setdefault(h.end, []).extend(stop_writes(h.voice))
            if h.fade:
                last = h.vol
                for k in range(1, h.fade):
                    f = h.frame + k
                    v = fade_volume(h.vol, h.fade, k)
                    if f < h.end and v and v != last:
                        fades.setdefault(f, []).append((h.voice * VOICE_STRIDE + VOLUME, v))
                        last = v
        out: dict[int, list] = {}
        for table in (stops, fades, starts):
            for f, writes in table.items():
                out.setdefault(f, []).extend(writes)
        return dict(sorted(out.items()))


SCHEDULE = Schedule()


def reset():
    """Forget all hits (tests; one cycle build per process)."""
    SCHEDULE.hits.clear()
    SCHEDULE._final = False


def digi(block, beat, sample, vol=32, pan=8, note=None, fade=None, voice=None):
    """Schedule one sampler hit at `beat` of `block` (see the module docstring)."""
    frame = block_start_frame(block) + frame_in_block(block, beat)
    return SCHEDULE.add(frame, sample, vol=vol, pan=pan, note=note, fade=fade, voice=voice)


# ---------------------------------------------------------------------------------------------------------------------
# Song boundaries, bank and emit

def check_boundaries(hits, starts, total):
    """Refuse a hit whose stop is not written before the start frame of the next song (or the wrap)."""
    bounds = sorted(set(starts) | {total})
    for h in hits:
        nxt = next(b for b in bounds if b > h.frame)
        if h.end >= nxt:
            raise ValueError(f"sample {h.sample} at frame {h.frame} (voice {h.voice}) would sound until frame {h.end}, "
                             f"across the song boundary at frame {nxt}")


def song_starts(piece, song_blocks):
    """Start frames of the songs: the frames of the blocks before each marked block index (0 is always a start)."""
    starts, acc, marks = [], F(0), set(song_blocks) | {0}
    for i, b in enumerate(piece.blocks):
        if i in marks:
            starts.append(whole(acc))
        acc += b.frames
    return starts, whole(acc)


# ---------------------------------------------------------------------------------------------------------------------
# The score: sampler block, sampler voices, hits as groove notes

SHARPS = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")


def midi_name(n):
    """Note name of a MIDI number (C4 = 60), as SIDWave writes notes."""
    if n != int(n):
        raise ValueError(f"note {n} is not a whole MIDI number; the score needs a note name")
    n = int(n)
    return f"{SHARPS[n % 12]}{n // 12 - 1}"


def root_name(root):
    """SIDWave `root` of a library entry: nearest note plus cents ('F3-3c')."""
    n = round(root)
    cents = round((root - n) * 100)
    return midi_name(n) + (f"{cents:+d}c" if cents else "")


def wav_rate(sample):
    with wave.open(str(SAMPLES_DIR / sample.file), "rb") as w:
        return w.getframerate()


def sampler_def(sample):
    """The `sampler.defs` entry of a library sample. Library loop points are in samples of the stored rate; SIDWave
    wants them in samples of the file."""
    if sample.file is None:
        raise ValueError("test samples with a generator have no score definition; use a library sample")
    d = {"file": f"samples/{sample.file}", "bits": sample.bits, "rate": sample.rate}
    if sample.root is not None:
        d["root"] = root_name(sample.root)
    if sample.gain != 1.0:
        d["gain_db"] = round(20 * math.log10(sample.gain), 4)
    if sample.loop:
        k = wav_rate(sample) / sample.rate
        d["loop"] = {"start": round(sample.loop[0] * k), "end": round(sample.loop[1] * k)}
    return d


def sampler_block(schedule):
    """The `sampler:` block for the samples the hits use, in name order (the order of the bank)."""
    names = sorted({h.sample for h in schedule.hits})
    return {"target": "c64u", "bank": {"base": digi_bank.BANK_BASE, "load": "external"},
            "defs": {n: sampler_def(schedule.sample(n)) for n in names}}


def section_table(piece):
    """[(first frame, frames, frames per beat, section name)] of the sections the blocks emitted, in time order."""
    out, start = [], F(0)
    for b in piece.blocks:
        acc = F(0)
        for name, first, n in b.section_log:
            fpb = b.fpb_at(first)
            frames = sum(b.bar_beats * b.fpb_at(k) for k in range(first, first + n))
            acc_start = start + sum(b.bar_beats * b.fpb_at(k) for k in range(first))
            out.append((whole(acc_start), whole(frames), fpb, name))
        start += b.frames
    return out


def hit_note(h, sections_frames_left, g, fpb):
    """The groove note of a hit: `len` is the fade (the volume ramp runs over it) or one grid step."""
    n = {"note": midi_name(h.note) if h.note is not None else "C3"}
    if h.note is None:
        n["kitNote"] = True
    n["len"] = (h.fade if h.fade else g) / fpb
    n["inst"] = f"sample:{h.sample}"
    n["vol"] = {"from": h.vol, "to": 0} if h.fade else h.vol
    n["pan"] = h.pan
    return n


def add_to_score(doc, piece, song_blocks, schedule=None):
    """Write the hits of the schedule into the score document `doc` (see the module docstring). Returns the
    hits (time order), or None when there are none."""
    schedule = schedule or SCHEDULE
    if not schedule.hits:
        return None
    hits = schedule.finalize()
    starts, total = song_starts(piece, song_blocks)
    check_boundaries(hits, starts, total)
    table = section_table(piece)
    entries = {e["section"]: e for e in doc["timeline"]}
    by_section: dict[str, dict[int, list]] = {}
    for h in hits:
        for first, frames, fpb, name in table:
            if first <= h.frame < first + frames:
                break
        else:
            raise ValueError(f"hit of {h.sample} at frame {h.frame} lies in no section")
        if h.fade and h.frame + h.fade > first + frames:
            raise ValueError(f"fade of {h.sample} at frame {h.frame} crosses the end of section {name} (frame {first + frames})")
        by_section.setdefault(name, {}).setdefault(h.voice, []).append((h.frame - first, h))
    voices = {}
    for name, per_voice in by_section.items():
        _, frames, fpb, _ = next(t for t in table if t[3] == name)
        for v, items in per_voice.items():
            items.sort(key=lambda t: t[0])
            g = frames
            for off, h in items:
                g = math.gcd(math.gcd(g, off), h.fade or frames)
            groove, cursor = [], 0
            for off, h in items:
                if off < cursor:
                    raise ValueError(f"hits overlap on voice {v} in section {name} at frame {off}")
                groove += ["-"] * ((off - cursor) // g)
                groove.append(hit_note(h, None, g, fpb))
                cursor = off + (h.fade if h.fade else g)
            groove += ["-"] * ((frames - cursor) // g)
            pat = f"hits_{name}".replace("-", "_")
            voices.setdefault(v, {})[pat] = {"length": g / fpb, "groove": groove}
            entries[name]["layers"][f"u{v + 1}"] = pat
    doc["sidwave"] = 1.7
    doc["sampler"] = sampler_block(schedule)
    for v in sorted(voices):
        doc["voices"].append({"id": f"u{v + 1}", "sampler": v, "patterns": voices[v]})
    return hits


def emit(build_dir, out_name, piece, song_blocks, schedule=None):
    """Write the hit manifest for the capture checker (tools/digi_check.py): `digi.json` with the hit list (frame,
    end, voice, sample, vol, pan, divider, bits, length, fade) and the song start frames. The sampler writes and the
    bank come from SIDWave (tools/render_stream.mjs); a stale manifest is removed when there are no hits."""
    schedule = schedule or SCHEDULE
    build_dir = Path(build_dir)
    stem = "digi" if out_name == "master.yaml" else Path(out_name).stem + ".digi"
    json_path = build_dir / f"{stem}.json"
    if not schedule.hits:
        if json_path.exists():
            json_path.unlink()
        return None
    starts, total = song_starts(piece, song_blocks)
    check_boundaries(schedule.finalize(), starts, total)
    doc = {"fps": FPS, "frames": total, "songs": starts,
           "hits": [{"frame": h.frame, "end": h.end, "voice": h.voice, "sample": h.sample, "vol": h.vol, "pan": h.pan,
                     "divider": h.divider, "bits": h.bits, "length": h.length, "fade": h.fade, "note": h.note}
                    for h in sorted(schedule.finalize(), key=lambda h: (h.frame, h.voice))]}
    json_path.write_text(json.dumps(doc, indent=0) + "\n")
    print(f"{json_path}: {len(schedule.hits)} hits")
    return doc


# ---------------------------------------------------------------------------------------------------------------------
# Hardware-proof harness (not part of the cycle build)

def build_bank(schedule):
    """(sampler addresses {name: address}, manifest samples, bank bytes) for the samples the hits use."""
    names = sorted({h.sample for h in schedule.hits})
    blocks = [(n, pcm(schedule.sample(n))) for n in names]
    entries, data = digi_bank.pack(blocks)
    addresses, info = {}, {}
    for n in names:
        s = schedule.sample(n)
        addresses[n] = digi_bank.SAMPLER_REU_BASE + entries[n]["offset"]
        d = divider_for_rate(s.rate, s.bits)
        info[n] = {**entries[n], "bits": s.bits, "divider": d, "rate": rate(d, s.bits), "address": addresses[n]}
    return addresses, info, data


def emit_harness(build_dir, out_name, piece, song_blocks, schedule=None):
    """Hardware-proof harness only (tools/digi_scene.py, tools/digi_calibrate.py): their scenes are not SIDWave
    scores, so the hits become `$FD` records through this Python path: digi.json with `events`, digi-bank.json/.bin.
    The cycle build does not use it."""
    schedule = schedule or SCHEDULE
    build_dir = Path(build_dir)
    stem = "digi" if out_name == "master.yaml" else Path(out_name).stem + ".digi"
    json_path = build_dir / f"{stem}.json"
    if not schedule.hits:
        for p in (json_path, build_dir / "digi-bank.json", build_dir / "digi-bank.bin"):
            if p.exists() and stem == "digi":
                p.unlink()
        return None
    starts, total = song_starts(piece, song_blocks)
    check_boundaries(schedule.finalize(), starts, total)
    addresses, info, data = build_bank(schedule)
    events = schedule.events(addresses)
    if max(events) >= total:
        raise ValueError(f"a sampler event at frame {max(events)} lies outside the score ({total} frames)")
    doc = {"fps": FPS, "frames": total, "songs": starts,
           "events": {str(f): [list(w) for w in ws] for f, ws in events.items()},
           "hits": [{"frame": h.frame, "end": h.end, "voice": h.voice, "sample": h.sample, "vol": h.vol, "pan": h.pan,
                     "divider": h.divider, "bits": h.bits, "length": h.length, "fade": h.fade,
                     "address": addresses[h.sample]} for h in sorted(schedule.finalize(), key=lambda h: (h.frame, h.voice))],
           "samples": info}
    json_path.write_text(json.dumps(doc, indent=0) + "\n")
    digi_bank.write(build_dir, info, data)
    print(f"{json_path}: {len(schedule.hits)} hits, {len(events)} frames with sampler writes, bank {len(data)} bytes")
    return doc
