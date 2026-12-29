import time

import ray
from ray.cluster_utils import Cluster

import steps

tiles = steps.load()
cluster = Cluster(initialize_head=True, head_node_args={"num_cpus": 0, "include_dashboard": False})
nodes = [cluster.add_node(num_cpus=4) for _ in range(2)]
ray.init(address=cluster.address)
cluster.wait_for_nodes()
clean, fit = ray.remote(steps.clean), ray.remote(steps.fit)
report = ray.remote(lambda *tables: steps.report(tables))
started = time.time()
clean_refs = [clean.remote(tile) for tile in tiles]
fit_refs = [fit.remote(clean_ref) for clean_ref in clean_refs]
report_ref = report.remote(*fit_refs)
steps.kill_in_the_middle(lambda: cluster.remove_node(nodes[0], allow_graceful=False))
steps.summary(started, ray.get(report_ref))
ray.shutdown()
cluster.shutdown()
