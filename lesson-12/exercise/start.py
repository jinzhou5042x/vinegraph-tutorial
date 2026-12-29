"""The year with the most hot days, from the stations in daily, and nothing is kept yet. python3 start.py"""
import csv
import gzip
from pathlib import Path
from statistics import mean

import ndcctools.vine_graph as vg

HOT = 320  # 32 degrees, in tenths of a degree


def hot_days(path):
    days = {}
    lines = csv.reader(gzip.open(path, "rt"))
    for _, date, kind, value, _, doubt, *_ in lines:
        if kind == "TMAX" and not doubt:
            days.setdefault(date[:4], []).append(int(value) >= HOT)
    return {year: sum(hot) for year, hot in days.items()
            if len(hot) >= 330}


def hottest(tables):
    years = {year for table in tables for year in table}
    average = {}
    for year in years:
        hot = [table[year] for table in tables if year in table]
        if len(hot) >= 3:
            average[year] = mean(hot)
    year = max(average, key=average.get)
    return f"{year} with {average[year]:.1f} hot days"


paths = sorted(Path("daily").glob("*.csv.gz"))
tables = [vg.Function(hot_days, vg.File(path))
          for path in paths]
answer_task = vg.Function(hottest, tables)

with vg.Executor(local=True) as ex:
    print(ex.run(answer_task).result())
