import os
import time

import ndcctools.vine_graph as vg


def which_gpu(k):
    time.sleep(1)
    return os.environ["CUDA_VISIBLE_DEVICES"]


gpu_tasks = [vg.Function(which_gpu, k).set(gpus=1) for k in range(4)]

with vg.Executor(port=9123) as ex:
    for task in ex.run(gpu_tasks):
        print("GPU", task.result())
