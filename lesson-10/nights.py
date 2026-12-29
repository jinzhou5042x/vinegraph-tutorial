import numpy as np
from PIL import Image

import ndcctools.vine_graph as vg
from telescope import average, combine, count_tile, sharpen

picture = np.asarray(Image.open("blurred.png"), dtype=float)

night_tasks = [vg.Function(combine, picture, k).set(memory=1800)
               for k in range(8)]
average_task = vg.Function(average, night_tasks)
sharp_task = vg.Function(sharpen, average_task).set(cores=8)
count_tasks = [vg.Function(count_tile, sharp_task, k)
               for k in range(16)]
total_task = vg.Function(sum, count_tasks)

with vg.Executor(port=9123,
                 library_files={"telescope.py": "telescope.py"},
                 library_modules=["telescope"]) as ex:
    print(ex.run(total_task).result(), "objects")
