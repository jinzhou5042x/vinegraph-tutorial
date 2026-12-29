"""The same station, and a task of its own brings the file. The month is only there for the key, so another month brings the file again. python3 fetch.py"""
import csv
import gzip
from urllib.request import urlopen

import ndcctools.vine_graph as vg

ARCHIVE = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/"


def fetch(station, month):
    return urlopen(ARCHIVE + station + ".csv.gz").read()


def count_lines(data):
    text = gzip.decompress(data).decode()
    return sum(1 for _ in csv.reader(text.splitlines()))


file_task = vg.Function(fetch, "USC00200710", "2026-12").set(cache=True)
lines_task = vg.Function(count_lines, file_task).set(cache=True)

with vg.Executor(local=True, store="store") as ex:
    print(ex.run(lines_task).result(), "lines")
