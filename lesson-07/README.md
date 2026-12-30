# What a Task Needs

After this video you can say what a task needs, and you get as many tasks at a time as fit.

```python
task = vg.Function(count_average, vg.File(path)).set(memory=1900)
```

**Notebook.** [lesson-07.ipynb](lesson-07.ipynb) has every program of the video with its output. Before it, [Change One Line, Run One Task](../lesson-05). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## Measure one task

Copy this into `peak.py`, with your function and your largest file.

```python
import resource

from sky import count_average

count_average("tiles/00.npy")
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(peak // 1024, "MB")  # on a Mac, peak // 1024 // 1024
```

For a command, `/usr/bin/time -v` in front of it prints `Maximum resident set size (kbytes)` at the end. Divide that by 1,024. On a Mac it's `/usr/bin/time -l`, which prints bytes. Add five to ten percent to the number.

## What you can ask for

| You want | You write | What it does |
|---|---|---|
| Memory | `.set(memory=1900)` | The task waits until a worker has 1,900 MB that no other task has booked. It's a promise of yours, and nobody measures the task while it runs |
| Cores | `.set(cores=8)` | The task waits for eight free cores. Your function has to use them, with threads, processes, or numpy |
| A graphics card | `.set(gpus=1)` | The task waits for a free card and finds its number in `CUDA_VISIBLE_DEVICES`. PyTorch then sees one card, `cuda:0` |
| The same for many tasks | `big = dict(cores=4, memory=6000)`, then `.set(**big)` | |
| The numbers in a command | `$CORES`, `$MEMORY`, `$GPUS` | For example `samtools sort -@ $CORES` or `bwa mem -t $CORES` |
| The numbers in a function | `int(os.environ["CORES"])` | `MEMORY` is there when you asked for it |

**When you say nothing.** A task gets one core. A function books no memory. A command books the share of the worker that fits its cores, so with one core of eight it books an eighth of the memory. When some of your tasks have `memory=` and others need much of it too, give it to all of them.

**All of them together.** A task starts when its share of everything is free. On a worker with 8 cores and 8,000 MB, tasks with `cores=2, memory=3000` run two at a time, because the memory is full first.

**What a worker offers.** `vg.Executor()` starts a worker with up to eight cores of your computer. A worker that you start yourself offers all cores, all the memory, and all NVIDIA cards of its machine, and `--cores`, `--memory`, and `--gpus` change that.

**numpy and threads.** When a module of `library_modules` imports numpy, numpy gets as many threads as the task has cores. When only your function imports it, numpy takes all cores of the worker. Then add `library_modules=["numpy"]`.

**With `local=True`** one task runs at a time, and these settings change nothing.

## Coming from a job script

| | HTCondor | Vine Graph |
|---|---|---|
| Cores | `request_cpus = 8` | `cores=8` |
| Memory in MB | `request_memory = 1900` | `memory=1900` |
| Graphics cards | `request_gpus = 1` | `gpus=1` |

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| `its function was killed by signal 9 (Killed)` | The machine had no memory left, and Linux ended the task | Measure one task, and write `memory=` |
| `it used more than it requested (memory 500 MB): its command exited with status 137` | The same for a command | `/usr/bin/time -v` in front of the command, and write that number |
| `memory is in MB and must be a positive integer` | `memory=1.9` or `memory="1900MB"` | `memory=1900` |
| `requests 9000 MB of memory; the largest connected Worker has 8000; it waits for a larger Worker` | No worker offers that much. Everything else goes on | Start a larger worker, or ask for less |
| `requests 1 GPUs; the largest connected Worker has 0` | The worker has no card | Start one on a machine with a card |
| Nothing, and `cores=8` is as slow as one core | The function uses one core | Take the setting out again |

## The numbers

The Hubble picture was made from 800 exposures, https://svs.gsfc.nasa.gov/30946. The 800 noisy exposures of `count_average` are ours, made with random numbers. Their average leaves 4,953 of the 5,015 galaxies that the same function counts in the picture itself. For the run that was killed, the program and its worker had 8 GB together.
