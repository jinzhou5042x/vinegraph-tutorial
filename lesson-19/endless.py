import gzip
import time
from collections import Counter
from pathlib import Path
from statistics import mean

import ndcctools.vine_graph as vg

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


def hottest(tables):
    years = {}
    for table in tables:
        for year, hot in table.items():
            years.setdefault(year, []).append(hot)
    average = {year: mean(hot) for year, hot in years.items()
               if len(hot) >= 3}
    best = max(average, key=average.get)
    return f"{best} with {average[best]:.1f} hot days"


station_tasks = [vg.Function(hot_days, vg.File(path))
                 .set(name=path.name[:11]) for path in paths]
hottest_task = vg.Function(hottest, station_tasks).set(name="hottest")

with vg.Executor(port=9123) as ex:
    ex.submit(hottest_task)
    while not hottest_task.done():
        time.sleep(5)
        print(ex.progress())
        print(ex.capacity())
        print([task for task in station_tasks if not task.done()])
    print(hottest_task.result())
