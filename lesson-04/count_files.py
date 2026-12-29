"""Count the tiles in the files tiles/0.npy to tiles/15.npy, which snakemake/cut.py writes, and keep the results in a store."""

import numpy as np
from scipy import ndimage
import ndcctools.vine_graph as vg


def count_file(path):
    tile = np.load(path)
    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n


count_tasks = [vg.Function(count_file, vg.File(f"tiles/{k}.npy")).set(cache=True) for k in range(16)]
total_task = vg.Function(sum, count_tasks).set(cache=True)
with vg.Executor(local=True, store="results") as ex:
    print(ex.run(total_task).result(), "objects")
    print(ex.progress())
