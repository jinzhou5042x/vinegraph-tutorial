"""How long after a task the ones that read its result get ready. python3 pairs.py VINE_LOGS
taskgraph says which task made a file and which tasks read it, and transactions has the times."""
import statistics
import sys

times, made, reads = {}, {}, {}
for line in open(f"{sys.argv[1]}/transactions"):
    word = line.split(maxsplit=5)
    if len(word) > 4 and word[2] == "TASK":
        times.setdefault(int(word[3]), {})[word[4]] = int(word[0]) / 1e6
for line in open(f"{sys.argv[1]}/taskgraph"):
    word = line.split()
    if word and word[0] == "TASK":
        number, middle = int(word[1][1:]), word.index("OUTPUTS")
        reads[number] = [name for name in word[word.index("INPUTS") + 1 : middle] if name.startswith("temp-")]
        made.update(dict.fromkeys(word[middle + 1 :], number))
waits = {}
for number, names in reads.items():
    parents = {made[name] for name in names if name in made}
    if len(parents) == 1 and "READY" in times.get(number, {}):
        waits[number] = times[number]["READY"] - max(times[parent]["WAITING_RETRIEVAL"] for parent in parents)
if not waits:
    sys.exit("no task reads the result of one other task")
print(f"{len(waits)} tasks read one result, half of them get ready within {1000 * statistics.median(waits.values()):.2f} ms, the slowest after {1000 * max(waits.values()):.1f} ms")
print("for example task", *sorted(waits)[:1], "after task", *sorted({made[name] for name in reads[sorted(waits)[0]] if name in made}), f"{1000 * waits[sorted(waits)[0]]:.2f} ms")
