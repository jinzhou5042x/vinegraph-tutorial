"""200 tasks read one catalog in Vine Graph. natural hands the catalog to each call, and best uses what the documentation has for this case."""
import sys
import time

import ndcctools.vine_graph as vg


class Catalog:
    """A dictionary in an object of its own, because Dask searches a plain dictionary for tasks, entry by entry."""

    def __init__(self):
        self.light = {number: number % 97 / 7 for number in range(1_000_000)}


def look(stars, first):
    return sum(stars.light[number] for number in range(first, first + 1000))


if __name__ == "__main__":
    stars = Catalog()
    best = sys.argv[1] == "best"
    table = vg.Shared("stars") if best else stars
    with vg.Executor(port=9123, shared={"stars": stars} if best else None) as ex:
        start = time.time()
        total = sum(task.result() for task in ex.run([vg.Function(look, table, 1000 * k) for k in range(200)]))
        print(f"{total:.0f}, {time.time() - start:.1f} seconds")
