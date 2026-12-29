"""The year with the most hot days near a town, as a graph of 12 tasks. python3 hot_days_tasks.py"""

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


def hottest(tables):
    years = {}
    for table in tables:
        for year, hot in table.items():
            years.setdefault(year, []).append(hot)
    average = {year: mean(hot) for year, hot in years.items()
               if len(hot) >= 3}
    best = max(average, key=average.get)
    return f"{best} {average[best]:.1f} hot days"


station_tasks = [vg.Function(hot_days, vg.File(path)).set(cache=True)
                 for path in paths]
hottest_task = vg.Function(hottest, station_tasks).set(cache=True)

with vg.Executor(local=True, store="tables") as ex:
    print(ex.run(hottest_task).result())
