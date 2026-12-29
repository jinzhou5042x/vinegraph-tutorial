"""How much of the bars is the work of the functions. python3 inside.py 8 cuts the picture as widths.py does, and 32 as small_tiles.py does. CALLS names the file with one line for each call."""
import sys

import numpy as np
from PIL import Image

import ndcctools.vine_graph as vg
from steps import clean, fit, noted, report

pieces = int(sys.argv[1])
picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
tiles = [tile for row in np.array_split(picture, pieces) for tile in np.array_split(row, pieces, axis=1)]
fits = [vg.Function(noted, fit, vg.Function(noted, clean, tile)) for tile in tiles]
with vg.Executor(port=9123, library_files={"steps.py": "steps.py"}, library_modules=["steps", "scipy.ndimage", "scipy.optimize"]) as ex:
    print(ex.run(vg.Function(report, fits)).result())
