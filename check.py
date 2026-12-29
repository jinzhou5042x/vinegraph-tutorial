"""Three tasks on one worker, which this program starts itself. check.sh runs it."""

import subprocess

import ndcctools.vine_graph as vg


def square(x):
    return x * x


square_tasks = [vg.Function(square, x) for x in (1, 2)]
total_task = vg.Function(sum, square_tasks)

with vg.Executor(port=(9123, 9200)) as ex:
    worker = subprocess.Popen(["vine_worker", "localhost", str(ex.port), "--cores", "1", "--single-shot"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ex.run(total_task)
    print("1 + 4 =", total_task.result())
worker.wait()
