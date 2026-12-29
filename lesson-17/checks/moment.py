"""What was on the lost worker of one_file.py at the moment of the loss, and what ran again. python3 moment.py LOGS LANES

The clean tasks have the nodes 1, 3, 5, and so on, and the fit of each tile has the node after it. LANES gets one row for each task that a worker ran, with the worker, its core, the seconds
from the first worker on, and done, lost, or again."""

import re
import sys
from collections import Counter

debug = open(f"{sys.argv[1]}/debug", errors="replace").read().splitlines()
lost_at = next(k for k, line in enumerate(debug) if "Failed to read from worker" in line)
lost = re.search(r"\(([\d.]+:\d+)\)", debug[lost_at])[1]
files, stored, holders = {}, set(), {}
for line in debug[:lost_at]:
    if found := re.search(r"checkpoint queued: (\S+) node (\d+) ", line):
        files[int(found[2])] = found[1]
    if found := re.search(r"vault stored (\S+)", line):
        stored.add(found[1])
    if found := re.search(r"rx from \S+ \(([\d.]+:\d+)\): cache-update (temp-\S+) ", line):
        holders.setdefault(found[2], set()).add(found[1])
    if found := re.search(r"tx to \S+ \(([\d.]+:\d+)\): unlink (temp-\S+)", line):
        holders.get(found[2], set()).discard(found[1])
again = {int(found[1]) for line in debug[lost_at:] if (found := re.search(r"node (\d+) runs again", line))}
rows = Counter()
for kind, first in (("tiles", 1), ("widths", 2)):
    for place in range(64):
        node = first + 2 * place
        file = files.get(node)
        where = holders.get(file, set())
        words = "not written yet" if file is None else "deleted" if not where else "on the lost worker alone" if where == {lost} else "on the other worker" if lost not in where else "on both workers"
        rows[kind, words, "with a copy at home" if file in stored else "", "made again" if node in again else ""] += 1
for row, number in sorted(rows.items()):
    print(number, *[word for word in row if word])

waiting, remade = set(), set()  # the nodes that were lost, and the tasks that make them again
for line in debug[lost_at:]:
    if found := re.search(r"node (\d+) runs again", line):
        waiting.add(found[1])
    if (found := re.search(r"submitted node (\d+) as task (\d+)", line)) and found[1] in waiting:
        waiting.remove(found[1])
        remade.add(found[2])
starts, rows, workers, libraries, cut, zero = {}, [], [], set(), set(), None
for line in open(f"{sys.argv[1]}/transactions"):
    if line[0] == "#":
        continue
    when, _, kind, name, what, *more = line.split()
    at = int(when) / 1e6
    if kind == "LIBRARY":
        libraries.add(name)
    if kind == "WORKER" and what == "CONNECTION":
        zero = zero or at
        later = at  # the new worker starts right after the kill, and the manager may see the loss a moment later
        workers.append(name)
    if kind == "WORKER" and what == "DISCONNECTION" and more[0] == "FAILURE":
        for task in [task for task, (worker, start) in starts.items() if worker == workers.index(name)]:
            worker, start = starts.pop(task)
            cut.add(task)
            rows.append((worker, start, at, "lost", task))
    if kind == "TASK" and what == "RUNNING":
        starts[name] = (workers.index(more[0]), at)
    if kind == "TASK" and what == "WAITING_RETRIEVAL" and name in starts:
        worker, start = starts.pop(name)
        rows.append((worker, start, at, "again" if name in remade | cut else "done", name))
rows = sorted((worker, start, min(end, later) if state == "lost" else end, state, task) for worker, start, end, state, task in rows if task not in libraries)
free = {}
with open(sys.argv[2], "w") as out:
    for worker, start, end, state, task in rows:
        cores = free.setdefault(worker, [0, 0])
        core = min(range(2), key=lambda k: cores[k])
        cores[core] = end
        print(worker + 1, core + 1, f"{start - zero:.2f}", f"{end - zero:.2f}", state, file=out)
print(len(remade), "made again,", sum(row[3] == "lost" for row in rows), "were running")
