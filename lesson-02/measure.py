"""Run in_rounds.py or as_a_graph.py with a clock around each task, and write what happened to a file.

python3 measure.py PROGRAM OUTPUT.json PORT, with a worker that connects to PORT on the same host.
"""

import json
import sys
import tempfile
import time
from pathlib import Path

import ndcctools.vine_graph as vg

program, output, port = sys.argv[1:]
clocks = tempfile.mkdtemp(prefix="clocks-", dir="/dev/shm")
real_function, real_executor, made, executors = vg.Function, vg.Executor, [], []


def timed(directory, number, name, func, *args):
    begin = time.time()
    result = func(*args)
    (Path(directory) / str(number)).write_text(json.dumps([name, begin, time.time()]))
    return result


def function(func, *args):
    made.append(func.__name__)
    return real_function(timed, clocks, len(made), func.__name__, func, *args)


def executor(**settings):
    executors.append(real_executor(**settings | {"port": int(port), "run_info_path": clocks + "-logs"}))
    return executors[-1]


vg.Function, vg.Executor = function, executor
started = time.time()
exec(compile(Path(program).read_text(), program, "exec"), {"__name__": "__main__"})
ended = time.time()
tasks = sorted((json.loads(path.read_text()) for path in Path(clocks).iterdir()), key=lambda task: task[1])
first = tasks[0][1]
lanes, bars = [], []
for name, begin, end in tasks:
    lane = next((k for k, free in enumerate(lanes) if free <= begin), len(lanes))
    lanes[lane : lane + 1] = [end]
    bars.append([name, lane, round(begin - first, 2), round(end - first, 2)])
print(len(made), "tasks,", len(lanes), "lanes,", round(max(lanes) - first, 1), "seconds of work,", round(ended - started, 1), "in all")
Path(output).write_text(json.dumps({"program": program, "seconds": round(max(lanes) - first, 2), "bars": bars}))
print("logs in", clocks + "-logs")
