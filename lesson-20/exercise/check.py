"""Run the graph of frost.py with three stations and compare the answer. python3 check.py"""

from pathlib import Path

import ndcctools.vine_graph as vg

from frost import frosts

SMALL = Path(__file__).with_name("small")

with vg.Executor(local=True) as ex:
    rows = [task.result()[0] for task in ex.run(frosts(SMALL))]

print("OK" if rows == [20, 20, 26] else f"wrong, {rows}")
