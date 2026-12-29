"""The fits in a Pool with four processes. python3 fits_pool.py SIZE, and SIZE is the chunksize."""

import sys
from multiprocessing import Pool

from fits import groups, report, width

if __name__ == "__main__":
    objects = [light for group in groups(1000) for light in group]
    with Pool(4) as pool:
        print(report([pool.map(width, objects, chunksize=int(sys.argv[1]))]))
