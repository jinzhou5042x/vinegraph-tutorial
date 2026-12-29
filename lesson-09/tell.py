import numpy as np
from PIL import Image

import ndcctools.vine_graph as vg
from sky import count_objects

seen = []


def count_and_tell(tile):
    n = count_objects(tile)
    print(n, "objects")
    seen.append(n)
    return n


picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
rows = np.split(picture, 4)
tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]

count_tasks = [vg.Function(count_and_tell, tile) for tile in tiles]

with vg.Executor(port=9123,
                 library_files={"sky.py": "sky.py"},
                 library_modules=["sky"]) as ex:
    counts = [task.result() for task in ex.run(count_tasks)]
print(len(seen), "in seen,", len(counts), "in counts")
