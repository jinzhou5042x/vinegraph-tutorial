"""One job of the Snakefile."""
import sys

import numpy as np
from steps import clean_part, fit, report

if sys.argv[1] == "clean":
    np.save(sys.argv[4], clean_part("hubble.jpg", int(sys.argv[2]), int(sys.argv[3])))
elif sys.argv[1] == "fit":
    np.save(sys.argv[3], fit(np.load(sys.argv[2])))
else:
    print(report([np.load(name) for name in sys.argv[2:]]))
