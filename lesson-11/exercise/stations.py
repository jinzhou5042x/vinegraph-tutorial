"""How sure is the average maximum of six weather stations? Lesson 10 had the first version. This one waits for workers that a factory starts."""
import os

import ndcctools.vine_graph as vg
from steps import spread, together

STATIONS = ["USC00123418", "USC00127482", "USC00129138",
            "USC00129670", "USC00208184", "USW00014848"]
files = [vg.File(f"daily/{name}.csv.gz") for name in STATIONS]
tasks = [vg.Function(spread, file).set(memory=1200) for file in files]

NAME = "stations-" + os.environ["USER"]  # nobody else on the list has it
with vg.Executor(port=(9123, 9133), name=NAME,
                 library_files={"steps.py": "steps.py"},
                 library_modules=["steps"]) as ex:
    results = [task.result() for task in ex.run(tasks)]

for name, (_, _, average, error) in zip(STATIONS, results):
    print(f"{name} {average:.2f} degrees, plus or minus {error:.2f}")
print(together(results), "stations at the same time")
