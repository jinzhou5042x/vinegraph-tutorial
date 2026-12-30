"""One task for each file in a folder, with a function of yours. python3 your_loop.py FOLDER"""

import sys
from pathlib import Path

import ndcctools.vine_graph as vg


def one_file(path):
    """Your code for one file. It returns what you need from it."""
    return len(open(path, "rb").read())


paths = sorted(Path(sys.argv[1]).glob("*"))
file_tasks = [vg.Function(one_file, vg.File(path))
              .set(name=path.name, cache=True) for path in paths]

with vg.Executor(port=9123, store="your_results") as ex:
    for path, task in zip(paths, ex.run(file_tasks)):
        print(path.name, task.result())
