import os
import time

import parsl
from parsl import python_app
from parsl.config import Config
from parsl.executors import HighThroughputExecutor

from common import attempt, count, ran

app_count = python_app(count)


@python_app
def add(inputs=()):
    return sum(inputs)


with parsl.load(Config(executors=[HighThroughputExecutor(address="127.0.0.1", max_workers_per_node=2)], run_dir=os.environ["RUN"])):
    futures = [app_count(k) for k in range(4)]
    time.sleep(8)
    print("started 8 seconds after the calls:", ran())
    attempt("sum of a list", lambda: add(futures).result(timeout=20))
    attempt("sum of inputs", lambda: add(inputs=futures).result(timeout=20))
