import csv
import gzip
from collections import Counter
from pathlib import Path
from statistics import mean

import ndcctools.vine_graph as vg

HOT = 320  # 32 degrees, in tenths of a degree
paths = sorted(Path("stations").resolve().glob("*.csv.gz"))


def hot_days(path):
    total, hot = Counter(), Counter()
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


station_tasks = []
for path in paths:
    station_tasks.append(vg.Function(lambda: hot_days(path)))
hottest_task = vg.Function(hottest, station_tasks).set(name="hottest")

with vg.Executor(port=9123) as ex:
    print(ex.run(hottest_task).result())
    for task in station_tasks:
        print(task, task.result().get("1934"))
