"""The pipe in Dask, and every tenth step is kept on both workers. One of two workers is killed, and Dask starts a new one in its place."""

import os
import time

import dask
import steps
from dask import delayed
from dask.distributed import Client, LocalCluster, futures_of

if __name__ == "__main__":
    dask.config.set({"distributed.scheduler.active-memory-manager.start": False})  # it deletes the second copy of a result after two seconds
    with LocalCluster(n_workers=2, threads_per_worker=2, dashboard_address=None) as cluster, Client(cluster) as client:
        pids = sorted(client.run(os.getpid).values())
        started = time.time()
        steps.kill_in_the_middle(lambda: steps.kill_tree(pids[0]))
        strips = [delayed(steps.begin)(k, steps.SIDE) for k in range(8)]
        for first in range(1, 61, 10):
            for when in range(first, first + 10):
                strips = [delayed(steps.step)(strips[k - 1], strips[k], strips[(k + 1) % 8], steps.ROUNDS, when, k) for k in range(8)]
            kept = client.persist(strips)
            client.replicate(futures_of(kept), 2)
            strips = kept  # and now the copies of ten steps before can go
        steps.summary(started, delayed(steps.report)(strips).compute())
