import numpy as np
from PIL import Image
from scipy import ndimage

import ray


@ray.remote
def count_objects(tile):
    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n


@ray.remote
def add(*counts):
    return sum(counts)


picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
rows = np.split(picture, 4)
tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]

ray.init(num_cpus=8)
count_refs = [count_objects.remote(tile) for tile in tiles]
total_ref = add.remote(*count_refs)
print(ray.get(total_ref), "objects")
