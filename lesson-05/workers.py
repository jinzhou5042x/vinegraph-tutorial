"""Say where the tables lie when cat starts, and how the others get to its worker. python3 workers.py

It starts two workers with one core each on this machine. Our tables have five kilobytes, and Vine Graph sends files up to 64 KiB from its memory.
So awk repeats each table until it has about 9 MB, and the numbers come from the logs of the run."""

import json
import re
import subprocess
from pathlib import Path

import ndcctools.vine_graph as vg

HERE = Path(__file__).resolve().parent
paths = sorted(Path("tiles").glob("*.npy"))
find_tasks = [vg.Command("python3 {script} {tile} | awk '{{for (k = 0; k < 2000; k++) print}}' > objects.csv",
                         script=vg.File("find.py"),
                         tile=vg.File(path)) for path in paths]
parts = [find_task.file("objects.csv") for find_task in find_tasks]
catalog_task = vg.Command("ls -lL {parts} | awk '{{s += $5}} END {{print s}}' && cat {parts} > catalog.csv", parts=parts)

with vg.Executor(port=9123) as ex:
    workers = [subprocess.Popen(["vine_worker", "--cores=1", "--single-shot", "localhost", "9123"]) for _ in range(2)]
    size = int(ex.run(catalog_task).result())
for process in workers:
    process.wait()

logs = Path("vine-run-info/most-recent/vine-logs")
place = dict(re.findall(r"TASK (\d+) RUNNING (\S+)", (logs / "transactions").read_text()))
cat = str(len(paths) + 1)
here = sum(place[str(k)] == place[cat] for k in range(1, len(paths) + 1))
sent = len(re.findall(r"puturl\S* workerip://\S+/temp-", (logs / "debug").read_text()))
print(here, "tables were on the worker of cat,", sent, "came straight from the other one, and all of them have", size // 10**6, "MB")

file = HERE / "runs.json"
runs = json.loads(file.read_text()) if file.exists() else {}
file.write_text(json.dumps({**runs, "R10": [here, len(paths) - here], "R10 sent": [sent], "R10 MB": [size // 10**6]}, indent=1))
