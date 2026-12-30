import os
import time

from dask.distributed import Client, LocalCluster

import steps

if __name__ == "__main__":
    tiles = steps.load()
    with LocalCluster(n_workers=2, threads_per_worker=4, dashboard_address=None) as cluster, Client(cluster) as client:
        pids = sorted(client.run(os.getpid).values())
        started = time.time()
        clean_futures = [client.submit(steps.clean, tile) for tile in tiles]
        fit_futures = [client.submit(steps.fit, clean_future) for clean_future in clean_futures]
        report_future = client.submit(steps.report, fit_futures)
        del clean_futures, fit_futures
        steps.kill_in_the_middle(lambda: steps.kill_tree(pids[0]))
        steps.summary(started, report_future.result())
