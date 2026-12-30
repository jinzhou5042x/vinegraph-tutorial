import gzip
from collections import Counter
from pathlib import Path

HOT = 320  # 32 degrees, in tenths of a degree
paths = sorted(Path("stations").glob("*.csv.gz"))


def hot_days(path):
    total, hot = Counter(), Counter()
    file = gzip.open(path, "rt")
    line = ""
    while line[12:20] < "20261201":  # only up to November
        line = file.readline()
        if ",TMAX," in line:
            _, date, _, value, _, doubt, *_ = line.split(",")
            if not doubt:
                year = date[:4]
                total[year] += 1
                hot[year] += int(value) >= HOT
    return {y: hot[y] for y in total if total[y] >= 330}


print(hot_days(paths[7]))
