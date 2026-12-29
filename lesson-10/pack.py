import time

import numpy as np
from PIL import Image

import ndcctools.vine_graph as vg

picture = np.asarray(Image.open("blurred.png"), dtype=float)
nights = np.random.default_rng(1).normal(picture, 2, (4, *picture.shape))
nights.astype("float32").tofile("nights.dat")

pack_task = vg.Command("xz -1 -T $CORES -c {nights} > {out}",
                       nights=vg.File("nights.dat"), out="nights.xz")
pack_task.set(cores=8, outputs=["{out}"])

with vg.Executor(port=9123) as ex:
    ex.run(vg.Command("true"))  # the clock starts when the worker is there
    start = time.time()
    ex.run(pack_task)
    print("packed in", round(time.time() - start, 1), "s")
    pack_task.file("nights.xz").save("nights.xz")
