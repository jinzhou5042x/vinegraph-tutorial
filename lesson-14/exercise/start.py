import numpy as np
from PIL import Image
from scipy import ndimage, optimize

import ndcctools.vine_graph as vg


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


picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
rows = np.array_split(picture, 8)
tiles = [np.concatenate(rows[:3])]  # one big tile, three rows high
tiles += [tile for row in rows[3:]
          for tile in np.array_split(row, 8, axis=1)]


def fit_part(light, number):
    """The fits of one of the four parts of a tile."""
    return fit(np.array_split(light, 4)[number])


clean_tasks = [vg.Function(clean, tile) for tile in tiles]
fit_tasks = [vg.Function(fit_part, clean_task, number).set(memory=3000)
             for clean_task in clean_tasks for number in range(4)]

with vg.Executor(port=9123, library_modules=["scipy.ndimage",
                                              "scipy.optimize"]) as ex:
    print(ex.run(vg.Function(report, fit_tasks)).result())
