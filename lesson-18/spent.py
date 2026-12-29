import re
from statistics import median

log = open("vine-run-info/most-recent/vine-logs/transactions").read()
clock = (r'"time_worker_start":\[([\d.]+).*"time_worker_end":\[([\d.]+)'
         r'.*"cores":\[(\d+)')
tasks = [(float(a), float(b), int(n)) for a, b, n in re.findall(clock, log)]
tasks = [(a, b, n) for a, b, n in tasks if a > 0]  # without the lost ones
workers = dict(re.findall(r'WORKER (\S+) RESOURCES .*"cores":\[(\d+)', log))

cores = sum(map(int, workers.values()))
span = max(b for a, b, n in tasks) - min(a for a, b, n in tasks)
there = cores * span
busy = sum(n * (b - a) for a, b, n in tasks)

print(len(tasks), "tasks, half of them take", end=" ")
print(f"{median(b - a for a, b, n in tasks):.3f} s or more")
print(f"{cores} cores for {span:.0f} s make {there:.0f} core seconds")
print(f"{busy:.0f} of them in tasks, {there - busy:.0f} empty")
