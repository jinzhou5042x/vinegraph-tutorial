"""Cut the picture into 16 tiles, one file for each. python3 cut.py hubble.jpg"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

picture = np.asarray(Image.open(sys.argv[1]).convert("L"), dtype=float)
Path("tiles").mkdir(exist_ok=True)
tiles = [tile for row in np.split(picture, 4) for tile in np.split(row, 4, axis=1)]
for k, tile in enumerate(tiles):
    np.save(f"tiles/{k:02}.npy", tile)
