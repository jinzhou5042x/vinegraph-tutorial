"""Runs your command on each of your files, on up to 8 cores, and saves what it writes.

Start it again when you have more files, a repaired file, or another command. What was done before comes from the
folder my_results.
"""

from pathlib import Path

import ndcctools.vine_graph as vg

# 1. Your files. For a try, end it with [:3].
paths = sorted(Path("my_files").glob("*"))

# 2. Your command. It reads {file} and writes result.txt.
command = "wc -l {file} > result.txt"

# 3. What else it reads, such as {"tool": vg.File("find.py")}
files = {}

tasks = [vg.Command(command, file=vg.File(path), **files).set(cache=True) for path in paths]
results = [task.file("result.txt") for task in tasks]

# 4. The folder for what the commands write
folder = Path("my_output")
folder.mkdir(exist_ok=True)
good = 0
with vg.Executor(store="my_results") as ex:
    try:
        ex.run(tasks)
    except vg.TaskError:
        pass  # the loop below names each broken file
    for path, result in zip(paths, results):
        try:
            result.save(folder / f"{path.name}.txt")
            good += 1
        except vg.TaskError as error:
            print(path.name, "is broken,", str(error).strip().splitlines()[-1])
print(good, "of", len(paths), "files are done, see", folder)
