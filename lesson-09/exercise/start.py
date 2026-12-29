"""How sure are the hot days of 1934? Draw the six stations again, twenty times.
It stops on a worker. Make it run there, and get an honest answer."""
import numpy as np

import ndcctools.vine_graph as vg
from weather import hot_days

STATIONS = ["USC00123418", "USC00127482", "USC00129138",
            "USC00129670", "USC00208184", "USW00014848"]
rng = np.random.default_rng(1)


def draw(counts):
    """The average of six stations, where one may come twice."""
    return rng.choice(counts, len(counts)).mean()


day_tasks = [vg.Function(hot_days, f"daily/{name}.csv.gz", "1934")
             for name in STATIONS]
draw_tasks = [vg.Function(draw, day_tasks) for k in range(20)]

with vg.Executor(port=9123) as ex:
    averages = [task.result() for task in ex.run(draw_tasks)]
print(f"{np.mean(averages):.1f} hot days, "
      f"plus or minus {np.std(averages):.1f}")
