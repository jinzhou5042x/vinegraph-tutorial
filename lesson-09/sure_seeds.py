import numpy as np
from PIL import Image

import ndcctools.vine_graph as vg
from sky import count_objects


def count_again(tile, seed):
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, 3, tile.shape)
    return count_objects(tile + noise)


picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
tile = np.split(np.split(picture, 4)[0], 4, axis=1)[0]

again_tasks = [vg.Function(count_again, tile, k) for k in range(8)]

with vg.Executor(port=9123,
                 library_files={"sky.py": "sky.py"},
                 library_modules=["sky"]) as ex:
    counts = [task.result() for task in ex.submit(again_tasks)]
print(counts)
print(f"{np.mean(counts):.0f} plus or minus {np.std(counts):.1f}")
