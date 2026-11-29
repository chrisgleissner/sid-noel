#!/usr/bin/env python3
"""Write the PAL-tuned ten-SID REU proof image."""

from pathlib import Path

CLOCK = 985_248
FRAMES = 1000
STREAM_OFFSET = 0x100000
# Each voice has its own pitch class, so octave harmonics cannot mimic entries.
NOTES = (45, 52, 58, 62, 66, 71, 73, 75, 80, 84)
CHORDS = {
    5: (0, 1, 0, 1, 0, 1, 0, 1, 0, 1),
    6: (1, 2, 1, 1, 1, 1, 1, 2, 1, 2),
    7: (0, 1, 0, 0, 0, 1, 0, 1, 0, 1),
}
UNSHIFTED = (0,) * len(NOTES)
# Write control registers last so a keyframe can sustain gates across the wrap.
REGISTER_ORDER = [r for r in range(25) if r not in (4, 11, 18)] + [4, 11, 18]


def frequency_word(note):
    return round(440 * 2 ** ((note - 69) / 12) * 2**24 / CLOCK)


def set_note(registers, note):
    word = frequency_word(note)
    registers[0] = word & 255
    registers[1] = word >> 8


def encode_stream():
    sids = [[0] * 25 for _ in NOTES]
    events = {}
    for sid, (regs, note) in enumerate(zip(sids, NOTES)):
        waveform = 0x10 if sid % 2 == 0 else 0x40
        regs[3] = 5  # Pulse width $500
        regs[5] = 0x13
        regs[6] = 0xA0
        regs[24] = 8
        set_note(regs, note)
        regs[4] = waveform
        enter = sid * 50
        exit_frame = 926 + sid * 7 if sid else FRAMES
        for onset in range(enter, exit_frame - 2, 100):
            shift = CHORDS.get(onset // 100, UNSHIFTED)[sid]
            if onset > enter:
                events.setdefault(onset - 2, []).append((sid, waveform, None))
            events.setdefault(onset, []).append((sid, waveform | 1, note + shift))
        if sid:
            events.setdefault(exit_frame, []).append((sid, waveform, None))

    stream = bytearray()
    previous = [[-1] * 25 for _ in NOTES]
    for frame in range(FRAMES):
        for sid, control, note in events.get(frame, ()):
            regs = sids[sid]
            if note is not None:
                set_note(regs, note)
            regs[4] = control
        for sid, regs in enumerate(sids):
            for reg in REGISTER_ORDER:
                value = regs[reg]
                if value != previous[sid][reg]:
                    stream.extend((sid * 25 + reg, value))
                    previous[sid][reg] = value
        stream.append(0xFF)
    stream.append(0xFE)
    return stream


def write_image(path):
    stream = encode_stream()
    header = bytearray(b"SIDNOEL1\x01")
    for field in (FRAMES, STREAM_OFFSET, len(stream), 0, 0):
        header.extend(field.to_bytes(3, "little"))
    header.append(sum(stream) & 255)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as output:
        output.write(header)
        output.seek(STREAM_OFFSET)
        output.write(stream)


if __name__ == "__main__":
    write_image(Path(__file__).resolve().parents[1] / "build" / "test.reu")
