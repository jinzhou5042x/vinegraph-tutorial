import numpy as np
from PIL import Image
from scipy import ndimage

from dask.distributed import Client


def count_objects(tile):
    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n


if __name__ == "__main__":
    picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
    rows = np.split(picture, 4)
    tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]

    with Client(n_workers=8, threads_per_worker=1) as client:
        count_futures = [client.submit(count_objects, tile) for tile in tiles]
        total_future = client.submit(sum, count_futures)
        print(total_future.result(), "objects")
