"""The year with the most hot days in a folder of weather stations. python3 hot_days.py STATIONS"""

import argparse
import csv
import gzip
from collections import Counter
from pathlib import Path
from statistics import mean

import ndcctools.vine_graph as vg


def hot_days(path, hot):
    total, days = Counter(), Counter()
    lines = csv.reader(gzip.open(path, "rt"))
    for _, date, kind, value, _, doubt, *_ in lines:
        if kind == "TMAX" and not doubt:
            year = date[:4]
            total[year] += 1
            days[year] += int(value) >= 10 * hot
    return {y: days[y] for y in total if total[y] >= 330}


def hottest(tables):
    years = {}
    for table in tables:
        for year, days in table.items():
            years.setdefault(year, []).append(days)
    average = {year: mean(days) for year, days in years.items()
               if len(days) >= 3}
    best = max(average, key=average.get)
    return f"{best} with {average[best]:.1f} hot days"


def hottest_year(folder, hot=32, cache=False):
    """Make the graph and return its last task."""
    paths = sorted(Path(folder).glob("*.csv.gz"))
    if not paths:
        raise FileNotFoundError(f"no station in {folder}")
    station_tasks = [vg.Function(hot_days, vg.File(path), hot)
                     .set(name=path.name[:11], cache=cache)
                     for path in paths]
    return vg.Function(hottest, station_tasks).set(
        name="hottest", cache=cache)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stations", help="folder with the *.csv.gz files")
    parser.add_argument("--hot", type=int, default=32, help="degrees")
    parser.add_argument("--port", type=int, help="run on workers")
    parser.add_argument("--store", help="folder that keeps the results")
    args = parser.parse_args()

    with vg.Executor(port=args.port, local=not args.port,
                     store=args.store) as ex:
        task = hottest_year(args.stations, args.hot, bool(args.store))
        print(ex.run(task).result())
