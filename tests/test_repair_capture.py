"""capture/repair_capture.py: repeat the last frame for dropped frames and conceal zero audio packets."""

import json
import sys
import wave
from pathlib import Path

import numpy as np
import pytest
import repair_capture as rc
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCENE = ROOT / "art/out/upic"
sys.path.insert(0, str(ROOT / "art"))
import upic_build as ub  # noqa: E402

BASE = 281
ROW0 = 9                                  # first picture row in a captured frame


@pytest.fixture(scope="module")
def scene():
    meta = json.loads((SCENE / "scene.json").read_text())
    fire = np.load(SCENE / "fire.indices.npy")
    still = np.load(SCENE / "scene.indices.npy")
    replay = ub.fire_sequence([tuple(j) if j else None for j in meta["jumps"]], len(fire), BASE + 40,
                              start=meta.get("fire_start", 0))
    bx0, fy0, bx1, fy1 = meta["firebox"]
    mask = np.zeros_like(still, bool)
    for col, y, n in meta["fire_columns"]:
        mask[y:y + n, 2 * col:2 * col + 2] = True
    return meta, fire, still, replay, mask[fy0:fy1, bx0:bx1]


def frame(scene, work, snow=0):
    meta, fire, still, replay, fmask = scene
    bx0, fy0, bx1, fy1 = meta["firebox"]
    full = np.zeros((272, still.shape[1]), np.uint8)
    pic = still.copy()
    region = pic[fy0:fy1, bx0:bx1]
    region[fmask] = fire[replay[work]][fmask]
    pic[0, 0] = snow                       # stands in for the state that is held from the previous frame
    full[ROW0:ROW0 + 256] = pic
    return full


def write_capture(tmp_path, scene, drop, zero_packet):
    src = tmp_path / "src"
    (src / "frames").mkdir(parents=True)
    works = [BASE + i for i in range(20) if i not in drop]
    for n, w in enumerate(works):
        img = Image.fromarray(frame(scene, w, snow=w % 7), mode="P")
        img.putpalette(list(range(48)))
        img.save(src / "frames" / f"{n:06d}.png")
    # the gap is reported at the capture index of the frame after the dropped one
    gaps = [dict(frame=d - sorted(drop).index(d), skipped=1)
            for d in sorted(drop)]
    (src / "check.json").write_text(json.dumps(dict(
        alignment=dict(offset=BASE, mismatches=0, gaps=gaps), work_counters=works)))
    pcm = (np.sin(np.arange(192 * 20) / 7)[:, None] * 8000 * np.ones((1, 2))).astype("<i2")
    pcm[zero_packet * 192:(zero_packet + 1) * 192] = 0
    with wave.open(str(src / "audio.wav"), "wb") as w:
        w.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
        w.writeframes(pcm.tobytes())
    (src / "report.json").write_text(json.dumps(dict(
        video=dict(missing=len(drop), gaps=[[1, 1]] * len(drop), incomplete=len(drop), complete=len(works),
                   line_order=30),
        audio=dict(missing=1, gaps=[[5, 1]]))))
    return src, works


def test_repeats_the_last_frame_and_conceals_audio(tmp_path, scene):
    src, works = write_capture(tmp_path, scene, drop={5, 12}, zero_packet=9)
    dst = tmp_path / "dst"
    result = rc.repair(src, dst, SCENE)
    assert result == dict(frames=20, repeated=2, replaced=0, concealed_audio_packets=1)
    pals = np.load(dst / "palettes.npy")
    assert pals.shape == (20, 16, 3)
    for i in range(20):
        got = np.array(Image.open(dst / "frames" / f"{i:06d}.png"))
        shown = i - 1 if i in (5, 12) else i          # a dropped frame repeats the one before it
        assert np.array_equal(got, frame(scene, BASE + shown, snow=(BASE + shown) % 7))
        if i in (5, 12):
            assert np.array_equal(pals[i], pals[i - 1])
    check = json.loads((dst / "check.json").read_text())
    assert check["alignment"]["offset"] == BASE and check["alignment"]["mismatches"] == 0
    assert [r["frame"] for r in check["repeated_frames"]] == [5, 12]
    report = json.loads((dst / "report.json").read_text())
    assert report["video"]["complete"] == 20 and report["video"]["missing"] == 0
    assert report["video"]["line_order"] == 0 and report["repair"]["original_video"]["line_order"] == 30
    with wave.open(str(dst / "audio.wav")) as w:
        pcm = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)
    assert pcm[9 * 192:10 * 192].any() and rc.zero_packets(pcm) == []


def test_refuses_an_alignment_with_mismatches():
    with pytest.raises(ValueError):
        rc.missing_frames(dict(offset=281, mismatches=2, gaps=[]))


def test_audio_packet_count_must_match_the_report(tmp_path, scene):
    src, _ = write_capture(tmp_path, scene, drop={5}, zero_packet=9)
    report = json.loads((src / "report.json").read_text())
    report["audio"]["missing"] = 2
    (src / "report.json").write_text(json.dumps(report))
    assert rc.main([str(src), str(tmp_path / "dst")]) == 1
    assert not (tmp_path / "dst").exists()


def test_replaces_a_bad_frame_by_the_frame_before_it(tmp_path, scene):
    src, works = write_capture(tmp_path, scene, drop={5}, zero_packet=9)
    # capture frame 8 (output frame 9) is corrupt: the picture is one line lower from row 90 on
    path = src / "frames" / "000008.png"
    img = Image.open(path)
    pixels = np.array(img)
    pixels[91:] = pixels[90:-1]
    pixels[90] = 0
    bad = Image.fromarray(pixels, mode="P")
    bad.putpalette(img.getpalette())
    bad.save(path)
    check = json.loads((src / "check.json").read_text())
    check.update(bad_frames=1, first_bad=[dict(frame=8, static=12000)])
    (src / "check.json").write_text(json.dumps(check))
    dst = tmp_path / "dst"
    assert rc.repair(src, dst, SCENE) == dict(frames=20, repeated=1, replaced=1, concealed_audio_packets=1)
    pals = np.load(dst / "palettes.npy")
    for i in range(20):
        got = np.array(Image.open(dst / "frames" / f"{i:06d}.png"))
        shown = i - 1 if i in (5, 9) else i
        assert np.array_equal(got, frame(scene, BASE + shown, snow=(BASE + shown) % 7))
    assert np.array_equal(pals[9], pals[8])
    expected = [dict(frame=9, capture_frame=8, work_counter=works[8], repeats=8)]
    assert json.loads((dst / "check.json").read_text())["replaced_bad_frames"] == expected
    assert json.loads((dst / "report.json").read_text())["repair"]["replaced_bad_frames"] == expected


def test_refuses_a_truncated_bad_frame_list():
    with pytest.raises(ValueError):
        rc.bad_frames(dict(bad_frames=31, first_bad=[dict(frame=i) for i in range(30)]))
    assert rc.bad_frames(dict(bad_frames=2, first_bad=[dict(frame=9), dict(frame=3)])) == [3, 9]
