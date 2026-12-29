import time

import ndcctools.vine_graph as vg


def look(stars, first):
    """Add up the light of 1,000 stars."""
    return sum(stars[number] for number in range(first, first + 1000))


stars = {number: number % 97 / 7 for number in range(1_000_000)}
tasks = [vg.Function(look, vg.Shared("stars"), 1000 * k)
         for k in range(200)]

with vg.Executor(port=9123, shared={"stars": stars}) as ex:
    start = time.time()
    total = sum(task.result() for task in ex.run(tasks))
    print(f"{total:.0f}, {time.time() - start:.1f} seconds")
