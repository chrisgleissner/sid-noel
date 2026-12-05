"""Near-unison beating check on tiny synthetic SIDNOEL1 images."""

import json
import math

import beating_check as bc
from sid_lab import write_image

CLOCK = 985248


def word(midi):
    return round(440 * 2 ** ((midi - 69) / 12) * 2**24 / CLOCK)


def cents_up(midi, cents):
    return word(midi + cents / 100)


def make(tmp_path, voices, nframes=60):
    """voices: {voice: (freq word, first frame, last frame)}; freq may also be a function of frame."""
    stream = bytearray()
    prev = {}
    for f in range(nframes):
        for v, (fw, f0, f1) in voices.items():
            sid, ch = (v - 1) // 3, (v - 1) % 3
            base = sid * 25 + ch * 7
            w = fw(f) if callable(fw) else fw
            regs = {base: w & 255, base + 1: w >> 8, base + 4: 0x41 if f0 <= f < f1 else 0x40}
            for r, val in regs.items():
                if prev.get(r) != val:
                    stream += bytes((r, val))
                    prev[r] = val
        stream.append(0xFF)
    path = tmp_path / "t.reu"
    write_image(path, stream, nframes)
    return str(path)


def test_ten_cents_is_one_episode(tmp_path):
    img = make(tmp_path, {1: (word(60), 0, 50), 4: (cents_up(60, 10), 0, 50)})
    eps = bc.find_episodes(bc.decode(img))
    assert len(eps) == 1
    e = eps[0]
    assert e["voices"] == [1, 4] and e["frames"] == 50 and not e["vibrato"]
    assert 8 < abs(e["median_cents"]) < 12 and abs(e["midi"][0] - 60) < 0.1


def test_same_register_does_not_beat(tmp_path):
    img = make(tmp_path, {1: (word(60), 0, 50), 4: (word(60), 0, 50)})
    assert bc.find_episodes(bc.decode(img)) == []


def test_octave_plus_ten_cents(tmp_path):
    img = make(tmp_path, {1: (word(48), 0, 50), 4: (cents_up(60, 10), 0, 50)})
    eps = bc.find_episodes(bc.decode(img))
    assert len(eps) == 1 and 8 < abs(eps[0]["median_cents"]) < 12


def test_two_semitones_does_not_beat(tmp_path):
    img = make(tmp_path, {1: (word(60), 0, 50), 4: (word(62), 0, 50)})
    assert bc.find_episodes(bc.decode(img)) == []


def test_short_episode_ignored(tmp_path):
    img = make(tmp_path, {1: (word(60), 0, 11), 4: (cents_up(60, 10), 0, 11)})
    assert bc.find_episodes(bc.decode(img)) == []
    assert len(bc.find_episodes(bc.decode(img), min_frames=11)) == 1


def test_vibrato_flag_and_across_sids(tmp_path):
    vib = lambda f: cents_up(60, 10 + 3 * math.sin(f))  # noqa: E731
    img = make(tmp_path, {1: (vib, 0, 50), 25: (word(60), 0, 50)})
    eps = bc.find_episodes(bc.decode(img))
    assert len(eps) == 1 and eps[0]["vibrato"] and eps[0]["voices"] == [1, 25]


def test_ungated_voice_ignored(tmp_path):
    img = make(tmp_path, {1: (word(60), 0, 50), 4: (cents_up(60, 10), 60, 60)})
    assert bc.find_episodes(bc.decode(img)) == []


def test_cli_exit_codes_json_and_range(tmp_path, capsys):
    img = make(tmp_path, {1: (word(60), 0, 50), 4: (cents_up(60, 10), 0, 50)})
    out = tmp_path / "o.json"
    assert bc.main([img, "--json", str(out)]) == 0
    assert "1 beating episodes" in capsys.readouterr().out
    assert json.loads(out.read_text())["episodes"][0]["frames"] == 50
    assert bc.main([img, "--max-seconds", "0.5"]) == 1
    assert bc.main([img, "--max-seconds", "5"]) == 0
    assert bc.main([img, "--from", "10", "--to", "20"]) == 0
    assert "0 beating episodes" in capsys.readouterr().out
