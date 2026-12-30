import time

import ndcctools.vine_graph as vg

from common import attempt, count, ran

with vg.Executor(local=True, shared={"model": [1, 2, 3]}) as ex:
    count_tasks = [vg.Function(count, k) for k in range(4)]
    time.sleep(3)
    print("started 3 seconds after the tasks were made:", ran())
    ex.submit(count_tasks)
    time.sleep(3)
    print("started 3 seconds after ex.submit:", ran())
    print("in the order they finish:", [task.result() for task in ex.as_completed(count_tasks)])
    attempt("sum of a list", lambda: ex.run(vg.Function(sum, count_tasks)).result())
    attempt("largest", lambda: ex.run(vg.Function(max, count_tasks)).result())
    attempt("a shared object", lambda: ex.run(vg.Function(len, vg.Shared("model"))).result())
    print("settings:", vg.Function(count, 1).set(gpus=1, retries=3, retry_on=ConnectionError))
