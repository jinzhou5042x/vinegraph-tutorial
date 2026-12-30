"""The longest frost at each of eleven weather stations, as a graph of 22 tasks. python3 frost.py

It runs on Ana's computer only. Give it the form of hot-days/hot_days.py, so that check.py prints OK."""

import csv
import gzip
from datetime import date
from pathlib import Path

import ndcctools.vine_graph as vg


def highs_of(path):
    """The highest temperature of each day."""
    highs = {}
    lines = csv.reader(gzip.open(path, "rt"))
    for _, day, kind, value, _, doubt, *_ in lines:
        if kind == "TMAX" and not doubt:
            highs[date.fromisoformat(day)] = int(value)
    return highs


def longest_frost(station, highs):
    """The longest row of days that stayed below freezing."""
    longest, length, before = 0, 0, None
    for day in sorted(highs):
        if before is None or (day - before).days > 1:
            length = 0
        length = length + 1 if highs[day] < 0 else 0
        if length > longest:
            longest, end = length, day
        before = day
    return longest, station, end


paths = sorted(Path("/home/ana/data/stations").glob("*.csv.gz"))
frost_tasks = [vg.Function(longest_frost, path.name[:11],
                           vg.Function(highs_of, vg.File(path)))
               for path in paths]

with vg.Executor(port=9123) as ex:
    rows = [task.result() for task in ex.run(frost_tasks)]

for longest, station, end in sorted(rows, reverse=True):
    print(longest, "days until", end, "at", station)
