"""200 tasks read one catalog in Parsl. natural hands the catalog to each call, and best uses what the documentation has for this case."""
import sys
import time

import parsl
from parsl.app.app import python_app
from parsl.config import Config
from parsl.executors import HighThroughputExecutor
from parsl.providers import LocalProvider

TASKS = int(sys.argv[2]) if len(sys.argv) > 2 else 200


class Catalog:
    """A dictionary in an object of its own, because Dask searches a plain dictionary for tasks, entry by entry."""

    def __init__(self):
        self.light = {number: number % 97 / 7 for number in range(1_000_000)}


def look(stars, first):
    return sum(stars.light[number] for number in range(first, first + 1000))


if __name__ == "__main__":
    stars = Catalog()
    executor = HighThroughputExecutor(max_workers_per_node=2, address="127.0.0.1", provider=LocalProvider(init_blocks=2, max_blocks=2))
    with parsl.load(Config(executors=[executor])):
        app = python_app(look)
        start = time.time()
        total = sum(each.result() for each in [app(stars, 1000 * k) for k in range(TASKS)])
        print(f"{total:.0f}, {time.time() - start:.1f} seconds")
