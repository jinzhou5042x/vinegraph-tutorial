"""200 tasks read one catalog in Ray. natural hands the catalog to each call, and best uses what the documentation has for this case."""
import sys
import time

import ray


class Catalog:
    """A dictionary in an object of its own, because Dask searches a plain dictionary for tasks, entry by entry."""

    def __init__(self):
        self.light = {number: number % 97 / 7 for number in range(1_000_000)}


def look(stars, first):
    return sum(stars.light[number] for number in range(first, first + 1000))


if __name__ == "__main__":
    stars = Catalog()
    ray.init(num_cpus=4, include_dashboard=False, log_to_driver=False, object_store_memory=4 * 1024**3)
    remote = ray.remote(look)
    start = time.time()
    table = ray.put(stars) if sys.argv[1] == "best" else stars
    total = sum(ray.get([remote.remote(table, 1000 * k) for k in range(200)]))
    print(f"{total:.0f}, {time.time() - start:.1f} seconds")
