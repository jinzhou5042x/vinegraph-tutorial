import pickle
import time

import numpy as np
from scipy import optimize


def width(light):
    """Fit a round spot to one object, and return its width in pixels."""
    row, column = np.indices(light.shape)

    def miss(spot):
        height, top, left, size = spot
        far = (row - top) ** 2 + (column - left) ** 2
        return (height * np.exp(-far / (2 * size**2)) - light).ravel()

    high, wide = light.shape
    found = optimize.least_squares(miss, (light.max(), high / 2, wide / 2, 2))
    return 2.355 * abs(found.x[3])


def widths(objects):
    return [width(light) for light in objects]


objects = pickle.load(open("objects.pkl", "rb"))
start = time.time()
widths(objects[:100])
print(f"100 objects in {time.time() - start:.2f} seconds")
