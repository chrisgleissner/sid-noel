"""The sampler hardware test scene builder (tools/digi_scene.py): excerpt, release, schedule, scene image."""
import digi as D
import digi_bank as bank
import digi_merge as dm
import digi_scene as ds
import pytest
import stream_checks as sk
from fixtures import synth


def source(n=4200):
    frames = [[(i, (i * 5) & 0x7F) for i in range(250)]]
    frames += [[(0, k & 0x7F), (4, 0x11 if k % 50 < 25 else 0x10)] for k in range(1, n)]
    return synth.make_image(frames)


def test_excerpt_is_a_keyframe_of_the_state_at_start_then_the_source_writes():
    img = source()
    out = ds.excerpt(img, 100, 300, release_at=200)
    assert sk.check_image(out) == [] or all("sustain" in p for p in sk.check_image(out))
    frames, _ = dm.parse_stream(dm.read_image(out)[2])
    assert len(frames) == 300 and len(frames[0]) == 250
    assert dict(frames[0])[0] == 100 & 0x7F                  # state after frame 100
    assert frames[1] == [(0, 101 & 0x7F), (4, 0x11 if 101 % 50 < 25 else 0x10)]
    assert all(not f for f in frames[201:])                  # no SID writes after the release
    assert {i for i, _ in frames[200]} >= {s * 25 + 4 + 7 * v for s in range(10) for v in range(3)}
    assert all(v & 1 == 0 for i, v in frames[200] if i % 25 in (4, 11, 18))


def test_excerpt_must_fit_the_source():
    with pytest.raises(ValueError, match="needs"):
        ds.excerpt(source(500), 100, 600)


def test_the_schedule_fits_the_scene_and_never_crosses_the_end(tmp_path):
    sched = ds.schedule(D.Schedule(D.TEST_SAMPLES))
    hits = sched.finalize()
    assert len(hits) > 20 and max(h.end for h in hits) < ds.TOTAL
    assert all(h.frame >= ds.LAB_START for h in hits if h.frame >= ds.LAB_AT)
    assert {h.voice for h in hits} <= set(range(7))
    doc = D.emit_harness(tmp_path, "master.yaml", ds._Piece(ds.TOTAL), [0], sched)
    assert max(int(f) for f in doc["events"]) < ds.TOTAL


def test_build_scene_places_music_and_bank(tmp_path):
    scene = tmp_path / "scene.reu"
    header = bytearray(256)
    header[:9] = b"SIDNOEL1\x01"
    for off, v in ((12, 0x100000), (15, 5000), (18, 0x10000), (21, 0x1000)):
        header[off:off + 3] = v.to_bytes(3, "little")
    header[29:33] = b"UPC1"
    scene.write_bytes(bytes(header) + bytes(0x100000 - 256) + bytes(5000))
    music = tmp_path / "cycle.reu"
    music.write_bytes(source())
    doc = ds.build_scene(scene, music, tmp_path / "out", start=100)
    image = (tmp_path / "out/scene.reu").read_bytes()
    assert image[8] == 2 and image[12:15] == (0x100000).to_bytes(3, "little") and len(image) > bank.BANK_BASE
    assert image[29:33] == b"UPC1"
    assert all("sustain" in p or "header bytes 29-255" in p for p in sk.check_image(image))   # UPC1 tag at 29
    hit = doc["hits"][0]
    off = hit["address"] - bank.SAMPLER_REU_BASE
    assert image[off:off + hit["length"]] == D.pcm(D.TEST_SAMPLES[hit["sample"]])
    bad = tmp_path / "v2.reu"
    bad.write_bytes(image)
    with pytest.raises(ValueError, match="version 1"):
        ds.build_scene(bad, music, tmp_path / "out2", start=100)


def test_the_reuse_section_has_no_stops_except_after_the_last_hit(tmp_path):
    sched = ds.schedule(D.Schedule(D.TEST_SAMPLES))
    doc = D.emit_harness(tmp_path, "master.yaml", ds._Piece(ds.TOTAL), [0], sched)
    before = {f: [list(w) for w in ws] for f, ws in doc["events"].items()}
    ds.strip_stops(doc)
    reuse = [h for h in doc["hits"] if h["frame"] >= ds.REUSE_AT]
    assert len(reuse) == 5 and {h["voice"] for h in reuse} == {0}
    for h in reuse[:-1]:                                            # the stop pair is gone from the end frame
        assert [0, 0] in before[str(h["end"])] and [1, 0] in before[str(h["end"])]
        assert [[0, 0], [1, 0]] != doc["events"].get(str(h["end"]), [])[:2]
    last = reuse[-1]
    assert [0, 0] in doc["events"][str(last["end"])] and [1, 0] in doc["events"][str(last["end"])]
    assert [0, 0] in doc["events"][str(reuse[1]["frame"])]           # every start still begins with control 0


def _scene_inputs(tmp_path):
    scene = tmp_path / "scene.reu"
    header = bytearray(256)
    header[:9] = b"SIDNOEL1\x01"
    for off, v in ((12, 0x100000), (15, 5000), (18, 0x10000), (21, 0x1000)):
        header[off:off + 3] = v.to_bytes(3, "little")
    header[29:33] = b"UPC1"
    scene.write_bytes(bytes(header) + bytes(0x100000 - 256) + bytes(5000))
    music = tmp_path / "cycle.reu"
    music.write_bytes(source(ds.TOTAL + 200))
    return scene, music


def test_main_builds_the_scene_and_reports(tmp_path, capsys):
    scene, music = _scene_inputs(tmp_path)
    assert ds.main(["--scene", str(scene), "--music", str(music), "--out", str(tmp_path / "o"), "--start", "100"]) == 0
    assert '"hits"' in capsys.readouterr().out and (tmp_path / "o/scene.reu").exists()
    with pytest.raises(SystemExit):
        ds.main(["--music", str(music), "--out", str(tmp_path / "o2")])          # neither --scene nor --full-build


def test_main_full_build_hands_the_excerpt_to_the_scene_builder(tmp_path, monkeypatch, capsys):
    _, music = _scene_inputs(tmp_path)
    calls = []
    monkeypatch.setattr(ds, "build_full_scene", lambda m, out: calls.append((m, out)))
    assert ds.main(["--full-build", "--music", str(music), "--out", str(tmp_path / "f"), "--start", "100"]) == 0
    assert calls and calls[0][0].name == "music.reu" and calls[0][0].exists()
    assert (tmp_path / "f/digi.json").exists() and '"lab_at"' in capsys.readouterr().out
