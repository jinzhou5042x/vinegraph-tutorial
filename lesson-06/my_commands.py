"""A start for your own commands. The file of each good task goes into the folder kept, under the name of its sample."""
from pathlib import Path

import ndcctools.vine_graph as vg

paths = sorted(Path("samples").glob("*.txt"))
my_tasks = [vg.Command("grep . {sample} > out.txt",
                       sample=vg.File(path))
            .set(name=path.stem, outputs=["out.txt"])
            for path in paths]

with vg.Executor(local=True) as ex:
    try:
        ex.run(my_tasks)
    except vg.TaskError as error:
        print(error)
    for path, task in zip(paths, my_tasks):
        if not task.failed():
            task.file("out.txt").save(f"kept/{path.stem}.txt")
