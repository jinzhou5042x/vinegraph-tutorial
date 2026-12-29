"""The pipe in Ray on two nodes with two cores, and one node is killed. The number of retries of a task and the lineage are what Ray has without settings."""

import os
import time

import ray
import steps
from ray.cluster_utils import Cluster

if __name__ == "__main__":
    cluster = Cluster(initialize_head=True, head_node_args={"num_cpus": 0, "include_dashboard": False})
    first = cluster.add_node(num_cpus=2)
    cluster.add_node(num_cpus=2)
    ray.init(address=cluster.address, runtime_env={"env_vars": {"CALLS": os.environ["CALLS"], "PYTHONPATH": os.getcwd()}})
    begin, step, report = (ray.remote(function) for function in (steps.begin, steps.step, steps.gather))
    started = time.time()
    strips = [begin.remote(k, steps.SIDE) for k in range(8)]
    for when in range(1, 61):
        strips = [step.remote(strips[k - 1], strips[k], strips[(k + 1) % 8], steps.ROUNDS, when, k) for k in range(8)]
    answer = report.remote(*strips)
    steps.kill_in_the_middle(lambda: cluster.remove_node(first, allow_graceful=False))
    steps.summary(started, ray.get(answer))
