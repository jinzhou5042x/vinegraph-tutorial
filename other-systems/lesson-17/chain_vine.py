"""pipe.py on two workers with two cores, and one of them is killed and a new one comes. python3 chain_vine.py SIDE, with PORT, CALLS, and KILL."""

import os
import subprocess
import threading
import time
from pathlib import Path

import ndcctools.vine_graph as vg
import steps

port = int(os.environ["PORT"])
workers = []


def worker(number):
    command = ["vine_worker", "localhost", str(port), "--cores", "2", "--memory", "4000", "--timeout", "20", "-s", f"{os.getcwd()}/w{number}"]
    return subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def lose_one():
    """Kill the first worker and start a new one, as Dask and Parsl do and as the factory does."""
    steps.kill_tree(workers[0].pid)
    workers.append(worker(2))


def watch_home():
    """The most that lies in the folder of the copies at one time."""
    global most
    while True:
        now = 0
        for file in Path("vine-run-info/most-recent/staging").rglob("*"):
            try:
                now += file.stat().st_size if file.is_file() else 0
            except OSError:  # deleted since rglob() saw it
                pass
        most = max(most, now)
        time.sleep(0.1)


most = 0
strips = [vg.Function(steps.begin, k, steps.SIDE) for k in range(8)]
for when in range(1, 61):
    strips = [vg.Function(steps.step, strips[k - 1], strips[k], strips[(k + 1) % 8], steps.ROUNDS, when, k) for k in range(8)]
report_task = vg.Function(steps.report, strips)
with vg.Executor(port=port, library_files={steps.__file__: "steps.py"}, library_modules=["steps"]) as ex:
    workers = [worker(0), worker(1)]
    threading.Thread(target=watch_home, daemon=True).start()
    started = time.time()
    steps.kill_in_the_middle(lose_one)
    steps.summary(started, ex.run(report_task).result())
for one in workers:
    steps.kill_tree(one.pid)
    one.wait()
debug = open("vine-run-info/most-recent/vine-logs/debug", errors="replace").read()
print(debug.count("runs again to restore"), "results were made again,", debug.count("vault stored"), "copies came home")
print(f"{most / 1e6:.1f} million bytes of copies at home at most")
