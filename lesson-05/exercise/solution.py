from pathlib import Path

import ndcctools.vine_graph as vg

paths = sorted(Path("stations").glob("*.txt"))

top_tasks = [vg.Command("sort -k3nr {days} | head -n 1 > top.txt",
                        days=vg.File(path)) for path in paths]
top_files = [top_task.file("top.txt") for top_task in top_tasks]
warmest_task = vg.Command("cat {tops} | sort -k3nr | head -n 1",
                          tops=top_files)

with vg.Executor(local=True) as ex:
    print(ex.run(warmest_task).result())
