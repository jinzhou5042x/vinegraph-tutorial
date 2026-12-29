"""The pipe in Parsl with two retries, on two blocks with two workers, and one block is killed."""

import os
import resource
import subprocess
import time

import parsl
import steps
from parsl.app.app import python_app
from parsl.config import Config
from parsl.dataflow.dependency_resolvers import DEEP_DEPENDENCY_RESOLVER
from parsl.executors import HighThroughputExecutor
from parsl.providers import LocalProvider


def first_block():
    """The process of the first of the two worker pools."""
    lines = subprocess.run(["ps", "-u", str(os.getuid()), "-o", "pid=,ppid=,args="], capture_output=True, text=True).stdout.splitlines()
    pools = [line.split(None, 2) for line in lines if "process_worker_pool" in line and os.getcwd() in line]
    pids = {pool[0] for pool in pools}
    return min(int(pool[0]) for pool in pools if pool[1] not in pids)


if __name__ == "__main__":
    executor = HighThroughputExecutor(address="127.0.0.1", max_workers_per_node=2, cores_per_worker=1, heartbeat_period=2, heartbeat_threshold=8, provider=LocalProvider(init_blocks=2, min_blocks=2, max_blocks=2))
    with parsl.load(Config(executors=[executor], retries=2, dependency_resolver=DEEP_DEPENDENCY_RESOLVER, run_dir=f"{os.getcwd()}/runinfo")):
        begin, step, report = (python_app(function) for function in (steps.begin, steps.step, steps.report))
        started, before = time.time(), resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        strips = [begin(k, steps.SIDE) for k in range(8)]
        for when in range(1, 61):
            strips = [step(strips[k - 1], strips[k], strips[(k + 1) % 8], steps.ROUNDS, when, k) for k in range(8)]
        answer = report(strips)
        steps.kill_in_the_middle(lambda: steps.kill_tree(first_block()))
        steps.summary(started, answer.result())
        print(f"{(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss - before) * 1024 / 1e6:.1f} million bytes more memory in the program at most")
