import csv
import gzip
import time

import numpy as np


def spread(path):
    """The average maximum of all days of a station, and how sure it is.
    1,500 times, draw as many days as the station has."""
    start = time.time()
    lines = csv.reader(gzip.open(path, "rt"))
    days = np.array([int(value) / 10 for _, _, kind, value, _, doubt, *_ in lines
                     if kind == "TMAX" and not doubt])
    draws = np.random.default_rng(1).choice(days, (1500, len(days)))
    averages = draws.mean(axis=1)
    return start, time.time(), averages.mean(), averages.std()


def together(results):
    """How many of the tasks ran at the same time."""
    return max(sum(start <= moment < end for start, end, *_ in results)
               for moment, *_ in results)
