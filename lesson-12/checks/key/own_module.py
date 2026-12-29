"""hottest.py with its functions in weather.py. python3 own_module.py"""
from pathlib import Path

import ndcctools.vine_graph as vg
from weather import hot_days, hottest

paths = sorted(Path("stations").glob("*.csv.gz"))
tables = [vg.Function(hot_days, vg.File(path)).set(cache=True)
          for path in paths]
answer_task = vg.Function(hottest, tables).set(cache=True)

with vg.Executor(local=True, store="store") as ex:
    print(ex.run(answer_task).result())
