import numpy as np
from scipy import ndimage


def work(path):
    tile = np.load(path)
    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n
