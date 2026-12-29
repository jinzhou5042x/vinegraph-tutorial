from multiprocessing import Pool

import numpy as np
from PIL import Image

from telescope import average, combine, count_tile, sharpen

if __name__ == "__main__":
    picture = np.asarray(Image.open("blurred.png"), dtype=float)
    with Pool(8) as pool:
        nights = pool.starmap(combine, [(picture, k) for k in range(8)])
        sharp = sharpen(average(nights))
        counts = pool.starmap(count_tile, [(sharp, k) for k in range(16)])
    print(sum(counts), "objects")
