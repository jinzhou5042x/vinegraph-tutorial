import time

logs = "vine-run-info/most-recent/vine-logs"
last, running = {}, 0
for line in open(f"{logs}/transactions"):
    when, manager, kind, name, what, *more = line.split()
    if what == "DISCONNECTION" and more[0] == "FAILURE":
        print(time.ctime(int(when) / 1e6), "a worker was lost")
    running += last.get(name) == "RUNNING" and what == "READY"
    last[name] = what

text = open(f"{logs}/debug", errors="replace").read()
print(running, "running tasks started again")
print(text.count("runs again to restore"), "results were made again")
