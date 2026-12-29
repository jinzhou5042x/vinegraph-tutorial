"""How many tasks ran beside the file of the task before, and what else the logs say about data. Usage: beside.py VINE_LOGS"""
import collections, sys
L = sys.argv[1]
where, reads, made, put, copies = {}, {}, {}, collections.Counter(), collections.defaultdict(set)
for line in open(L + "/transactions"):
    w = line.split(maxsplit=5)
    if w[0] == "#" or len(w) < 6: continue
    if w[2] == "TASK" and w[4] == "RUNNING": where[int(w[3])] = w[5].split()[0]
    if w[2] == "WORKER" and w[4] == "TRANSFER": f = w[5].split(); put[f[0], f[1].split("-")[0]] += int(f[2])
    if w[2] == "WORKER" and w[4] == "CACHE_UPDATE": copies[w[5].split()[0]].add((w[3], int(w[5].split()[1])))
for line in open(L + "/taskgraph"):
    w = line.split()
    if w and w[0] == "TASK":
        n, m = int(w[1][1:]), w.index("OUTPUTS")
        reads[n] = [x for x in w[w.index("INPUTS") + 1 : m] if x.startswith("temp-")]
        made.update(dict.fromkeys(w[m + 1 :], n))
one = {n: made[r[0]] for n, r in reads.items() if len(r) == 1}
print("beside", sum(where[n] == where[p] for n, p in one.items()), "of", len(one))
moved = [(f, next(iter(c))[1]) for f, c in copies.items() if f.startswith("temp") and len({w for w, _ in c}) > 1]
print("results on two workers", len(moved), "of", sum(f.startswith("temp") for f in copies), f"{sum(s for _, s in moved) / 1e6:.1f} MB")
print("sent by the manager", {f"{a} {b}": f"{v / 1e6:.1f} MB" for (a, b), v in put.items()})
