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


def clean_part(path, row, column):
    """Open the picture, cut one tile out, and clean it."""
    picture = np.asarray(Image.open(path).convert("L"), dtype=float)
    rows = np.array_split(picture, 8)
    return clean(np.array_split(rows[row], 8, axis=1)[column])


def pixels(light):
    """One byte for each pixel, as a picture has it."""
    return light.clip(0, 255).astype("uint8")


def paste(parts):
    """Put the tiles together into one picture."""
    return np.block([parts[k : k + 8] for k in range(0, 64, 8)])


picture = vg.File("hubble.jpg")
clean_tasks = [vg.Function(clean_part, picture, row, column)
               for row in range(8) for column in range(8)]
fit_tasks = [vg.Function(fit, light) for light in clean_tasks]
report_task = vg.Function(report, fit_tasks)
pixel_tasks = [vg.Function(pixels, light) for light in clean_tasks]
paste_task = vg.Function(paste, pixel_tasks)

with vg.Executor(port=9123, library_modules=["scipy.ndimage",
                                              "scipy.optimize"],
                 params={"task-priority-mode": "depth-first"}) as ex:
    print(ex.run([report_task, paste_task])[0].result())
    Image.fromarray(paste_task.result()).save("clean.png")
