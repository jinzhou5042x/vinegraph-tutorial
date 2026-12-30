"""home or chain in Ray. The program is on a node without cores, and two more nodes have two cores each. What its node sends is counted."""
import os
import sys

import ray
from ray.cluster_utils import Cluster
from sent import Sent
from steps import clean, fit, report, tiles

if __name__ == "__main__":
    store = 200 * 1024 * 1024
    cluster = Cluster(initialize_head=True, head_node_args={"num_cpus": 0, "object_store_memory": store, "include_dashboard": False})
    for _ in range(2):
        cluster.add_node(num_cpus=2, object_store_memory=store)
    ray.init(address=cluster.address, log_to_driver=False, runtime_env={"env_vars": {"PYTHONPATH": os.getcwd()}})
    head = [each.process.pid for group in cluster.head_node.all_processes.values() for each in group]
    watch = Sent(lambda: [os.getpid(), *head])
    clean, fit, report = ray.remote(clean), ray.remote(fit), ray.remote(report)
    cleaned = [clean.remote(tile) for tile in tiles()]
    if sys.argv[1] == "home":
        cleaned = ray.get(cleaned)
    fits = [fit.remote(light) for light in cleaned]
    print(ray.get(report.remote(ray.get(fits))))
    print(watch.million())
    ray.shutdown()
    cluster.shutdown()
