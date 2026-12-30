"""The times of one fit in Ray, from inside of the program."""
import os

import ray
from ray.util.state import list_tasks
from steps import clean, fit, tiles

ray.init(num_cpus=4, log_to_driver=False, runtime_env={"env_vars": {"PYTHONPATH": os.getcwd()}})
clean, fit = ray.remote(clean), ray.remote(fit)
cleaned = [clean.remote(tile) for tile in tiles()]
fits = [fit.remote(light) for light in cleaned]
ray.get(fits)
import time
time.sleep(3)
for task in list_tasks(filters=[("name", "=", "fit")], detail=True, limit=21)[20:]:
    for event in task.events:
        print(event["created_at"], event["state"])
