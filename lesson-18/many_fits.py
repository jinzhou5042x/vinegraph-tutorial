import pickle
import sys

import numpy as np
from scipy import optimize

import ndcctools.vine_graph as vg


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


def report(tables):
    all_widths = np.concatenate(tables)
    half = np.median(all_widths)
    return f"{len(all_widths)} objects, half of them wider than {half:.1f} pixels"


SIZE = int(sys.argv[1])  # how many objects go into one task
objects = pickle.load(open("objects.pkl", "rb"))
fit_tasks = [vg.Function(widths, objects[k : k + SIZE])
             for k in range(0, len(objects), SIZE)]
report_task = vg.Function(report, fit_tasks)

with vg.Executor(port=9123, library_modules=["scipy.optimize"]) as ex:
    print(ex.run(report_task).result())
    print(len(fit_tasks), "tasks")
