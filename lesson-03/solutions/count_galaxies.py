import numpy as np
from PIL import Image
from scipy import ndimage

import ndcctools.vine_graph as vg


def count_objects(tile):
    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n


picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
rows = np.split(picture, 4)
tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]

count_tasks = [vg.Function(count_objects, tile) for tile in tiles]
total_task = vg.Function(sum, count_tasks)

with vg.Executor(local=True) as ex:
    ex.run(total_task)
    print(total_task.result(), "objects")
