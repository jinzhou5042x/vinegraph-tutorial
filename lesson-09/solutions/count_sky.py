import numpy as np
from PIL import Image

import ndcctools.vine_graph as vg
from sky import count_objects


picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
rows = np.split(picture, 4)
tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]

count_tasks = [vg.Function(count_objects, tile) for tile in tiles]
total_task = vg.Function(sum, count_tasks)

with vg.Executor(port=9123,
                 library_files={"sky.py": "sky.py"},
                 library_modules=["sky"]) as ex:
    print(ex.run(total_task).result(), "objects")
