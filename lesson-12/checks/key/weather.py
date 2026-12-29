"""The two functions of hottest.py in a module of their own, for checks/key/own_module.py."""
import csv
import gzip
from statistics import mean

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
