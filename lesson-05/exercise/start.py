"""Turn loop.sh into a graph. Fill the three gaps that say None. The page of the lesson has two hints."""

from pathlib import Path

import ndcctools.vine_graph as vg

paths = sorted(Path("stations").glob("*.txt"))

# One task for each station. It sorts the days and writes the warmest one to top.txt.
top_tasks = [None for path in paths]

# The files that these twelve tasks write.
top_files = [None for top_task in top_tasks]

# One task that reads all of them and prints the warmest day of all stations.
warmest_task = None

with vg.Executor(local=True) as ex:
    print(ex.run(warmest_task).result())
