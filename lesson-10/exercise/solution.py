"""The station with the longest record, USW00014848, takes 1,112 MB, so 1200
leaves some room for all six. Three times 1200 fit into 4,000 MB."""
import time

import ndcctools.vine_graph as vg
from steps import spread, together

STATIONS = ["USC00123418", "USC00127482", "USC00129138",
            "USC00129670", "USC00208184", "USW00014848"]
files = [vg.File(f"daily/{name}.csv.gz") for name in STATIONS]

spread_tasks = [vg.Function(spread, file).set(memory=1200)
                for file in files]
pack_task = vg.Command("gunzip -c {files} | xz -T $CORES > {out}",
                       files=files, out="all.csv.xz")
pack_task.set(cores=4, outputs=["{out}"])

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
