# The hottest year of a region

`hot_days.py` reads weather stations and finds the year with the most days of 32 degrees or more.

## What you need

Linux, and Vine Graph as in https://github.com/jinzhou5042x/vinegraph-tutorial, which takes a few minutes to install.

## Try it

    python3 check.py                          # OK, after a moment

## Run it with your stations

    python3 hot_days.py /data/stations        # 1934 with 52.3 hot days, for our eleven stations
    python3 hot_days.py --help                # degrees, workers, and a folder for results

## Start from our results

Our stations are in `/shared/stations`, our results in `/shared/results`, and our installation of Vine Graph in
`/shared/vine-graph`. With all three, only what you changed runs.

    python3 hot_days.py /shared/stations --store /shared/results

## Data

GHCN-Daily, https://www.ncei.noaa.gov/pub/data/ghcn/daily/, one `.csv.gz` file for each station.
