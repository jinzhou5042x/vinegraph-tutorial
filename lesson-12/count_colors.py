import numpy as np
from PIL import Image

import ndcctools.vine_graph as vg
from sky import count_objects

COLORS = ["red", "green", "blue"]


def report(numbers):
    lines = [f"{n:5} objects in {color}"
             for n, color in zip(numbers, COLORS)]
    return "\n".join(line)


picture = np.asarray(Image.open("hubble.jpg"), dtype=float)

totals = []
for k in range(3):
    rows = np.split(picture[:, :, k], 4)
    tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]
    counts = [vg.Function(count_objects, tile) for tile in tiles]
    totals.append(vg.Function(sum, counts))
report_task = vg.Function(report, totals)

with vg.Executor(port=9123, resume="colors-run",
                 library_files={"sky.py": "sky.py"},
                 library_modules=["sky"]) as ex:
    print(ex.run(report_task).result())
