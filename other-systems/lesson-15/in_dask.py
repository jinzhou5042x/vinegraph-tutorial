"""home or chain in Dask, with two workers of two threads. The scheduler lives in the process of the program."""
import os
import sys

from dask.distributed import Client, wait
from sent import Sent
from steps import clean, fit, report, tiles

if __name__ == "__main__":
    with Client(n_workers=2, threads_per_worker=2, processes=True, dashboard_address=None) as client:
        watch = Sent(lambda: [os.getpid()])
        cleaned = [client.submit(clean, tile) for tile in tiles()]
        if sys.argv[1] == "home":
            cleaned = client.gather(cleaned)
        fits = [client.submit(fit, light) for light in cleaned]
        wait(fits)
        if sys.argv[1] == "chain":
            at_tile, at_fit = client.who_has(cleaned), client.who_has(fits)
            beside = [set(at_fit[after.key]) <= set(at_tile[before.key]) and len(at_tile[before.key]) == 1 for before, after in zip(cleaned, fits)]
            print("beside", sum(beside), "of", len(beside))
        print(client.submit(report, fits).result())
        print(watch.million())
        moved = client.run(lambda dask_worker: getattr(dask_worker, "transfer_outgoing_bytes_total", None))
        print("sent by each worker to others and to the program", list(moved.values()))
