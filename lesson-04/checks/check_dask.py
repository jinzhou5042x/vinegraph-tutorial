import time

import dask
from dask.distributed import Client

from common import attempt, count, ran

if __name__ == "__main__":
    with Client(n_workers=2, threads_per_worker=1, dashboard_address=None) as client:
        lazy = [dask.delayed(count)(k) for k in range(4)]
        time.sleep(3)
        print("dask.delayed, started after 3 seconds:", ran())
        futures = [client.submit(count, k) for k in range(4)]
        time.sleep(3)
        print("client.submit, started after 3 seconds:", ran())
        attempt("sum of a list", lambda: client.submit(sum, futures).result())
        attempt("largest", lambda: client.submit(max, futures).result())
