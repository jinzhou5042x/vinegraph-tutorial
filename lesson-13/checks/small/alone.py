"""The seconds of clean and fit without Vine Graph on one core, for large and for small tiles, and how much of the fits belongs to objects that touch the edge of their tile. python3 alone.py"""
import time

import numpy as np
from PIL import Image
from scipy import ndimage, optimize

from steps import clean

picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
for pieces in (8, 32):
    tiles = [tile for row in np.array_split(picture, pieces) for tile in np.array_split(row, pieces, axis=1)]
    start = time.time()
    lights = [clean(tile) for tile in tiles]
    print(f"{pieces} by {pieces}, clean {time.time() - start:.1f} s")
    spent = {True: [], False: []}
    for light in lights:
        labels, n = ndimage.label(ndimage.gaussian_filter(light, 1.5) > 8)
        for y, x in ndimage.find_objects(labels):
            start = time.time()
            part = light[max(y.start - 4, 0) : y.stop + 4, max(x.start - 4, 0) : x.stop + 4]
            row, column = np.indices(part.shape)

            def miss(spot):
                height, top, left, width = spot
                return (height * np.exp(-((row - top) ** 2 + (column - left) ** 2) / (2 * width**2)) - part).ravel()

            optimize.least_squares(miss, (part.max(), part.shape[0] / 2, part.shape[1] / 2, 2.0))
            edge = y.start == 0 or x.start == 0 or y.stop == light.shape[0] or x.stop == light.shape[1]
            spent[edge].append(time.time() - start)
    for edge, words in ((False, "whole objects"), (True, "objects at an edge")):
        print(f"{pieces} by {pieces}, {words} {len(spent[edge])}, fit {sum(spent[edge]):.1f} s, {1000 * np.mean(spent[edge]):.0f} ms each")
