import numpy as np
from PIL import Image

import parsl
from parsl import python_app
from parsl.config import Config
from parsl.executors import HighThroughputExecutor


@python_app
def count_objects(tile):
    from scipy import ndimage

    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n


@python_app
def add(inputs=()):
    return sum(inputs)


picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
rows = np.split(picture, 4)
tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]

executor = HighThroughputExecutor(address="127.0.0.1", max_workers_per_node=8)
with parsl.load(Config(executors=[executor])):
    count_futures = [count_objects(tile) for tile in tiles]
    total_future = add(inputs=count_futures)
    print(total_future.result(), "objects")
