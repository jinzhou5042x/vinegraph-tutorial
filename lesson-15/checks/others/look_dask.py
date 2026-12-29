"""200 tasks read one catalog in Dask. natural hands the catalog to each call, and best uses what the documentation has for this case."""
import sys
import time

from dask.distributed import Client

TASKS = int(sys.argv[2]) if len(sys.argv) > 2 else 200


class Catalog:
    """A dictionary in an object of its own, because Dask searches a plain dictionary for tasks, entry by entry."""

    def __init__(self):
        self.light = {number: number % 97 / 7 for number in range(1_000_000)}


def look(stars, first):
    return sum(stars.light[number] for number in range(first, first + 1000))


if __name__ == "__main__":
    stars = Catalog()
    with Client(n_workers=2, threads_per_worker=2, processes=True, dashboard_address=None) as client:
        start = time.time()
        table = client.scatter([stars], broadcast=True)[0] if sys.argv[1] == "best" else stars
        total = sum(client.gather([client.submit(look, table, 1000 * k) for k in range(TASKS)]))
        print(f"{total:.0f}, {time.time() - start:.1f} seconds")
