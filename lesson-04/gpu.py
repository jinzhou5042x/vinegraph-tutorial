"""Ask for a GPU, and print which one the task got. It needs a worker on a machine with a GPU,
vine_worker localhost 9123 --cores 1 --gpus 1."""

import os

import ndcctools.vine_graph as vg


def which_gpu():
    return os.environ["CUDA_VISIBLE_DEVICES"]


gpu_task = vg.Function(which_gpu).set(gpus=1)

with vg.Executor(port=9123) as ex:
    print("GPU", ex.run(gpu_task).result())
