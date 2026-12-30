import os
import subprocess

import parsl
from parsl import python_app
from parsl.config import Config
from parsl.executors import HighThroughputExecutor
from parsl.providers import LocalProvider

import five_common as common
import steps


@python_app
def long_task(calls):
    import five_common

    return five_common.long_task(calls)


def worker():
    """The process of the worker pool."""
    lines = subprocess.run(["ps", "-u", str(os.getuid()), "-o", "pid=,ppid=,args="], capture_output=True, text=True).stdout.splitlines()
    pools = [line.split(None, 2) for line in lines if "process_worker_pool" in line and os.environ["RUN"] in line]
    pids = {pool[0] for pool in pools}
    return min(int(pool[0]) for pool in pools if pool[1] not in pids)


common.CALLS.write_text("")
executor = HighThroughputExecutor(address="127.0.0.1", max_workers_per_node=1, heartbeat_period=2, heartbeat_threshold=8, provider=LocalProvider(init_blocks=1, min_blocks=1, max_blocks=1))
with parsl.load(Config(executors=[executor], run_dir=os.environ["RUN"])):
    future = long_task(str(common.CALLS))
    common.kill_five_times(lambda: steps.kill_tree(worker()))
    common.show("Parsl", future.result)
