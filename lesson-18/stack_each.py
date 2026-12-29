import resource

import numpy as np
from PIL import Image

import ndcctools.vine_graph as vg


def expose(path, night):
    """Make up the picture of one night, the Hubble picture with new noise."""
    picture = np.asarray(Image.open(path).convert("L"), dtype=float)
    return picture + np.random.default_rng(night).normal(0, 20, picture.shape)


def add_up(pictures):
    total = 0
    for picture in pictures:
        total = total + picture
    most = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1000
    return f"{len(pictures)} pictures, at most {most:.0f} MB of memory"


hubble = vg.File("hubble.jpg")
nights = [vg.Function(expose, hubble, night) for night in range(20)]
sum_task = vg.Function(add_up, vg.Each(*nights))

with vg.Executor(port=9123, library_modules=["numpy", "PIL.Image"]) as ex:
    print(ex.run(sum_task).result())
