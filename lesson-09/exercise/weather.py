import csv
import gzip

HOT = 320  # 32 degrees, in tenths of a degree


def hot_days(path, year):
    """The number of hot days that a station had in one year."""
    lines = csv.reader(gzip.open(path, "rt"))
    return sum(int(value) >= HOT for _, date, kind, value, _, doubt, *_ in lines
               if kind == "TMAX" and not doubt and date.startswith(year))
