"""The longest frost at each of eleven weather stations, as a graph of 22 tasks. python3 frost.py STATIONS

One answer to the exercise."""

import argparse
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


def frosts(folder):
    """Make the graph and return its last tasks."""
    paths = sorted(Path(folder).glob("*.csv.gz"))
    if not paths:
        raise FileNotFoundError(f"no station in {folder}")
    return [vg.Function(longest_frost, path.name[:11],
                        vg.Function(highs_of, vg.File(path)))
            for path in paths]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stations", help="folder with the *.csv.gz files")
    parser.add_argument("--port", type=int, help="run on workers")
    args = parser.parse_args()

    with vg.Executor(port=args.port, local=not args.port) as ex:
        rows = [task.result() for task in ex.run(frosts(args.stations))]

    for longest, station, end in sorted(rows, reverse=True):
        print(longest, "days until", end, "at", station)
