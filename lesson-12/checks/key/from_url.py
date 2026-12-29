"""One station from the archive of NOAA, kept in the store or not. python3 from_url.py"""
import csv
import gzip

import ndcctools.vine_graph as vg

ARCHIVE = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/"


def count_lines(path):
    return sum(1 for _ in csv.reader(gzip.open(path, "rt")))


url = vg.URL(ARCHIVE + "USC00200710.csv.gz")
lines_task = vg.Function(count_lines, url).set(cache=True)

with vg.Executor(local=True, store="store") as ex:
    print(ex.run(lines_task).result(), "lines")
