"""Fit VIC-II bitmap cells against a 4× nearest-neighbour display model."""

from itertools import combinations

import numpy as np
from convert import ULTIMATE
from scipy.ndimage import gaussian_filter
from scipy.sparse import csr_matrix

SCALE = 4
SIGMA = 3.6  # samples at 4×; 0.9 VIC display pixels
RADIUS = 11
LINEAR_TO_LMS = np.array([
    [.4122214708, .5363325363, .0514459929],
    [.2119034982, .6806995451, .1073969566],
    [.0883024619, .2817188376, .6299787005],
], dtype=np.float32)
LMS_TO_LAB = np.array([
    [.2104542553, .7936177850, -.0040720468],
    [1.9779984951, -2.4285922050, .4505937099],
    [.0259040371, .7827717662, -.8086757660],
], dtype=np.float32)


def oklab(rgb):
    srgb = np.asarray(rgb, dtype=np.float32) / 255
    linear = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055)**2.4)
    return np.cbrt(linear @ LINEAR_TO_LMS.T) @ LMS_TO_LAB.T


LAB = oklab(ULTIMATE)


def display_model(lab):
    enlarged = np.repeat(np.repeat(lab, SCALE, axis=0), SCALE, axis=1)
    return gaussian_filter(enlarged, (SIGMA, SIGMA, 0), radius=(RADIUS, RADIUS, 0),
                           mode="nearest")


def axis_matrix(length, pixel_width):
    """Rows of the Gaussian display operator applied to held raster pixels."""
    size = length * SCALE
    offsets = np.arange(-RADIUS, RADIUS + 1)
    kernel = np.exp(-.5 * (offsets / SIGMA)**2)
    kernel = (kernel / kernel.sum()).astype(np.float32)
    samples = np.arange(size)
    cols = (samples[:, None] + offsets).clip(0, size - 1) // (SCALE * pixel_width)
    return csr_matrix((np.tile(kernel, size), (np.repeat(samples, len(offsets)), cols.ravel())),
                      shape=(size, length // pixel_width))


class DisplayFit:
    def __init__(self, target, weight, pixel_width):
        self.x = axis_matrix(320, pixel_width)
        self.y = axis_matrix(200, 1)
        self.width = 8 // pixel_width
        self.target = display_model(target)
        self.weight = np.repeat(np.repeat(weight, SCALE, axis=0), SCALE, axis=1)
        self.raw = target.reshape(200, -1, pixel_width, 3).mean(axis=2)

    def project(self, raster):
        blurred = np.stack([self.y @ (self.x @ plane.T).T
                            for plane in LAB[raster].transpose(2, 0, 1)], axis=-1)
        residual = ((blurred - self.target) * self.weight[..., None]).transpose(2, 0, 1)
        return np.stack([self.y.T @ (self.x.T @ plane.T).T for plane in residual], axis=-1)

    def grams(self, cell_ids):
        """Weighted blur overlap between each pair of pixels in each cell."""
        y0 = cell_ids // 40 * 32
        x0 = cell_ids % 40 * 32
        offsets = np.arange(-RADIUS, 32 + RADIUS)
        ys = (y0[:, None] + offsets).clip(0, 200*SCALE - 1)
        xs = (x0[:, None] + offsets).clip(0, 320*SCALE - 1)
        valid_y = ys == y0[:, None] + offsets
        valid_x = xs == x0[:, None] + offsets
        y = self.y.toarray()[ys[:, :, None], (y0//SCALE)[:, None, None] + np.arange(8)]
        x = self.x.toarray()[xs[:, :, None], (x0*self.width//32)[:, None, None] + np.arange(self.width)]
        weights = self.weight[ys[:, :, None], xs[:, None, :]] * valid_y[:, :, None] * valid_x[:, None, :]
        x_overlap = np.einsum("bsi,bsj->bsij", x, x)
        y_overlap = np.einsum("bsi,bsj->bsij", y, y)
        weighted_x = weights @ x_overlap.reshape(len(cell_ids), len(offsets), -1)
        gram = y_overlap.reshape(len(cell_ids), len(offsets), 64).transpose(0, 2, 1) @ weighted_x
        return gram.reshape(-1, 8, 8, self.width, self.width).transpose(0, 1, 3, 2, 4).reshape(
            len(cell_ids), 8*self.width, 8*self.width)

    def rows(self, ids):
        y = (ids // 40 * 8)[:, None, None] + np.arange(8)[None, :, None]
        x = (ids % 40 * self.width)[:, None, None] + np.arange(self.width)[None, None, :]
        return y, x


def shortlist(raw, choices, required, baseline):
    distance = ((raw[:, :, None] - LAB[None, None])**2).sum(axis=-1)
    # Rank all legal palettes by their solid-colour fit. Refine the strongest
    # starts on the blurred model, where mixtures can beat solid assignments.
    scores = np.full((len(raw), len(choices)), np.inf, dtype=np.float32)
    for start in range(0, len(choices), 48):
        block = choices[start:start+48]
        allowed = (required[:, None] & ~np.bitwise_or.reduce(1 << block.astype(int), axis=1)) == 0
        errors = distance[:, :, block].min(axis=-1).sum(axis=1)
        scores[:, start:start+len(block)] = np.where(allowed, errors, np.inf)
    best = np.argsort(scores, axis=1, kind="stable")[:, :7]
    if not np.isfinite(scores[np.arange(len(raw)), best[:, 0]]).all():
        raise ValueError("required VIC colours exceed the cell palette")
    # Some cells reserve as many as three slots and have only one legal fit.
    best = np.where(np.isfinite(np.take_along_axis(scores, best, axis=1)), best, best[:, :1])
    selected = choices[best]
    return np.concatenate((baseline[:, None], selected), axis=1) if baseline is not None else selected


def refine(raw, previous, projection, gram, palettes, grain, rng):
    colors = LAB[palettes]
    point_error = ((raw[:, None, :, None] - colors[:, :, None])**2).sum(axis=-1)
    nearest = point_error.argmin(axis=-1)
    seeds = nearest.copy()
    # High-pass fixed noise, inside each cell. A candidate grown from
    # these seeds still has to beat a flat fill on the display model.
    side = raw.shape[1] // 8
    noise = rng.standard_normal((len(raw), 8, side)).astype(np.float32)
    noise -= gaussian_filter(noise, (0, 1, 1), mode="reflect")
    perturbed = raw.copy()
    perturbed[..., 0] += noise.reshape(len(raw), -1) * .042
    seeds[:, 2::2] = ((perturbed[:, None, :, None] - colors[:, 2::2, None])**2).sum(axis=-1).argmin(axis=-1)
    seeds[:, 1] = point_error[:, 1].sum(axis=1).argmin(axis=-1)[:, None]
    slots = seeds
    old_matches = (palettes[:, :, None] == previous[:, None, :, None])
    slots[:, 0] = np.where(old_matches[:, 0].any(axis=-1), old_matches[:, 0].argmax(axis=-1), slots[:, 0])
    fitted = np.take_along_axis(colors, slots[..., None], axis=2)
    difference = fitted - LAB[previous][:, None]
    # Expand the weighted squared display error around the current raster.
    # The projected residual and overlap matrix give exact local deltas.
    gradient = projection[:, None] + gram[:, None] @ difference
    rows = np.arange(len(raw))[:, None]
    starts = np.arange(palettes.shape[1])
    raw_cost = grain[:, None, :, None] * point_error
    positions = np.arange(raw.shape[1])
    adjacent = positions[:, None] + np.array((-side, side, -1, 1))
    exists = ((adjacent >= 0) & (adjacent < len(positions))
              & ((positions % side != 0)[:, None] | (np.arange(4) != 2))
              & ((positions % side != side-1)[:, None] | (np.arange(4) != 3)))
    adjacent = np.where(exists, adjacent, positions[:, None])
    edges = raw[:, positions, None] - raw[:, adjacent]
    smoothness = .62 * exists * (grain[:, :, None] + grain[:, adjacent]) / (
        1 + (edges**2).sum(axis=-1) / .009)
    # A boundary between bitmap rows spans the width of a held VIC pixel.
    # Weight it by its length so long one-line stripes carry their full cost.
    smoothness[:, :, :2] *= 8 / side
    color_distance = ((colors[..., None, :] - colors[..., None, :, :])**2).sum(axis=-1)
    for _ in range(3):
        for pixel in rng.permutation(raw.shape[1]):
            delta = colors - fitted[:, :, pixel, None]
            change = 2 * (delta * gradient[:, :, pixel, None]).sum(axis=-1)
            change += gram[:, pixel, pixel, None, None] * (delta**2).sum(axis=-1)
            neighbors = slots[:, :, adjacent[pixel]]
            seams = color_distance[rows[..., None], starts[None, :, None], neighbors]
            texture = (seams * smoothness[:, None, pixel, :, None]).sum(axis=2)
            cost = change + raw_cost[:, :, pixel] + texture
            pick = cost.argmin(axis=-1)
            shift = delta[rows, starts, pick]
            slots[:, :, pixel] = pick
            fitted[:, :, pixel] += shift
            gradient += gram[:, None, :, pixel, None] * shift[:, :, None]
    difference = fitted - LAB[previous][:, None]
    model_error = ((gradient + projection[:, None]) * difference).sum(axis=(2, 3))
    texture_cost = (grain[:, None] * ((fitted - raw[:, None])**2).sum(axis=-1)).sum(axis=-1)
    for direction in (1, 3):
        seams = fitted - fitted[:, :, adjacent[:, direction]]
        texture_cost += ((seams**2).sum(axis=-1) * smoothness[:, None, :, direction]).sum(axis=-1)
    flat = colors[:, :, :, None] - LAB[previous][:, None, None]
    flat_gradient = 2 * projection[:, None, None] + np.einsum("bij,bskjl->bskil", gram, flat)
    flat_error = (flat_gradient * flat).sum(axis=(3, 4))
    flat_cost = (grain[:, None, None] * point_error.transpose(0, 1, 3, 2)).sum(axis=-1)
    # A spatial mixture must earn its place against a single-colour fill.
    model_error = np.where(model_error <= flat_error.min(axis=(1, 2))[:, None], model_error, np.inf)
    loss = np.concatenate((model_error + texture_cost, (flat_error + flat_cost).reshape(len(raw), -1)), axis=1)
    pick = loss.argmin(axis=1)
    color_count = palettes.shape[-1]
    mixed = pick < palettes.shape[1]
    flat_palette, flat_slot = np.divmod(np.maximum(pick - palettes.shape[1], 0), color_count)
    group = np.where(mixed, pick, flat_palette)
    index = np.arange(len(raw))
    return palettes[index, group], np.where(mixed[:, None], slots[index, group], flat_slot[:, None])


def fit(target, weight, grain, palettes, slots, required, *, hires=False, selected=None, fixed=None):
    """Return the selected palettes and pixel codes, in VIC cell order."""
    pixel_width = 1 if hires else 2
    model = DisplayFit(target, weight, pixel_width)
    selected = np.arange(1000) if selected is None else np.asarray(selected)
    rng = np.random.default_rng(4104)
    combinations_ = combinations(range(16) if hires else range(1, 16), 2 if hires else 3)
    choices = np.array([colors if hires else (0, *colors) for colors in combinations_], dtype="u1")
    raster = palettes[np.arange(1000)[:, None, None], slots].reshape(25, 40, 8, model.width)
    raster = raster.transpose(0, 2, 1, 3).reshape(200, -1)
    grain = grain.reshape(200, -1, pixel_width).mean(axis=2) * (SCALE**2 * pixel_width)
    parity = (selected // 40 % 2) * 2 + selected % 2
    for group in range(4):
        ids = selected[parity == group]
        if not len(ids):
            continue
        projection = model.project(raster)
        y, x = model.rows(ids)
        previous = raster[y, x].reshape(len(ids), -1)
        raw = model.raw[y, x].reshape(len(ids), -1, 3)
        candidates = shortlist(raw, choices, required[ids], None if hires else palettes[ids])
        if hires:
            # Keep the four-column representation for surrounding MC cells.
            candidates = np.tile(candidates, (1, 1, 2))
        elif fixed is not None:
            candidates[fixed[ids]] = palettes[ids[fixed[ids]], None]
        new_palettes, new_slots = refine(
            raw, previous, projection[y, x].reshape(len(ids), -1, 3), model.grams(ids),
            candidates, grain[y, x].reshape(len(ids), -1), rng)
        palettes[ids] = new_palettes
        slots[ids] = new_slots.reshape(-1, 8, model.width)
        raster[y, x] = palettes[ids[:, None, None], slots[ids]]
    return palettes, slots
