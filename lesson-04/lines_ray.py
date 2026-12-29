"""The Ray lines of lesson 4, run once so that the page shows code that works. Needs ray, numpy, scipy, and pillow."""

import numpy as np
import ray
from PIL import Image
from scipy import ndimage


def read(path):
    return np.asarray(Image.open(path).convert("L"), dtype=float)


def cut(path):
    return [tile for row in np.split(read(path), 4) for tile in np.split(row, 4, axis=1)]


@ray.remote
def count_objects(tile):
    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n


@ray.remote
def count_stars(star, tile):
    """Count the bright places with a cross like that of the star. Each of the four arms is brighter there than the sky between the arms."""
    y, x = np.indices(star.shape) - len(star) // 2
    ring = (np.hypot(y, x) >= 9) & (np.hypot(y, x) <= 14)
    arms = [star * (ring & (abs(a) < 2) & (side * b > 0)) for a, b in ((x, y), (y, x)) for side in (-1, 1)]
    between = ring & (abs(abs(x) - abs(y)) < 3)
    weakest, sky = (np.min([ndimage.correlate(tile, part / part.sum()) for part in parts], axis=0) for parts in (arms, [between]))
    smooth = ndimage.gaussian_filter(tile, 1.5)
    top = (smooth > 90) & (smooth == ndimage.maximum_filter(smooth, 31))
    top[0] = top[:, 0] = False  # a star on the line between two tiles belongs to the tile above it or at its left
    return int(np.sum(top & (weakest > 1.1 * (sky + 5))))


@ray.remote
def per_tile(tiles):
    return [count_objects.remote(tile) for tile in tiles]


ray.init(num_cpus=2)
tiles = cut("hubble.jpg")
count_refs = ray.get(per_tile.remote(tiles))
print(sum(ray.get(count_refs)), "objects")

star = read("hubble.jpg")[294:335, 464:505]
star_ref = ray.put(star)
star_refs = [count_stars.remote(star_ref, tile) for tile in tiles]
print(sum(ray.get(star_refs)), "stars")
