"""What the picture of a run shows, in numbers. python3 facts.py TRANSACTIONS
Zero is the moment when the first worker connected. A task is one bar, from its start on the worker to its end there."""
import re
import statistics
import sys

lines = [line.split(maxsplit=5) for line in open(sys.argv[1]) if not line.startswith("#")]
stamp = lambda word: int(word[0]) / 1e6
zero = min(stamp(word) for word in lines if word[2] == "WORKER" and word[4] == "CONNECTION")
libraries = {word[3] for word in lines if word[2] == "LIBRARY"}
where, bars = {}, {}
for word in lines:
    if word[2] == "TASK" and word[3] not in libraries:
        if word[4] == "RUNNING":
            where[word[3]] = word[5].split()[0]
        elif word[4] == "RETRIEVED":
            inside = re.search(r'"time_worker_start":\[([\d.]+),.*"time_worker_end":\[([\d.]+),', word[5])
            bars.setdefault(where[word[3]], []).append((float(inside[1]) - zero, float(inside[2]) - zero, word[3]))
rows = []
for word in lines:
    if word[2] == "WORKER" and word[4] == "CONNECTION":
        cores = []
        for start, end, _ in sorted(bars.get(word[3], [])):
            core = next((core for core in cores if core[-1][1] <= start + 0.0005), None)
            if core is None:
                cores.append(core := [])
            core.append((start, end))
        rows += cores
        print(f"worker connected at {stamp(word) - zero:.1f} s, first task at {min((core[0][0] for core in cores), default=-1):.1f} s, rows {len(cores)}")
gaps = [after[0] - before[1] for row in rows for before, after in zip(row, row[1:])]
times = [end - start for row in rows for start, end in row]
last = max(row[-1][1] for row in rows)
print(f"tasks {len(times)}, half of them shorter than {statistics.median(times):.3f} s, longest {max(times):.1f} s, all bars {sum(times):.1f} s")
print(f"gaps, half of them shorter than {1000 * statistics.median(gaps):.1f} ms, longest {1000 * max(gaps):.0f} ms, all of them {sum(gaps):.1f} s")
print(f"end at {last:.1f} s, rows end " + ", ".join(f"{row[-1][1]:.1f}" for row in rows))
long = max((bar for row in bars.values() for bar in row), key=lambda bar: bar[1] - bar[0])
print(f"longest bar from {long[0]:.1f} s to {long[1]:.1f} s")
