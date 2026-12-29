"""The functions of pipe.py, with a line in the file CALLS for each call and the place of the call in the graph, and what kills a worker in the middle of the run."""

import os
import signal
import sys
import threading
import time
from collections import Counter
from pathlib import Path

import numpy as np

SIDE = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 64
ROUNDS = {64: 4500, 256: 300}[SIDE]
CALLS = Path(os.environ["CALLS"])


def note(name, when=0, strip=0):
    with CALLS.open("a") as calls:
        calls.write(f"{time.time():.2f} {name} {when} {strip}\n")


def begin(number, side):
    note("begin", 0, number)
    return np.full((side, side), 100.0 if number == 0 else 0.0)


def step(left, mine, right, rounds, when, strip):
    note("step", when, strip)
    wide = np.hstack([left[:, -1:], mine, right[:, :1]])
    for _ in range(rounds):
        flow = wide[:, :-2] + wide[:, 2:] - 2 * wide[:, 1:-1]
        wide[:, 1:-1] += 0.2 * flow
    return wide[:, 1:-1]


def report(strips):
    note("report", 61)
    return "degrees " + " ".join(f"{strip.mean():.2f}" for strip in strips)


def gather(*strips):
    """The report for a system that takes futures as arguments and not in a list."""
    return report(strips)


def calls():
    return [line.split()[1] for line in CALLS.read_text().splitlines()] if CALLS.exists() else []


def kill_in_the_middle(kill):
    """Call kill() when KILL steps have started, of 480, and never when it is 0."""
    many = int(os.environ.get("KILL", "320"))

    def wait():
        while calls().count("step") < many:
            time.sleep(0.05)
        kill()
        print("killed one worker after", len(calls()), "calls", flush=True)

    if many:
        threading.Thread(target=wait, daemon=True).start()


def kill_tree(pid):
    """Kill a process and all that it started."""
    children = {}
    for stat in Path("/proc").glob("[0-9]*/stat"):
        try:
            fields = stat.read_text().rsplit(")", 1)[1].split()
        except OSError:
            continue
        children.setdefault(int(fields[1]), []).append(int(stat.parent.name))
    todo, found = [pid], []
    while todo:
        found.append(todo.pop())
        todo += children.get(found[-1], [])
    for each in found:
        try:
            os.kill(each, signal.SIGKILL)
        except ProcessLookupError:
            pass


def summary(started, answer):
    made = calls()
    print(answer)
    places = Counter(tuple(line.split()[1:]) for line in CALLS.read_text().splitlines())
    again = sorted((int(when), int(strip), number - 1) for (name, when, strip), number in places.items() if number > 1)
    print("again, as step.strip", *(f"{when}.{strip}" for when, strip, number in again for _ in range(number)))
    print(f"{made.count('step')} steps for 480, {made.count('step') + made.count('begin') + made.count('report') - 489} calls again, {time.time() - started:.1f} seconds")
