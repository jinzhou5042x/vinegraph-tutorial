"""The pipe in Dask with delayed functions, on two workers with two threads, and one of them is killed. Dask starts a new one in its place."""

import os
import time

import steps
from dask import delayed
from dask.distributed import Client, LocalCluster

if __name__ == "__main__":
    with LocalCluster(n_workers=2, threads_per_worker=2, dashboard_address=None) as cluster, Client(cluster) as client:
        pids = sorted(client.run(os.getpid).values())
        started = time.time()
        strips = [delayed(steps.begin)(k, steps.SIDE) for k in range(8)]
        for when in range(1, 61):
            strips = [delayed(steps.step)(strips[k - 1], strips[k], strips[(k + 1) % 8], steps.ROUNDS, when, k) for k in range(8)]
        answer = delayed(steps.report)(strips)
        steps.kill_in_the_middle(lambda: steps.kill_tree(pids[0]))
        steps.summary(started, answer.compute())
