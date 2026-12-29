"""Six stations, and one file with all their days. The worker offers 4,000 MB,
vine_worker localhost 9123 --cores 8 --memory 4000
Measure one task, then say what each one needs."""
import time

import ndcctools.vine_graph as vg
from steps import spread, together

STATIONS = ["USC00123418", "USC00127482", "USC00129138",
            "USC00129670", "USC00208184", "USW00014848"]
files = [vg.File(f"daily/{name}.csv.gz") for name in STATIONS]

spread_tasks = [vg.Function(spread, file) for file in files]
pack_task = vg.Command("gunzip -c {files} | xz > {out}",
                       files=files, out="all.csv.xz")
pack_task.set(outputs=["{out}"])

with vg.Executor(port=9123,
                 library_files={"steps.py": "steps.py"},
                 library_modules=["steps"]) as ex:
    results = [task.result() for task in ex.run(spread_tasks)]
    start = time.time()
    ex.run(pack_task)
    print(f"packed in {time.time() - start:.0f} s")
    pack_task.file("all.csv.xz").save("all.csv.xz")

for name, (_, _, average, error) in zip(STATIONS, results):
    print(f"{name} {average:.2f} degrees, plus or minus {error:.2f}")
print(together(results), "stations at the same time")
