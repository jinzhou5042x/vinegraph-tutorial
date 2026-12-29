import sys
import time

import ndcctools.vine_graph as vg

ITEMS = 10_000
SIZE = int(sys.argv[1])  # how many items go into one task


def work(items):
    for item in items:
        time.sleep(0.05)  # your function, 50 milliseconds for each item
    return len(items)


groups = [range(k, min(k + SIZE, ITEMS)) for k in range(0, ITEMS, SIZE)]
tasks = [vg.Function(work, group) for group in groups]
total_task = vg.Function(sum, tasks)

with vg.Executor(port=9123) as ex:
    ex.run(vg.Function(work, [])).result()  # wait until a worker is there
    start = time.time()
    print(ex.run(total_task).result(), "items in", len(tasks), "tasks")
    print(f"{time.time() - start:.1f} seconds")
