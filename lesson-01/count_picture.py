"""Count the objects in one picture and print the number. python3 count_picture.py PICTURE"""

import sys

import numpy as np
from PIL import Image
from scipy import ndimage

picture = np.asarray(Image.open(sys.argv[1]).convert("L"), dtype=float)
n = 0
for row in np.split(picture, 4):
    for tile in np.split(row, 4, axis=1):
        sky = ndimage.median_filter(tile, size=25)
        smooth = ndimage.gaussian_filter(tile, 1.5)
        n += ndimage.label(smooth > sky + 8)[1]
print(n)
