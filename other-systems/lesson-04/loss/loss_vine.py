import os
import subprocess
import sys
import time

import ndcctools.vine_graph as vg

import steps

tiles = steps.load()
clean_tasks = [vg.Function(steps.clean, tile) for tile in tiles]
fit_tasks = [vg.Function(steps.fit, clean_task) for clean_task in clean_tasks]
report_task = vg.Function(steps.report, fit_tasks)
port = int(os.environ["PORT"])
with vg.Executor(port=port, library_files={steps.__file__: "steps.py"}) as ex:
    command = [os.environ["WORKER"], "localhost", str(port), "--cores", "4", "--memory", "8000", "--disk", "8000", "--timeout", "20", "-s"]
    workers = [subprocess.Popen(command + [f"{os.environ['SCRATCH']}/{k}"], stdout=subprocess.DEVNULL, start_new_session=True) for k in range(2)]
    started = time.time()
    steps.kill_in_the_middle(lambda: steps.kill_tree(workers[0].pid))
    steps.summary(started, ex.run(report_task).result())
for worker in workers:
    steps.kill_tree(worker.pid)
