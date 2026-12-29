"""The chain in Dask with delayed functions, on the same two workers as keep_dask.py. The list has names of tasks and no results. After the run it asks for clean tile 5."""

import os
import time

from dask import delayed
from dask.distributed import Client
from most import Most
from steps import PLACES, clean_part, fit, report

if __name__ == "__main__":
    with Client(n_workers=2, threads_per_worker=2, processes=True, dashboard_address=None) as client:
        scheduler = client.cluster.scheduler
        most = Most(lambda: sum(each.nbytes for each in list(scheduler.workers.values())))
        path = os.path.abspath("hubble.jpg")
        cleaned = [delayed(clean_part)(path, *place) for place in PLACES]
        fits = [delayed(fit)(light) for light in cleaned]
        print(delayed(report)(fits).compute())
        print(most.million())
        start = time.time()
        tile = cleaned[5].compute()
        print(tile.shape, f"after {time.time() - start:.1f} seconds")
