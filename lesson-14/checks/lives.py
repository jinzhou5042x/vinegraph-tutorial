"""What the log says about a run, in numbers. python3 lives.py TRANSACTIONS [SECOND ...]
Zero is the moment when the first worker connected. A second is a moment at which the tasks that are ready and the tasks that run are counted."""
import re
import statistics
import sys

lines = [line.split(maxsplit=5) for line in open(sys.argv[1]) if not line.startswith("#")]
stamp = lambda word: int(word[0]) / 1e6
zero = min(stamp(word) for word in lines if word[2] == "WORKER" and word[4] == "CONNECTION")
libraries = {word[3] for word in lines if word[2] == "LIBRARY"}
tasks = {}
for word in lines:
    if word[2] == "TASK" and word[3] not in libraries:
        task = tasks.setdefault(int(word[3]), {})
        task[word[4]] = stamp(word) - zero
        if word[4] == "RUNNING":
            task["worker"], task["mb"] = word[5].split()[0], float(re.search(r'"size_input_mgr":\[([\d.e-]+)', word[5])[1])
        if word[4] == "RETRIEVED":
            task["start"], task["end"] = (float(re.search(rf'"time_worker_{edge}":\[([\d.]+)', word[5])[1]) - zero for edge in ("start", "end"))
for number, task in sorted(tasks.items(), key=lambda item: item[1]["start"] - item[1]["end"])[:4]:
    print(f"task {number}, ready {task['READY']:.2f}, running {task['RUNNING']:.2f}, start {task['start']:.2f}, end {task['end']:.2f}, retrieval {task['WAITING_RETRIEVAL']:.4f}, done {task['DONE']:.4f}, input {task['mb']:.1f} MB")
print(f"{len(tasks)} tasks, the input of half of them is smaller than {statistics.median(task['mb'] for task in tasks.values()):.2f} MB")
ready = sorted(task["READY"] for task in tasks.values())
rounds = [ready[0]]
for before, after in zip(ready, ready[1:]):
    if after - before > 1:
        print(f"no task gets ready between {before:.2f} and {after:.2f}")
for second in map(float, sys.argv[2:]):
    waiting = [number for number, task in tasks.items() if task["READY"] <= second < task["RUNNING"]]
    running = [number for number, task in tasks.items() if task["start"] <= second < task["end"]]
    print(f"at {second:g} s ready {len(waiting)}, running {len(running)}, " + " ".join(map(str, running)))
