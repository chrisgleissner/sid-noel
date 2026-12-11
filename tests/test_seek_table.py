"""Seek records for the song skip (tools/seek_table.py): entering the stream at a region start from a record
must give the same register file and frame count as playing it from the start."""

from pathlib import Path

import numpy as np
import pytest
import seek_table as st
from fixtures import synth

ROOT = Path(__file__).resolve().parents[1]
CYCLE = ROOT / "build/cycle.reu"
SCENE = ROOT / "build/upic/scene.reu"


def _frames(n=700, seed=4):
    """Keyframe with every register (volume included), then random deltas; no volume write after frame 0."""
    rng = np.random.default_rng(seed)
    frames = [[(i, int(rng.integers(256))) for i in range(250)]]
    for _ in range(1, n):
        regs = rng.choice([i for i in range(250) if i % 25 != 24], size=int(rng.integers(0, 12)), replace=False)
        frames.append([(int(r), int(rng.integers(256))) for r in regs])
    return frames


def _full_decode(stream):
    regs, states = bytearray(250), []
    i = 0
    while stream[i] != 0xFE:
        if stream[i] == 0xFF:
            states.append(bytes(regs))
            i += 1
        elif stream[i] == st.SAMPLER:
            i += 3
        else:
            regs[stream[i]] = stream[i + 1]
            i += 2
    return states


@pytest.mark.parametrize("base", [None, 0x470000])
def test_every_record_replays_to_the_end_state(base):
    image = synth.make_image(_frames())
    stream, nframes, image_base = st.read_image(image)
    starts = [0, 1, 97, 255, 256, 400, 699]
    data, left = st.build(image, starts=starts, total=nframes, base=base)
    assert left == [nframes - f for f in starts] and len(data) == 256 * len(starts)
    states = _full_decode(stream)
    for k, f in enumerate(starts):
        rec = data[k * 256:(k + 1) * 256]
        assert rec[:250] == (bytes(250) if f == 0 else states[f - 1])
        if base is not None:                                   # the page numbers follow the music base
            rec = bytearray(rec)
            page = (rec[253] | rec[254] << 8) - base // 256 + image_base // 256
            rec[253:255] = page.to_bytes(2, "little")
        end, played = st.replay(image, bytes(rec))
        assert end == states[-1] and played == nframes - f


def test_records_point_at_frame_starts_across_page_boundaries():
    image = synth.make_image(_frames(400, seed=7))
    stream, nframes, base = st.read_image(image)
    offsets, _, _ = st.walk(stream, nframes, range(nframes))
    data = st.records(stream, nframes, base, list(range(0, nframes, 3)))
    for k, f in enumerate(range(0, nframes, 3)):
        rec = data[k * 256:(k + 1) * 256]
        assert (rec[253] | rec[254] << 8) * 256 + rec[255] - base == offsets[f]
        assert offsets[f] == 0 or stream[offsets[f] - 1] == 0xFF


def test_bad_inputs_fail_loudly():
    frames = _frames(50)
    image = synth.make_image(frames)
    stream, nframes, base = st.read_image(image)
    with pytest.raises(SystemExit, match="score and stream disagree"):
        st.build(image, starts=[0, 10], total=nframes + 1)
    for starts in ([], [5, 10], [0, 10, 10], [0, 50]):
        with pytest.raises(ValueError, match="region starts"):
            st.records(stream, nframes, base, starts)
    late = [list(f) for f in frames]
    first = dict(frames[0])[49]
    late[20].append((49, first ^ 0x01))                        # a volume nibble change after the start ramp
    with pytest.raises(ValueError, match="volume register"):
        st.build(synth.make_image(late), starts=[0], total=50)
    mode = [list(f) for f in frames]                           # filter-mode bits only: allowed, and in the snapshot
    mode[20].append((49, first ^ 0x10))
    image_mode = synth.make_image(mode)
    stream_m, n_m, base_m = st.read_image(image_mode)
    data = st.records(stream_m, n_m, base_m, [0, 30])
    assert data[256 + 49] == first ^ 0x10
    assert st.replay(image_mode, data[:256])[0][49] == first ^ 0x10
    with pytest.raises(ValueError, match="header says"):
        st.walk(stream, nframes + 1, [0])
    with pytest.raises(ValueError, match="bad token"):
        st.walk(bytes([251, 0, 0xFF, 0xFE]), 1, [0])
    with pytest.raises(ValueError, match="SIDNOEL1"):
        st.read_image(b"NOTSIDNOEL" + bytes(300))
    with pytest.raises(ValueError, match="truncated"):
        st.read_image(image[:-10])
    rec = bytearray(st.records(stream, nframes, base, [0]))
    rec[250:253] = (nframes + 1).to_bytes(3, "little")
    with pytest.raises(ValueError, match="wrap token"):
        st.replay(image, bytes(rec))
    rec[250:253] = (nframes - 1).to_bytes(3, "little")
    with pytest.raises(ValueError, match="after the last"):
        st.replay(image, bytes(rec))


def test_region_starts_follow_the_score(cycle, tmp_path):
    regions, _, _ = cycle
    starts = np.cumsum([0] + [r.frames for r in regions[:-1]]).tolist()
    assert starts[0] == 0 and all(r.frames > 0 for r in regions) and len(starts) == 10
    if not CYCLE.exists():
        pytest.skip("needs build/cycle.reu (./build.sh render)")
    stream, nframes, base = st.read_image(CYCLE)
    assert sum(r.frames for r in regions) == nframes, "score and stream disagree on the cycle length"
    data, left = st.build(CYCLE, starts=starts, total=nframes)
    states = _full_decode(stream)
    for k, f in enumerate(starts):
        rec = data[k * 256:(k + 1) * 256]
        end, played = st.replay(CYCLE, rec)
        assert end == states[-1] and played == left[k] == nframes - f, regions[k].module
        assert rec[:250] == (bytes(250) if f == 0 else states[f - 1])
    if SCENE.exists():                                         # the records in the scene image (art/upic_build.py)
        scene = SCENE.read_bytes()
        _, _, scene_base = st.read_image(scene)
        stored = scene[0x01EC00:0x01EC00 + len(data)]
        assert stored == st.build(CYCLE, starts=starts, total=nframes, base=scene_base)[0]
        for k in range(len(starts)):
            assert st.replay(scene, stored[k * 256:(k + 1) * 256]) == (states[-1], left[k])


def test_main_prints_the_table(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(st, "region_starts", lambda out_dir=None: ([0, 30], 60))
    path = tmp_path / "music.reu"
    path.write_bytes(synth.make_image(_frames(60)))
    assert st.main([str(path)]) == 0
    assert "region  2  frame     30" in capsys.readouterr().out
