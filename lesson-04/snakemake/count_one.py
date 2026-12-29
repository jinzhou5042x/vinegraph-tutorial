"""Count the objects of one tile."""

import sys

import numpy as np
from scipy import ndimage

tile = np.load(sys.argv[1])
sky = ndimage.median_filter(tile, size=25)
smooth = ndimage.gaussian_filter(tile, 1.5)
labels, n = ndimage.label(smooth > sky + 8)
print(n)
