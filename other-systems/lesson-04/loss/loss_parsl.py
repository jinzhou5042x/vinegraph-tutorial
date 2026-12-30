import os
import subprocess
import time

import parsl
from parsl import python_app
from parsl.config import Config
from parsl.executors import HighThroughputExecutor
from parsl.providers import LocalProvider

import steps


@python_app
def clean(tile):
    import steps

    return steps.clean(tile)


@python_app
def fit(light):
    import steps

    return steps.fit(light)


@python_app
def report(inputs=()):
    import steps

    return steps.report(inputs)


def first_worker():
    """The process of the first of the two worker pools."""
    lines = subprocess.run(["ps", "-u", str(os.getuid()), "-o", "pid=,ppid=,args="], capture_output=True, text=True).stdout.splitlines()
    pools = [line.split(None, 2) for line in lines if "process_worker_pool" in line and os.environ["RUN"] in line]
    pids = {pool[0] for pool in pools}
    return min(int(pool[0]) for pool in pools if pool[1] not in pids)


tiles = steps.load()
executor = HighThroughputExecutor(address="127.0.0.1", max_workers_per_node=4, cores_per_worker=1, heartbeat_period=2, heartbeat_threshold=8,
                                  provider=LocalProvider(init_blocks=2, min_blocks=2, max_blocks=2))
with parsl.load(Config(executors=[executor], retries=int(os.environ["RETRIES"]), run_dir=os.environ["RUN"])):
    started = time.time()
    clean_futures = [clean(tile) for tile in tiles]
    fit_futures = [fit(clean_future) for clean_future in clean_futures]
    report_future = report(inputs=fit_futures)
    steps.kill_in_the_middle(lambda: steps.kill_tree(first_worker()))
    try:
        steps.summary(started, report_future.result())
    except Exception as error:
        steps.summary(started, f"{type(error).__name__}: {error}"[:300])
