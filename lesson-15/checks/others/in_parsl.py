"""home or chain in Parsl, with two blocks of two processes."""
import os
import sys

import parsl
from parsl.app.app import python_app
from parsl.config import Config
from parsl.dataflow.dependency_resolvers import DEEP_DEPENDENCY_RESOLVER
from parsl.executors import HighThroughputExecutor
from parsl.providers import LocalProvider
from sent import Sent
from steps import clean, fit, report, tiles

if __name__ == "__main__":
    executor = HighThroughputExecutor(max_workers_per_node=2, address="127.0.0.1", provider=LocalProvider(init_blocks=2, max_blocks=2))
    with parsl.load(Config(executors=[executor], dependency_resolver=DEEP_DEPENDENCY_RESOLVER)):
        watch = Sent(lambda: [os.getpid()])
        clean, fit, report = python_app(clean), python_app(fit), python_app(report)
        cleaned = [clean(tile) for tile in tiles()]
        if sys.argv[1] == "home":
            cleaned = [each.result() for each in cleaned]
        fits = [fit(light) for light in cleaned]
        print(report(fits).result())
        print(watch.million())
