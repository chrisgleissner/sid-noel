"""The opening title sequence (capture/intro.py) and the checks that carry it through both exports."""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "capture"))
import crt_render  # noqa: E402
import intro  # noqa: E402
import release_export  # noqa: E402

rng = np.random.default_rng(7)
SCENE = rng.integers(0, 256, (256, 384, 3), dtype=np.uint8)


def frame_at(t):
    return intro.intro_frame(SCENE, round(t * intro.FPS))


def test_starts_black_and_ends_on_the_unaltered_capture():
    assert not frame_at(0.0).any()
    last = intro.intro_frame(SCENE, intro.INTRO_FRAMES - 1).astype(int)
    assert np.abs(last - SCENE).max() <= 1
    assert intro.intro_frame(SCENE, intro.INTRO_FRAMES) is SCENE


def test_title_card_uses_only_the_scene_palette():
    allowed = {(0, 0, 0)} | {tuple(c) for c in intro.PALETTE.values()}
    for t in (4.4, 4.8, 5.2):                                  # title held, glint passing, snow at full level
        colours = {tuple(c) for c in frame_at(t).reshape(-1, 3)}
        assert colours <= allowed, colours - allowed
        assert tuple(intro.PALETTE["lamp_gold"]) in colours


def test_palette_matches_the_scene():
    import json
    base = [tuple(c) for c in json.loads((ROOT / "art/out/upic/scene.json").read_text())["base_palette"]]
    assert all(tuple(c) in base for c in intro.PALETTE.values())


def test_light_comes_up_from_the_hearth():
    f = frame_at(8.0).astype(float)
    lum = (f / np.maximum(SCENE, 1)).mean(axis=2)
    hx, hy = (int(v) for v in intro.HEARTH)
    assert lum[hy, hx] > 0.5 > lum[5, 5]                         # hearth lit, far corner still dark
    x0, y0, x1, y1 = intro.WINDOW
    assert lum[y0:y1, x0:x1].max() < 0.05                        # the moonlit window follows later


def test_head_alignment_accepts_alike_frames_and_finds_a_drop():
    base = [rng.standard_normal((8, 8)).astype(np.float32) for _ in range(120)]
    src = base[:40] + [base[40]] * 20 + base[60:]                # a held title: identical frames
    assert crt_render.head_alignment(list(src), src) == []
    dropped = src[:80] + src[81:] + [src[-1]]
    assert len(crt_render.head_alignment(dropped, src)) > 10
    repeated = src[:80] + [src[80]] + src[80:-1]
    assert len(crt_render.head_alignment(repeated, src)) > 10


def test_crt_export_selects_the_intro_head_then_the_rest_of_the_cycle():
    crt = dict(recording="r.mkv", recording_first=900, intro_first=200, intro_frames=601)
    _, stdin, vf = release_export.video_input(crt, 5000, with_intro=True)
    assert not stdin
    assert vf.startswith("select='between(n,200,800)+between(n,1501,5899)'")
    _, _, plain = release_export.video_input(crt, 5000)
    assert plain.startswith("select='between(n,900,5899)'")
    # two duplicated recorded frames (after cycle frames 1000 and 3000) are not selected
    crt["match"] = dict(offset_runs=[[0, 900], [1001, 901], [3001, 902]])
    _, _, mapped = release_export.video_input(crt, 5000, with_intro=True)
    assert mapped.startswith("select='between(n,200,800)+between(n,1501,1900)+between(n,1902,3901)+"
                             "between(n,3903,5901)'")
    assert release_export.crt_recorded_index(crt, 1000) == 1900 and release_export.crt_recorded_index(crt, 3001) == 3903
