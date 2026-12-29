import sys

import pandas as pd

tasks = pd.read_csv("run_0_tasks.csv")
workers = pd.read_csv("run_0_workers.csv")
second = workers.CONNECTION.min() + float(sys.argv[1])

ready = tasks[(tasks.READY <= second) & (second < tasks.RUNNING)]
running = tasks[(tasks.RUNNING <= second) & (second < tasks.DONE)]

shown = ["task_id", "requested_cores", "requested_memory",
         "size_input_mgr"]
for name, some in (("ready", ready), ("running", running)):
    print(len(some), name)
    if len(some):
        print(some[shown].head(4).round(1).to_string(index=False))
