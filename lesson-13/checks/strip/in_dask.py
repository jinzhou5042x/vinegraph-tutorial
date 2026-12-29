import os

from dask.distributed import Client
from steps import clean, fit, noted, report, tiles

if __name__ == "__main__":
    with Client(n_workers=4, threads_per_worker=1, processes=True, dashboard_address=None) as client:
        sizes = [tile.size if os.environ.get("FIRST") else 0 for tile in tiles()]  # with FIRST=1 the largest tile has the highest priority
        cleaned = [client.submit(noted, clean, tile, priority=size) for tile, size in zip(tiles(), sizes)]
        fits = [client.submit(noted, fit, light, priority=size) for light, size in zip(cleaned, sizes)]
        print(client.submit(report, fits).result())
