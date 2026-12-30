"""The fits in Dask with four worker processes of one thread each, which Python code needs. python3 fits_dask.py SIZE"""

import sys

from dask.distributed import Client, LocalCluster
from fits import groups, report, widths

if __name__ == "__main__":
    with LocalCluster(n_workers=4, threads_per_worker=1, dashboard_address=None) as cluster, Client(cluster) as client:
        fits = client.map(widths, groups(int(sys.argv[1])), pure=False)
        print(client.submit(report, fits).result())
