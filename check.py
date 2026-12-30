"""Three tasks on this computer. check.sh runs it."""

import ndcctools.vine_graph as vg


def square(x):
    return x * x


square_tasks = [vg.Function(square, x) for x in (1, 2)]
total_task = vg.Function(sum, square_tasks)

with vg.Executor() as ex:
    print("1 + 4 =", ex.run(total_task).result())
