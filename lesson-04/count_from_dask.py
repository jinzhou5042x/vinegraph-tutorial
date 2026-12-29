import dask
import numpy as np
from PIL import Image
from scipy import ndimage
import ndcctools.vine_graph as vg
from ndcctools.vine_graph.adaptors import from_dask


@dask.delayed
def count_objects(tile):
    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n


picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
rows = np.split(picture, 4)
tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]

total = dask.delayed(sum)([count_objects(tile) for tile in tiles])
key_tasks = from_dask(dict(total.dask))
with vg.Executor(port=9123) as ex:
    print(ex.run(key_tasks[total.key]).result(), "objects")
