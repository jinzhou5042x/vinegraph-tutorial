"""A start for your own functions. Put in your function, your files, and your next step in place of sum."""
from pathlib import Path

import ndcctools.vine_graph as vg


def my_function(path):
    return int(Path(path).read_text())


paths = sorted(Path("samples").glob("*.txt"))
my_tasks = [vg.Function(my_function, vg.File(path))
            .set(name=path.stem.replace(" ", "_"))
            for path in paths]

with vg.Executor(local=True) as ex:
    try:
        ex.run(my_tasks)
    except vg.TaskError as error:
        print(error)
    print("failed", [task for task in my_tasks if task.failed()])
    good_tasks = [task for task in my_tasks if not task.failed()]
    print(ex.run(vg.Function(sum, good_tasks)).result())
