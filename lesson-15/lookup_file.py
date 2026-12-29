import pickle
import time

import ndcctools.vine_graph as vg


def look(path, first):
    """Load the file, and add up the light of 1,000 stars."""
    with open(path, "rb") as file:
        stars = pickle.load(file)
    return sum(stars[number] for number in range(first, first + 1000))


stars = {number: number % 97 / 7 for number in range(1_000_000)}
with open("stars.pickle", "wb") as file:
    pickle.dump(stars, file)
tasks = [vg.Function(look, vg.File("stars.pickle"), 1000 * k) for k in range(200)]

with vg.Executor(port=9123) as ex:
    start = time.time()
    total = sum(task.result() for task in ex.run(tasks))
    print(f"{total:.0f}, {time.time() - start:.1f} seconds")
