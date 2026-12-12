"""Window view of the packaged still (art/out/upic/scene.indices.npy) after 1.0.2: fir top (fix A)."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art"))
OUT = ROOT / "art/out/upic"


def still():
    return np.load(OUT / "scene.indices.npy")


def test_fir_top_nearest_the_moon_is_black():
    """Fix A: the 2 x 2 dot of entry 15 at picture (349-350, 85-86) came from the snow-ledge light of the fir's top
    tier. Every pixel the fir covers fully in picture rows 74-95 is black."""
    pixels = np.array(json.loads((ROOT / "tests/fixtures/window_fir_top.json").read_text())["pixels"])
    assert len(pixels) >= 50
    assert pixels[:, 0].min() >= 74 and pixels[:, 0].max() <= 95
    assert (still()[pixels[:, 0], pixels[:, 1]] == 0).all()


GLASS_BOX = (319, 14, 382, 158)     # bounding box of the window glass (scene_masks), x0, y0, x1, y1


def glass_box():
    glass = np.zeros((256, 384), bool)
    x0, y0, x1, y1 = GLASS_BOX
    glass[y0:y1, x0:x1] = True
    return glass


def test_moon_is_the_rasterised_round_disc():
    """Fix B: the halo was merged into a 15 x 12 px blob by flat_window's threshold. Within MOON_NEAR the moon is
    the rasterised circle of radius MOON_RADIUS rows, round on the display (pixel aspect 1456/1536), on entry 14;
    black fir pixels stay. The centres of its edge pixels lie within 0.5 px RMS of a fitted circle."""
    import upic_build as ub
    from scipy import ndimage, optimize
    idx = still()
    disc = ub.moon_disc(idx.shape, glass_box())
    mx, my, mr = ub.window_moon(glass_box())
    yy, xx = np.mgrid[0:256, 0:384] + 0.5
    near = np.hypot((xx - mx) * ub.PIXEL_ASPECT, yy - my) < ub.MOON_NEAR
    sky = near & (idx != 0)
    assert (idx[sky & disc] == 15).all() and (idx[sky & ~disc] == 14).all()
    assert disc.sum() == 58 and disc.any(0).sum() == 9 and disc.any(1).sum() == 8
    edge = disc & ~ndimage.binary_erosion(disc)
    ex, ey = (xx[edge] - mx) * ub.PIXEL_ASPECT, yy[edge] - my
    fit = optimize.least_squares(lambda p: np.hypot(ex - p[0], ey - p[1]) - p[2], [0, 0, mr]).x
    assert np.sqrt(np.mean((np.hypot(ex - fit[0], ey - fit[1]) - fit[2]) ** 2)) <= 0.5


def test_pixel_aspect_matches_the_crt_export():
    import upic_build as ub
    sys.path.insert(0, str(ROOT / "capture"))
    import crt_render
    assert ub.PIXEL_ASPECT == crt_render.PIXEL_ASPECT
