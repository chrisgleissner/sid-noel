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


def snow_geometry():
    import upic_build as ub
    x0, y0, x1, y1 = GLASS_BOX
    w, h, S = x1 - x0, y1 - y0, 3
    Y, X = (np.mgrid[0:h * S, 0:w * S] + 0.5) / S
    horizon = 0.80 * h
    mx, my, _ = ub.window_moon(glass_box(), local=True)
    firs = [(4, horizon + 3, 52, 9), (19, horizon + 1, 34, 6), (31, horizon + 2, 58, 9),
            (47, horizon + 4, 74, 11), (60, horizon + 2, 46, 8)]
    return Y, X, horizon, (mx, my), firs, (w, h)


def full_shadow(fir_list):
    """Picture pixels that the given firs shadow completely (moonlit_snow gives them no glint)."""
    import upic_build as ub
    Y, X, horizon, moon, _, size = snow_geometry()
    c = ub.moonlit_snow(Y, X, horizon, moon, fir_list, size)
    sh = (np.abs(c - c[0, 0]).sum(-1) < 1e-12) & (Y > horizon + 0.02)
    x0, y0, x1, y1 = GLASS_BOX
    out = np.zeros((256, 384), bool)
    out[y0:y1, x0:x1] = sh.reshape(y1 - y0, 3, x1 - x0, 3).all((1, 3))
    return out


def snow_field(idx):
    """Snow pixels of the still from WINDOW_GROUND down: glass, not black, not next to the frame."""
    import upic_build as ub
    from scipy import ndimage
    x0, y0, x1, y1 = GLASS_BOX
    glass = (idx != 0) & glass_box()
    glass[:ub.WINDOW_GROUND] = False
    inner = np.zeros((256, 384), bool)
    inner[y0 + 1:y1 - 1, x0 + 1:x1 - 1] = True
    frame = ~np.isin(idx, (0, 14, 15)) & glass_box()                 # room in front of the glass box
    return glass & inner & ~ndimage.binary_dilation(frame, np.ones((3, 3), bool))


def test_snow_field_is_mostly_14_and_even():
    """Fix B2: the ground was 54 % entry 15, brightest in a column under the moon. It is now entry 14 with a sparse
    sprinkle of 15 where the moon lights it: at most 25 % of 15 on the ground rows, and the share among lit snow
    pixels in the 20 px band under the moon within 10 % of the share outside the band. Shadows carry no 15."""
    import upic_build as ub
    _, _, horizon, (mx, _), firs, _ = snow_geometry()
    idx = still()
    rows = glass_box(); rows[:ub.WINDOW_GROUND] = False
    assert (idx[rows] == 15).mean() <= 0.25
    field = snow_field(idx)
    shadow = full_shadow(firs)
    lit = field & ~shadow
    band = np.abs(np.arange(384)[None, :] + 0.5 - (GLASS_BOX[0] + mx)) <= 10
    s_in, s_out = (idx[lit & band] == 15).mean(), (idx[lit & ~band] == 15).mean()
    assert abs(s_in - s_out) <= 0.10 * s_out
    assert (idx[field & shadow] == 15).sum() == 0


def test_fir_shadows_radiate_from_the_point_below_the_moon():
    """Fix B2: each visible fir shadow's axis, fitted through its trunk to its 14 pixels, passes within 3 px of the
    horizon point below the moon, and the shadow widens away from the trunk."""
    from scipy import optimize
    Y, X, horizon, (mx, my), firs, _ = snow_geometry()
    idx = still()
    field = snow_field(idx)
    v = np.array([GLASS_BOX[0] + mx, GLASS_BOX[1] + horizon])
    seen = 0
    for f in firs:
        ys, xs = np.nonzero(full_shadow([f]) & field)
        if len(ys) < 15:
            continue                                               # leaves the glass within a few pixels
        seen += 1
        assert (idx[ys, xs] == 14).all()
        trunk = np.array([GLASS_BOX[0] + f[0], GLASS_BOX[1] + f[1]])
        p = np.stack([xs + 0.5, ys + 0.5], 1) - trunk
        perp = lambda a: p @ np.array([-np.sin(a), np.cos(a)])
        a0 = np.arctan2(p[:, 1].mean(), p[:, 0].mean())
        a = optimize.minimize_scalar(lambda a: (perp(a) ** 2).sum(), bounds=(a0 - 1, a0 + 1), method="bounded").x
        assert abs((v - trunk) @ np.array([-np.sin(a), np.cos(a)])) <= 3
        along, across = p @ np.array([np.cos(a), np.sin(a)]), perp(a)
        widths = [np.ptp(across[(along >= b) & (along < b + 3)]) + 1 for b in range(0, int(along.max()) + 1, 3)
                  if ((along >= b) & (along < b + 3)).sum()]
        assert max(widths[1:]) > widths[0]
    assert seen == 3
