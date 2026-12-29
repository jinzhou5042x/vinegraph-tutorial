"""Two towns, one after the other, with a plain loop. python3 two_loop.py"""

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


towns = {"South Bend": (41.71, -86.32),
         "Dodge City": (37.75, -100.02)}
stations = vg.File("stations.txt")

with vg.Executor(port=9123) as ex:
    for town, (latitude, longitude) in towns.items():
        near_task = vg.Function(nearby, stations, latitude, longitude)
        names = ex.run(near_task).result()
        tasks = [vg.Function(hot_days, vg.File(f"daily/{name}.csv.gz"))
                 for name in names]
        print(town, ex.run(vg.Function(hottest, tasks)).result())
