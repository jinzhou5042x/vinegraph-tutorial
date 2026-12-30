import time

import ray

from common import attempt, count, ran

ray.init(num_cpus=2, include_dashboard=False, logging_level="ERROR")
remote_count = ray.remote(count)


@ray.remote
def add(*counts):
    return sum(counts)


@ray.remote
def add_list(counts):
    return sum(counts)


refs = [remote_count.remote(k) for k in range(4)]
time.sleep(5)
print("started 5 seconds after the calls:", ran())
attempt("sum of a list", lambda: ray.get(add_list.remote(refs)))
attempt("sum of arguments", lambda: ray.get(add.remote(*refs)))
