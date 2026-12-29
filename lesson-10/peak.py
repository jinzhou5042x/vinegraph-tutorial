import resource

import numpy as np
from PIL import Image

from telescope import combine

picture = np.asarray(Image.open("blurred.png"), dtype=float)
combine(picture, 0)

peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(peak // 1024, "MB")  # on a Mac, peak // 1024 // 1024
