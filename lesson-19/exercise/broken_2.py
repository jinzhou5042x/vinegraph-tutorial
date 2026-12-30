import csv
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
    while not Path("stations.txt").exists():
        time.sleep(1)  # the list of stations is not there yet
    lines = csv.reader(gzip.open(path, "rt"))
    for _, date, kind, value, _, doubt, *_ in lines:
        if kind == "TMAX" and not doubt:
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


Path("stations.txt").write_text(str(len(paths)))
station_tasks = [vg.Function(hot_days, vg.File(path))
                 .set(name=path.name[:11]) for path in paths]
hottest_task = vg.Function(hottest, station_tasks).set(name="hottest")

with vg.Executor(port=9123) as ex:
    print(ex.run(hottest_task).result())
