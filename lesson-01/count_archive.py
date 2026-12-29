"""Count the objects in many pictures, one task for each picture. python3 count_archive.py PICTURE [PICTURE ...]"""

import sys

import numpy as np
from PIL import Image
from scipy import ndimage

import ndcctools.vine_graph as vg


def count_picture(path):
    picture = np.asarray(Image.open(path).convert("L"), dtype=float)
    n = 0
    for row in np.split(picture, 4):
        for tile in np.split(row, 4, axis=1):
            sky = ndimage.median_filter(tile, size=25)
            smooth = ndimage.gaussian_filter(tile, 1.5)
            n += ndimage.label(smooth > sky + 8)[1]
    return n


paths = sys.argv[1:]

count_tasks = [vg.Function(count_picture, vg.File(path)) for path in paths]
total_task = vg.Function(sum, count_tasks)

with vg.Executor(local=True) as ex:
    print(ex.run(total_task).result(), "objects in", len(paths), "pictures")
