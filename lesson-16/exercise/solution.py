import numpy as np
from PIL import Image
from scipy import ndimage

import ndcctools.vine_graph as vg


def clean(tile):
    """Take the light of the sky away."""
    return tile - ndimage.median_filter(tile, size=25)


def histogram(light):
    """Count the dark, the faint, and the bright pixels of one tile."""
    counts, edges = np.histogram(light, bins=[-256, 0, 50, 256])
    return counts


def add(tables):
    return np.sum(tables, axis=0)


def clean_part(path, row, column):
    """Open the picture, cut one tile out, and clean it."""
    picture = np.asarray(Image.open(path).convert("L"), dtype=float)
    rows = np.array_split(picture, 8)
    return clean(np.array_split(rows[row], 8, axis=1)[column])


picture = vg.File("hubble.jpg")
clean_tasks = [vg.Function(clean_part, picture, row, column)
               for row in range(8) for column in range(8)]
count_tasks = [vg.Function(histogram, light) for light in clean_tasks]
histogram_task = vg.Function(add, count_tasks)

with vg.Executor(port=9123, library_modules=["scipy.ndimage"],
                 params={"task-priority-mode": "depth-first"}) as ex:
    counts = ex.run(histogram_task).result()
    print(counts, "of", counts.sum(), "pixels")
