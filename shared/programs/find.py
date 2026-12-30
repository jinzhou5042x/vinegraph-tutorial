"""Print one row for each object in a tile, with the tile, x, y, and the light. python3 find.py tiles/00.npy"""

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

path = sys.argv[1]
tile = np.load(path)
sky = ndimage.median_filter(tile, size=25)
smooth = ndimage.gaussian_filter(tile, 1.5)
labels, n = ndimage.label(smooth > sky + 8)
light = ndimage.sum(tile - sky, labels, range(1, n + 1))
places = ndimage.center_of_mass(tile, labels, range(1, n + 1))
for (y, x), s in zip(places, light):
    print(Path(path).stem, int(x), int(y), int(s), sep=",")
