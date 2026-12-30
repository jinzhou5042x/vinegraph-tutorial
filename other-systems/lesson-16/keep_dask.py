"""The chain in Dask, with the clean futures held or let go. The scheduler counts the bytes of the results on its two workers."""
import os
import sys

from dask.distributed import Client
from most import Most
from steps import PLACES, clean_part, fit, report

if __name__ == "__main__":
    with Client(n_workers=2, threads_per_worker=2, processes=True, dashboard_address=None) as client:
        scheduler = client.cluster.scheduler
        most = Most(lambda: sum(each.nbytes for each in list(scheduler.workers.values())))
        path = os.path.abspath("hubble.jpg")
        cleaned = [client.submit(clean_part, path, *place) for place in PLACES]
        fits = [client.submit(fit, light) for light in cleaned]
        answer = client.submit(report, fits)
        if sys.argv[1] == "go":
            del cleaned
        print(answer.result())
        print(most.million())
