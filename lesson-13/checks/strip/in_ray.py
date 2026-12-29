import os
import ray
from steps import clean, fit, noted, report, tiles

ray.init(num_cpus=4, include_dashboard=False, log_to_driver=False, runtime_env={"env_vars": {"PYTHONPATH": os.getcwd()}})
step = ray.remote(noted)
cleaned = [step.remote(clean, tile) for tile in tiles()]
fits = [step.remote(fit, light) for light in cleaned]
print(report(ray.get(fits)))
