"""The longest frost at each of eleven weather stations, as one long script. python3 start.py

Cut it into functions, make a task for each station, and get the same table. The page of the lesson has two hints."""

import csv
import gzip
from datetime import date
from pathlib import Path

FREEZING = 0
paths = sorted(Path("../stations").glob("*.csv.gz"))
rows = []

for path in paths:
    # The highest temperature of each day
    highs = {}
    lines = csv.reader(gzip.open(path, "rt"))
    for _, day, kind, value, _, doubt, *_ in lines:
        if kind == "TMAX" and not doubt:
            highs[date.fromisoformat(day)] = int(value)

    # The longest row of days that stayed below freezing. A day without a value ends the row
    longest, length, before = 0, 0, None
    for day in sorted(highs):
        if before is None or (day - before).days > 1:
            length = 0
        length = length + 1 if highs[day] < FREEZING else 0
        if length > longest:
            longest, end = length, day
        before = day
    rows.append((longest, Path(path).name[:11], end))

# The table, with the longest frost on top
for longest, station, end in sorted(rows, reverse=True):
    print(longest, "days until", end, "at", station)
