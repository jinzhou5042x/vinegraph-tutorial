"""Runs your function on each of your files, on the cores of your workers, and writes a table.

Start it again when you have more files, a repaired file, or a better function. What was computed before comes
from the folder my_results.
"""

import csv
from pathlib import Path

import ndcctools.vine_graph as vg
from my_work import work

# 1. Your files. For a try, end it with [:3].
paths = sorted(Path("my_files").glob("*"))[:3]


# 2. Your function, from one path to a value, is work() in my_work.py
tasks = [vg.Function(work, vg.File(path)).set(cache=True)
         for path in paths]
rows = []
with vg.Executor(port=(9000, 9100), store="my_results",
                 library_files={"my_work.py": "my_work.py"}) as ex:
    print("The port is", ex.port)
    try:
        ex.run(tasks)
    except vg.TaskError:
        pass  # the loop below names each broken file
    for path, task in zip(paths, tasks):
        try:
            value = task.result()
            rows.append([path.name, *(value if isinstance(value, (list, tuple)) else [value])])
        except vg.TaskError as error:
            print(path.name, "is broken,", repr(error.exception or error))

# 3. Your table
with open("my_table.csv", "w") as file:
    csv.writer(file, lineterminator="\n").writerows([["file", "result"], *rows])
print(len(rows), "of", len(paths), "files are in my_table.csv")
