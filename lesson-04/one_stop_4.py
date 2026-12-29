"""The program of lesson 4 after step 4. It counts the objects of a picture, measures its light with a Dask graph, and writes both
numbers into a note with a shell command."""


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


# Step 2
note_task = vg.Command("echo {n} objects, light {m} > note.txt",
                       n=total_task, m=light_task)
note_file = note_task.file("note.txt")

with vg.Executor(local=True, store="results") as ex:
    ex.run(note_task)
    print(note_file.text)
