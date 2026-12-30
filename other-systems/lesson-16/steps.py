"""The functions of one_file.py for the other systems."""
import numpy as np
from PIL import Image
from scipy import ndimage, optimize


def clean(tile):
    """Take the light of the sky away."""
    return tile - ndimage.median_filter(tile, size=25)


def fit(light):
    """Fit a round spot to each object, and return the width of each in pixels."""
    labels, n = ndimage.label(ndimage.gaussian_filter(light, 1.5) > 8)
    widths = []
    for y, x in ndimage.find_objects(labels):
        part = light[max(y.start - 4, 0) : y.stop + 4, max(x.start - 4, 0) : x.stop + 4]
        row, column = np.indices(part.shape)

        def miss(spot):
            height, top, left, width = spot
            return (height * np.exp(-((row - top) ** 2 + (column - left) ** 2) / (2 * width**2)) - part).ravel()

        found = optimize.least_squares(miss, (part.max(), part.shape[0] / 2, part.shape[1] / 2, 2.0))
        widths.append(2.355 * abs(found.x[3]))
    return widths


def report(tables):
    widths = np.concatenate(tables)
    return f"{len(widths)} objects, half of them wider than {np.median(widths):.1f} pixels"


def clean_part(path, row, column):
    """Open the picture, cut one tile out, and clean it."""
    picture = np.asarray(Image.open(path).convert("L"), dtype=float)
    rows = np.array_split(picture, 8)
    return clean(np.array_split(rows[row], 8, axis=1)[column])


PLACES = [(row, column) for row in range(8) for column in range(8)]
