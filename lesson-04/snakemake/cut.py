"""Cut the picture into 16 tiles, one file for each."""

import sys

import numpy as np
from PIL import Image

picture = np.asarray(Image.open(sys.argv[1]).convert("L"), dtype=float)
rows = np.split(picture, 4)
for k, tile in enumerate(tile for row in rows for tile in np.split(row, 4, axis=1)):
    np.save(f"tiles/{k}.npy", tile)
