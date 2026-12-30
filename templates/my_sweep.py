"""Runs your function with every combination of your settings, on up to 8 cores, and writes a table.

Start it again when you have more values. What was computed before comes from the folder my_results.
"""

import csv
import random
from itertools import product

import ndcctools.vine_graph as vg

# 1. Your settings
settings = {
    "rate": [0.1, 0.2, 0.5],
    "size": [10, 100],
    "seed": [1, 2, 3, 4],
}


# 2. Your function. It gets one value of each setting and returns a value.
def work(rate, size, seed):
    numbers = random.Random(seed)
    return sum(numbers.random() < rate for _ in range(size)) / size


rows = list(product(*settings.values()))
tasks = [vg.Function(work, *row).set(cache=True) for row in rows]
done = []
with vg.Executor(store="my_results") as ex:
    try:
        ex.run(tasks)
    except vg.TaskError:
        pass  # the loop below names each combination that failed
    for row, task in zip(rows, tasks):
        try:
            done.append([*row, task.result()])
        except vg.TaskError as error:
            print(row, "failed,", repr(error.exception or error))

# 3. Your table
with open("my_table.csv", "w") as file:
    csv.writer(file, lineterminator="\n").writerows([[*settings, "result"], *done])
print(len(done), "of", len(rows), "combinations are in my_table.csv")
