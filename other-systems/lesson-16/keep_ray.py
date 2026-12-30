"""The chain in Ray, with the clean references held or let go. The store of its two nodes says how much is in use."""
import os
import sys
import time

import ray
from most import Most
from ray.cluster_utils import Cluster
from steps import PLACES, clean_part, fit, report

if __name__ == "__main__":
    store = 200 * 1024 * 1024
    cluster = Cluster(initialize_head=True, head_node_args={"num_cpus": 0, "object_store_memory": store, "include_dashboard": False})
    for _ in range(2):
        cluster.add_node(num_cpus=2, object_store_memory=store)
    ray.init(address=cluster.address, log_to_driver=False, runtime_env={"env_vars": {"PYTHONPATH": os.getcwd()}})
    total = ray.cluster_resources()["object_store_memory"]
    most = Most(lambda: total - ray.available_resources().get("object_store_memory", total))
    clean_part, fit = ray.remote(clean_part), ray.remote(fit)
    path = os.path.abspath("hubble.jpg")
    cleaned = [clean_part.remote(path, *place) for place in PLACES]
    fits = [fit.remote(light) for light in cleaned]
    if sys.argv[1] == "go":
        del cleaned
    print(report(ray.get(fits)))
    time.sleep(1)
    print(most.million())
    ray.shutdown()
    cluster.shutdown()
