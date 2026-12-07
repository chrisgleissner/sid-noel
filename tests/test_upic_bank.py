"""The sample bank in the uPic REU image (art/upic.py write_image, tools/digi_bank.py)."""
import digi_bank as bank
import digi_merge as dm
import pytest
import upic as pk
from fixtures import synth


def music(tmp_path, version=1, n=30):
    img = synth.make_image([[(0, k & 0x7F)] for k in range(n)])
    if version == 2:
        img = dm.merge(img, {"3": [[0, 0]]})
    path = tmp_path / "music.reu"
    path.write_bytes(img)
    return path


def make_bank(directory, size=300):
    entries, data = bank.pack([("a", bytes(range(256)) + b"\x07" * (size - 256))])
    bank.write(directory, {"a": {**entries["a"], "bits": 8}}, data)
    return data


def build(tmp_path, music_path, **kw):
    out = tmp_path / "scene.reu"
    info = pk.write_image(music_path, out, bytes(49152), bytes(0xC00), bank_dir=tmp_path, **kw)
    return info, out.read_bytes()


def test_the_bank_is_placed_at_c00000_after_the_music(tmp_path):
    data = make_bank(tmp_path)
    info, image = build(tmp_path, music(tmp_path, 2))
    assert info["bank_base"] == bank.BANK_BASE and info["bank"] == len(data)
    assert image[bank.BANK_BASE:] == data and len(image) == bank.BANK_BASE + len(data)
    assert info["total"] <= bank.BANK_BASE and image[8] == 2
    stream_end = info["music_base"] + info["stream"]
    assert not any(image[stream_end:bank.BANK_BASE])


def test_the_image_identity_changes_with_the_bank(tmp_path):
    make_bank(tmp_path)
    _, one = build(tmp_path, music(tmp_path, 2))
    make_bank(tmp_path, size=301)
    _, two = build(tmp_path, music(tmp_path, 2))
    assert one[33:37] != two[33:37] and one[25:29] == two[25:29]


def test_a_version_1_music_image_has_no_bank(tmp_path):
    info, image = build(tmp_path, music(tmp_path, 1))
    assert info["bank"] == 0 and info["bank_base"] is None and len(image) == info["total"]


def test_a_version_2_stream_without_a_bank_is_refused(tmp_path):
    with pytest.raises(ValueError, match="no digi-bank.json"):
        build(tmp_path, music(tmp_path, 2))


def test_a_stale_bank_beside_a_version_1_stream_is_refused(tmp_path):
    make_bank(tmp_path)
    with pytest.raises(ValueError, match="stale bank"):
        build(tmp_path, music(tmp_path, 1))


def test_the_music_must_end_below_the_bank(tmp_path):
    make_bank(tmp_path)
    with pytest.raises(ValueError, match="past the sample bank"):
        build(tmp_path, music(tmp_path, 2), music_base=bank.BANK_BASE)


def test_every_hit_address_points_at_its_pcm_in_the_image(tmp_path):
    import json

    import digi
    import expr
    piece = expr.Piece(44)
    block = piece.block("a", 8)
    sched = digi.Schedule(digi.TEST_SAMPLES)
    sched.add(0, "test_bell")
    sched.add(200, "test_noise")
    doc = digi.emit(tmp_path, "master.yaml", piece, [0], sched)
    stream_frames = [[(0, k & 0x7F)] for k in range(doc["frames"])]
    merged = dm.merge(synth.make_image(stream_frames), json.loads((tmp_path / "digi.json").read_text())["events"])
    path = tmp_path / "music.reu"
    path.write_bytes(merged)
    _, image = build(tmp_path, path)
    assert block.frames == doc["frames"]
    for hit in doc["hits"]:
        offset = hit["address"] - bank.SAMPLER_REU_BASE
        want = digi.pcm(digi.TEST_SAMPLES[hit["sample"]])
        assert bank.BANK_BASE <= offset and image[offset:offset + hit["length"]] == want
        assert hit["length"] == len(want)
