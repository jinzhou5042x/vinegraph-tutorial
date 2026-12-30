"""A century of hot days around a town, as a picture. python3 town.py NORTH EAST"""

import argparse
import csv
import gzip
from collections import Counter
from statistics import mean

from PIL import Image, ImageDraw, ImageFont

import ndcctools.vine_graph as vg

NOAA = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/"


def nearby(path, north, east):
    """The stations around a town with highs from 1925 until now."""
    names = []
    for line in open(path):
        name, y, x, first, last = line.split()
        near = abs(float(y) - north) < 1 and abs(float(x) - east) < 1
        if near and int(first) <= 1925 and int(last) >= 2025:
            names.append(name)
    if len(names) < 3:
        raise ValueError(f"{len(names)} old stations near here, need 3")
    return names


def hot_days(path):
    """The days with 32 degrees or more, for each year with enough data."""
    total, hot = Counter(), Counter()
    lines = csv.reader(gzip.open(path, "rt"))
    for _, date, kind, value, _, doubt, *_ in lines:
        if kind == "TMAX" and not doubt:
            year = int(date[:4])
            total[year] += 1
            hot[year] += int(value) >= 320
    return {year: hot[year] for year in total if total[year] >= 330}


def average(tables):
    """The mean of each year that three stations have."""
    years = {}
    for table in tables:
        for year, hot in table.items():
            years.setdefault(year, []).append(hot)
    return {year: mean(years[year]) for year in sorted(years)
            if len(years[year]) >= 3}


def draw(years):
    """Write bars.png with a bar for each year, and return the hottest."""
    first, last = min(years), max(years)
    best = max(years, key=years.get)
    picture = Image.new("RGB", (10 * (last - first + 1), 400), "white")
    pen, font = ImageDraw.Draw(picture), ImageFont.load_default(24)
    for year, hot in years.items():
        x, top = 10 * (year - first), 360 - 330 * hot / years[best]
        pen.rectangle((x + 1, top, x + 8, 360),
                      fill="#F1A91B" if year == best else "#3F5277")
        if year % 20 == 0:
            pen.text((x + 5, 380), str(year), "black", font, anchor="mm")
    pen.text((10 * (best - first) + 5, 14), f"{years[best]:.1f}",
             "black", font, anchor="mm")
    picture.save("bars.png")
    return f"{best} with {years[best]:.1f} hot days"


def per_station(names, source):
    """A download and a count for each station."""
    count_tasks = []
    for name in names:
        file = f"{name}.csv.gz"
        load_task = vg.Command("curl -sSfO {url}", url=source + file).set(
            outputs=[file], retries=2, time_limit=60, cache=True)
        count_tasks.append(vg.Function(hot_days, load_task.file(file))
                           .set(name=name, cache=True))
    return count_tasks


def town(north, east, source=NOAA):
    """Make the graph and return its last task, which writes bars.png."""
    near_task = vg.Function(nearby, vg.File("stations.txt"), north, east)
    tables_task = vg.Expand(per_station, near_task, source)
    years_task = vg.Function(average, tables_task)
    return vg.Function(draw, years_task).set(outputs=["bars.png"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("north", type=float, help="41.71 for South Bend")
    parser.add_argument("east", type=float, help="-86.32 for South Bend")
    parser.add_argument("--source", default=NOAA, help="place of the files")
    parser.add_argument("--store", default="results", help="keeps results")
    parser.add_argument("--port", type=int, help="run on workers")
    args = parser.parse_args()

    draw_task = town(args.north, args.east, args.source)
    with vg.Executor(port=args.port, local=not args.port,
                     store=args.store) as ex:
        print(ex.run(draw_task).result())
        draw_task.file("bars.png").save("bars.png")
