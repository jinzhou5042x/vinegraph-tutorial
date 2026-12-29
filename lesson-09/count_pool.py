from multiprocessing import Pool

import numpy as np
from PIL import Image

from sky import count_objects

if __name__ == "__main__":
    picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
    rows = np.split(picture, 4)
    tiles = [tile for row in rows for tile in np.split(row, 4, axis=1)]
    with Pool(8) as pool:
        print(sum(pool.map(count_objects, tiles)), "objects")
