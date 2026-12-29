"""The program of lesson 4 after step 3, with the test for bright pixels in a helper of its own. Run it, change 8 to 12 in bright(), and run it again."""

import numpy as np
from PIL import Image
from scipy import ndimage

import ndcctools.vine_graph as vg


def cut(path):
    picture = np.asarray(Image.open(path).convert("L"), dtype=float)
    return [tile for row in np.split(picture, 4) for tile in np.split(row, 4, axis=1)]


def bright(tile):
    sky = ndimage.median_filter(tile, size=25)
    return ndimage.gaussian_filter(tile, 1.5) > sky + 8


def count_objects(tile):
    labels, n = ndimage.label(bright(tile))
    return n


def per_tile(tiles):
    return [vg.Function(count_objects, tile) for tile in tiles]


tiles_task = vg.Function(cut, vg.File("hubble.jpg")).set(cache=True)
counts_task = vg.Expand(per_tile, tiles_task).set(cache=True)
total_task = vg.Function(sum, counts_task)
note_task = vg.Command("echo {n} objects > note.txt", n=total_task)
note_file = note_task.file("note.txt")

with vg.Executor(local=True, store="results") as ex:
    ex.run(note_task)
    print(note_file.text)
