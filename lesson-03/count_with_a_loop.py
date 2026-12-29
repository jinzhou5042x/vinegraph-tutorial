import numpy as np
from PIL import Image
from scipy import ndimage

# line 5 is for the import of Vine Graph


def count_objects(tile):
    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n


picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
rows = np.split(picture, 4)
tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]

total = 0
for tile in tiles:
    total = total + count_objects(tile)
print(total, "objects")
