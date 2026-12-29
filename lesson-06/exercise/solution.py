"""The year with the most hot days, from eleven weather stations. One of the files is broken."""

import csv
import gzip
from pathlib import Path

import ndcctools.vine_graph as vg


def hot_days(path):
    """The number of days with 32 degrees or more, for each year with at least 330 days of data."""
    days = {}
    with gzip.open(path, "rt") as lines:
        for station, date, kind, value, measured, doubt, *rest in csv.reader(lines):
            if kind == "TMAX" and not doubt:
                hot, total = days.get(int(date[:4]), (0, 0))
                days[int(date[:4])] = hot + (int(value) >= 320), total + 1
    return {year: hot for year, (hot, total) in days.items() if total >= 330}


def hottest(tables):
    """The year with the most hot days at an average station, from the years that three stations or more have."""
    years = {}
    for table in tables:
        for year, hot in table.items():
            years.setdefault(year, []).append(hot)
    average = {year: sum(hot) / len(hot) for year, hot in years.items() if len(hot) >= 3}
    year = max(average, key=average.get)
    return f"{year} with {average[year]:.1f} hot days"


paths = sorted(Path("stations").glob("*.csv.gz"))

# One task for each station, with the name of its file.
station_tasks = [vg.Function(hot_days, vg.File(path))
                 .set(name=path.name.split(".")[0])
                 for path in paths]

with vg.Executor(local=True) as ex:
    try:
        ex.run(station_tasks)
    except vg.TaskError as error:
        print(error)

    # The stations that failed, and the ones that did not.
    print("broken", [task for task in station_tasks if task.failed()])
    good_tasks = [task for task in station_tasks if not task.failed()]

    print(ex.run(vg.Function(hottest, good_tasks)).result())
