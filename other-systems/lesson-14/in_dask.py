"""The times of one fit in Dask, from inside of the program."""
import datetime

from dask.distributed import Client
from steps import clean, fit, tiles

if __name__ == "__main__":
    with Client(n_workers=4, threads_per_worker=1, processes=True, dashboard_address=None) as client:
        cleaned = [client.submit(clean, tile) for tile in tiles()]
        fits = [client.submit(fit, light) for light in cleaned]
        client.gather(fits)
        for line in client.story(fits[20].key):
            if len(line) > 5 and isinstance(line[-1], float):
                print(datetime.datetime.fromtimestamp(line[-1]).strftime("%S.%f"), line[1], "to", line[2])
