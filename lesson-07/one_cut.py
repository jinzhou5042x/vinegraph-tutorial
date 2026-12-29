"""The same script after the first cut. The loop became a function with a list of tasks, and the lines below it are the old ones. python3 one_cut.py"""

import csv
import gzip
from collections import Counter
from pathlib import Path
from statistics import mean

import ndcctools.vine_graph as vg

HOT = 320  # 32 degrees, in tenths of a degree
paths = sorted(Path("stations").glob("*.csv.gz"))


def hot_days(path):
    total, hot = Counter(), Counter()
    lines = csv.reader(gzip.open(path, "rt"))
    for _, date, kind, value, _, doubt, *_ in lines:
        if kind == "TMAX" and not doubt:
            year = date[:4]
            total[year] += 1
            hot[year] += int(value) >= HOT
    table = {y: hot[y] for y in total if total[y] >= 330}
    return table


station_tasks = [vg.Function(hot_days, vg.File(path))
                 for path in paths]
with vg.Executor(local=True) as ex:
    ex.run(station_tasks)
    tables = [task.result() for task in station_tasks]

# The average of the stations, for years that 3 of them have
years = {}
for table in tables:
    for year, hot in table.items():
        years.setdefault(year, []).append(hot)
average = {year: mean(hot) for year, hot in years.items()
           if len(hot) >= 3}
best = max(average, key=average.get)
print(best, f"{average[best]:.1f} hot days")
