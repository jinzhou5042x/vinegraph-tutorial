import os

from dask.distributed import Client, LocalCluster

import five_common as common
import steps

if __name__ == "__main__":
    common.CALLS.write_text("")
    with LocalCluster(n_workers=1, threads_per_worker=1, dashboard_address=None) as cluster, Client(cluster) as client:
        future = client.submit(common.long_task, str(common.CALLS))
        common.kill_five_times(lambda: steps.kill_tree(next(iter(client.run(os.getpid).values()))))  # the cluster starts a new worker by itself
        common.show("Dask", future.result)
