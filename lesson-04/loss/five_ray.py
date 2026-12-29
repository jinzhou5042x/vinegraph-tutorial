import ray
from ray.cluster_utils import Cluster

import five_common as common

common.CALLS.write_text("")
cluster = Cluster(initialize_head=True, shutdown_at_exit=False, head_node_args={"num_cpus": 0, "include_dashboard": False})  # nodes are added from a thread, where Ray cannot register its exit hook
nodes = [cluster.add_node(num_cpus=1)]
ray.init(address=cluster.address)
cluster.wait_for_nodes()
ref = ray.remote(common.long_task).remote(str(common.CALLS))
common.kill_five_times(lambda: cluster.remove_node(nodes[-1], allow_graceful=False), lambda: nodes.append(cluster.add_node(num_cpus=1)))
common.show("Ray", lambda: ray.get(ref))
ray.shutdown()
cluster.shutdown()
