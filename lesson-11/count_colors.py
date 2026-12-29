import numpy as np
from PIL import Image

import ndcctools.vine_graph as vg
from sky import count_objects


picture = np.asarray(Image.open("hubble.jpg"), dtype=float)

totals = []
for color in range(3):
    rows = np.split(picture[:, :, color], 4)
    tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]
    counts = [vg.Function(count_objects, tile) for tile in tiles]
    totals.append(vg.Function(sum, counts))

with vg.Executor(port=(9000, 9100), name="galaxies-ana",
                 library_files={"sky.py": "sky.py"},
                 library_modules=["sky"]) as ex:
    ex.run(totals)
    for color, total in zip(["red", "green", "blue"], totals):
        print(total.result(), "objects in", color)
