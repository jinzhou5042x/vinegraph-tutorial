"""The chain in Parsl, with the clean futures held or let go. Results come into the process of the program, so its memory is counted, less what it had before."""
import os
import sys

import parsl
import psutil
from most import Most
from parsl.app.app import python_app
from parsl.config import Config
from parsl.executors import HighThroughputExecutor
from parsl.providers import LocalProvider
from steps import PLACES, clean_part, fit, report

if __name__ == "__main__":
    executor = HighThroughputExecutor(max_workers_per_node=2, address="127.0.0.1", provider=LocalProvider(init_blocks=2, max_blocks=2))
    with parsl.load(Config(executors=[executor])):
        me = psutil.Process()
        before = me.memory_info().rss
        most = Most(lambda: me.memory_info().rss - before)
        clean_part, fit = python_app(clean_part), python_app(fit)
        path = os.path.abspath("hubble.jpg")
        cleaned = [clean_part(path, *place) for place in PLACES]
        fits = [fit(light) for light in cleaned]
        if sys.argv[1] == "go":
            del cleaned
        print(report([each.result() for each in fits]))
        print(most.million())
