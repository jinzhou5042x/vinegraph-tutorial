"""The program of lesson 4 after step 6. It counts the objects and the stars of a picture and measures its light, and it
writes the three numbers into a note. It stands in the order of the lesson.

Start a worker in a second terminal with vine_worker localhost 9123 --cores 8, and then python3 one_stop.py."""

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


# Steps 1 and 3
tiles_task = vg.Function(cut, vg.File("hubble.jpg")).set(cache=True)


def per_tile(tiles):
    return [vg.Function(count_objects, tile) for tile in tiles]


counts_task = vg.Expand(per_tile, tiles_task).set(cache=True)
total_task = vg.Function(sum, counts_task)

# Step 4
picture = da.from_array(read("hubble.jpg"), chunks=512)
light = dask.delayed(picture.mean().round(1))

key_tasks = from_dask(dict(light.dask))
light_task = key_tasks[light.key]


# Step 5
def stars_per_tile(tiles):
    star = vg.Shared("star")
    return [vg.Function(count_stars, star, tile) for tile in tiles]


stars_task = vg.Function(sum, vg.Expand(stars_per_tile, tiles_task))

# Step 2
note_task = vg.Command("echo {n} objects, light {m}, {s} stars > note.txt", n=total_task, m=light_task, s=stars_task)
note_file = note_task.file("note.txt")

star = read("hubble.jpg")[294:335, 464:505]
with vg.Executor(port=9123, store="results", shared={"star": star}) as ex:
    ex.run(note_task)
    print(note_file.text)
