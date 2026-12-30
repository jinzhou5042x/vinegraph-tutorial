"""One answer to two_towns.py. python3 exercise/solution.py"""

import sys

import ndcctools.vine_graph as vg

sys.path.insert(0, ".")  # so that Python finds town.py
from town import town

PLACES = {"south_bend": (41.71, -86.32), "denver": (39.74, -104.99)}
draw_tasks = [town(north, east) for north, east in PLACES.values()]

with vg.Executor(local=True, store="results") as ex:
    for name, task in zip(PLACES, ex.run(draw_tasks)):
        print(name, task.result())
        task.file("bars.png").save(f"{name}.png")
