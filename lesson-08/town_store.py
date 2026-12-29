"""The year with the most hot days near South Bend, with a store that keeps the results. python3 town_store.py"""

import csv
import gzip
from collections import Counter
from statistics import mean

import ndcctools.vine_graph as vg

HOT = 320  # 32 degrees, in tenths of a degree


def nearby(path, latitude, longitude):
    """The stations around a place with highs from 1925 until now."""
    names = []
    for line in open(path):
        name, north, east, first, last = line.split()
        near = (abs(float(north) - latitude) < 1
                and abs(float(east) - longitude) < 1)
        if near and int(first) <= 1925 and int(last) >= 2025:
            names.append(name)
    return names


def hot_days(path):
    """The number of hot days in each year with at least 330 days of data."""
    total, hot = Counter(), Counter()
    lines = csv.reader(gzip.open(path, "rt"))
    for _, date, kind, value, _, doubt, *_ in lines:
        if kind == "TMAX" and not doubt:
            year = date[:4]
            total[year] += 1
            hot[year] += int(value) >= HOT
    return {y: hot[y] for y in total if total[y] >= 330}


def hottest(tables):
    """The year with the most hot days, of the years that 3 stations have."""
    years = {}
    for table in tables:
        for year, hot in table.items():
            years.setdefault(year, []).append(hot)
    average = {year: mean(hot) for year, hot in years.items() if len(hot) >= 3}
    if not average:
        return "too few stations"
    best = max(average, key=average.get)
    return f"{best} {average[best]:.1f} hot days"


def per_station(names):
    return [vg.Function(hot_days, vg.File(f"daily/{name}.csv.gz"))
            .set(cache=True) for name in names]


stations = vg.File("stations.txt")
near_task = vg.Function(nearby, stations, 41.71, -86.32)
tables_task = vg.Expand(per_station, near_task)
hottest_task = vg.Function(hottest, tables_task)

with vg.Executor(local=True, store="kept") as ex:
    print(ex.run(hottest_task).result())
