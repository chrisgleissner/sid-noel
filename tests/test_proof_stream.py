from pathlib import Path

import pytest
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


def test_temporary_sid_baseline_is_restored_on_capture_failure(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "capture"))
    import prove

    config = tmp_path / "probe.cfg"
    config.write_text("[SID Addressing]\nAuto Address Mirroring=Disabled\n")
    address = "Auto Address Mirroring"
    state = {"SID Addressing": {address: "Enabled"},
             prove.TURBO: {"CPU Speed": " 1", "Turbo Control": "Manual", "System Mode": "PAL"}}

    def snapshot(_host, keys):
        return {store: {key: state[store][key] for key in names} for store, names in keys.items()}

    def set_configs(_host, changes):
        for store, values in changes.items():
            state[store].update(values)

    monkeypatch.setattr(prove, "snapshot", snapshot)
    monkeypatch.setattr(prove, "set_configs", set_configs)
    with pytest.raises(RuntimeError, match="capture interrupted"):
        with prove.playback_settings("test", config, "turbo", "pal", temporary_baseline=True):
            assert state["SID Addressing"][address] == "Disabled"
            assert state[prove.TURBO]["CPU Speed"] == "64"
            raise RuntimeError("capture interrupted")
    assert state["SID Addressing"][address] == "Enabled"
    assert state[prove.TURBO] == {"CPU Speed": " 1", "Turbo Control": "Manual", "System Mode": "PAL"}

