from test_stream import write_image


def test_reu_round_trip(tmp_path):
    output = tmp_path / "test.reu"
    write_image(output)
    image = output.read_bytes()
    assert image[:9] == b"SIDNOEL1\x01"
    frames, start, length, graphics, graphics_length = (
        int.from_bytes(image[i:i + 3], "little") for i in range(9, 24, 3)
    )
    assert (frames, start, graphics, graphics_length) == (1000, 0x100000, 0, 0)
    stream = image[start:]
    assert len(stream) == length and len(stream) > 512
    assert image[24] == sum(stream) % 256
    assert not any(image[25:start])

    cursor = 0
    registers = [0] * 250
    initial = None
    gate_on = [[] for _ in range(10)]
    for frame in range(frames):
        writes = []
        while stream[cursor] != 0xFF:
            index, value = stream[cursor:cursor + 2]
            cursor += 2
            assert index < 250
            old = registers[index]
            registers[index] = value
            writes.append(index)
            if index % 25 == 4 and value & 1 and not old & 1:
                gate_on[index // 25].append(frame)
        cursor += 1
        if frame == 0:
            assert sorted(writes) == list(range(250))
            initial = registers.copy()

    assert stream[cursor:] == b"\xfe"
    assert registers == initial
    assert [onsets[0] for onsets in gate_on] == list(range(0, 500, 50))
    for onsets in gate_on:
        assert all(b - a == 100 for a, b in zip(onsets, onsets[1:]))


if __name__ == "__main__":
    from pathlib import Path
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as directory:
        test_reu_round_trip(Path(directory))
