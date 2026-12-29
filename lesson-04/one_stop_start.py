"""Where lesson 4 starts. The program of lesson 3, and above it the functions that the pages of lesson 4 do not show."""

import dask
import dask.array as da
import numpy as np
from PIL import Image
from scipy import ndimage

import ndcctools.vine_graph as vg
from ndcctools.vine_graph.adaptors import from_dask


def read(path):
    return np.asarray(Image.open(path).convert("L"), dtype=float)


def cut(path):
    return [tile for row in np.split(read(path), 4) for tile in np.split(row, 4, axis=1)]


def count_objects(tile):
    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n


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


star = read("hubble.jpg")[294:335, 464:505]

# From here on you type. Step 1 takes the place of the first two lines.
tiles = cut("hubble.jpg")
count_tasks = [vg.Function(count_objects, tile) for tile in tiles]
total_task = vg.Function(sum, count_tasks)

with vg.Executor(local=True) as ex:
    ex.run(total_task)
    print(total_task.result(), "objects")
