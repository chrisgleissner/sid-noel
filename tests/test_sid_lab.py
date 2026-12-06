"""tools/sid_lab.py: the isolated-voice test stream and its image."""

import json

import sid_lab


def test_schedule_covers_every_config_and_note():
    notes, total = sid_lab.schedule()
    assert len(notes) == len(sid_lab.CONFIGS) * len(sid_lab.NOTES)
    assert all(n["off"] - n["on"] == sid_lab.NOTE_FRAMES for n in notes)
    assert notes[0]["on"] == 25
    assert total > notes[-1]["off"]


def test_encode_one_note_stream_structure():
    note = dict(config="t", midi=60, on=5, off=15, voice=1, wave="pulse", pw=0.5, pwm=None, vib=None, saw_frame=True,
                ad=0x27, sr=0x98)
    s = sid_lab.encode([note], 100)
    assert s[-1] == 0xFE
    pairs, frames, cur = [], 0, []
    i = 0
    while s[i] != 0xFE:
        if s[i] == 0xFF:
            frames += 1
            pairs.append(cur)
            cur = []
            i += 1
        else:
            cur.append((s[i], s[i + 1]))
            i += 2
    assert frames == 100
    first = dict(pairs[0])
    assert first[24] == 0x0F                                  # volume on SID 0
    assert (0, sid_lab.freq_word(60) & 255) in pairs[3]       # frequency low byte is written before the attack
    flat = [p for fr in pairs for p in fr]
    assert (4, 0x40 | 0x08) in flat                           # test bit at t = -2
    assert (4, 0x20 | 1) in flat                              # saw frame with gate at the attack
    assert (4, 0x41) in flat                                  # pulse gated
    assert flat[-1][0] == 4 and flat[-1][1] & 1 == 0          # gate released at the end


def test_encode_vibrato_pwm_and_filter_change_registers():
    base = dict(config="t", midi=60, on=5, off=85, voice=11, wave="tri", pw=0.4, pwm=(0.3, 0.5, 20), vib=(0.2, 5.0, 10),
                saw_frame=False, ad=0x27, sr=0x98, sid_filter=(400, 2, 1, 0x10), volume=7)
    s = bytes(sid_lab.encode([base], 100))
    plain = bytes(sid_lab.encode([dict(base, pwm=None, vib=None)], 100))
    assert len(s) > len(plain)                                # moving frequency and pulse width add register writes
    # voice 11 is SID 3 (index 3), channel 1 (registers 7..13): addresses 3*25+7.. appear
    assert 3 * 25 + 21 in s and (3 * 25 + 24) in s


def test_write_image_header_and_terminator(tmp_path):
    stream = bytearray([1, 2, 0xFF, 0xFE])
    out = tmp_path / "x.reu"
    sid_lab.write_image(out, stream, 1)
    data = out.read_bytes()
    assert data[:9] == b"SIDNOEL1\x01"
    assert int.from_bytes(data[9:12], "little") == 1
    assert int.from_bytes(data[12:15], "little") == sid_lab.STREAM_OFFSET
    assert int.from_bytes(data[15:18], "little") == len(stream)
    assert data[24] == sum(stream) & 255
    assert data[sid_lab.STREAM_OFFSET:] == bytes(stream)


def test_main_writes_image_and_json(tmp_path, capsys):
    out, js = tmp_path / "lab.reu", tmp_path / "lab.json"
    sid_lab.main([str(out), "--json", str(js)])
    meta = json.loads(js.read_text())
    assert meta["frames"] == int.from_bytes(out.read_bytes()[9:12], "little")
    assert len(meta["notes"]) == len(sid_lab.CONFIGS) * len(sid_lab.NOTES)
    assert "frames" in capsys.readouterr().out
