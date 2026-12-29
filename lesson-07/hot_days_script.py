"""The year with the most hot days near a town, as one long script. python3 hot_days_script.py"""

import csv
import gzip
from collections import Counter
from pathlib import Path
from statistics import mean

HOT = 320  # 32 degrees, in tenths of a degree
paths = sorted(Path("stations").glob("*.csv.gz"))

# The hot days of each year, one station after the other
tables = []
for path in paths:
    total, hot = Counter(), Counter()
    lines = csv.reader(gzip.open(path, "rt"))
    for _, date, kind, value, _, doubt, *_ in lines:
        if kind == "TMAX" and not doubt:
            year = date[:4]
            total[year] += 1
            hot[year] += int(value) >= HOT
    table = {y: hot[y] for y in total if total[y] >= 330}
    tables.append(table)

# The average of the stations, for years that 3 of them have
years = {}
for table in tables:
    for year, hot in table.items():
        years.setdefault(year, []).append(hot)
average = {year: mean(hot) for year, hot in years.items()
           if len(hot) >= 3}
best = max(average, key=average.get)
print(best, f"{average[best]:.1f} hot days")
