# Data and Disk

After this video you can say how many megabytes a run sends and holds, and bring both numbers down.

```sh
LOG=vine-run-info/most-recent/vine-logs/transactions
vine_plot_txn_log --mode stats $LOG       # "Bytes transferred" is what your program has sent
python3 disk.py                           # the most that was on the disks of the workers, and a picture
```

**Notebook.** [lesson-20.ipynb](lesson-20.ipynb) has the programs, their numbers, `disk.py`, and an exercise. Before it, [Why Is It Slow?](../lesson-19). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## Which way for which data

| You have | You write | What travels |
|---|---|---|
| A small value | `vg.Function(fit, 5)` | It goes with the task |
| A file on your disk | `vg.File("hubble.jpg")` | One copy for each worker. The function gets a path |
| The result of another task | `vg.Function(count, clean_task)` | It stays on its worker, or goes from there to the worker of the next task |
| One table for all tasks | `sky = np.load("sky.npy")` before the list, and `sky` in each task | One copy for each worker, because it is the same object |
| One object that is very large, such as a model | `vg.Executor(shared={"model": model})` and `vg.Shared("model")` | One copy for each worker, loaded when the worker starts |
| Many results for one task | `vg.Each(*tasks)` | The same as a list, and one of them is in memory at a time |
| A folder that all machines see | The path as a string | Each task reads it from the shared disk |

## A disk is full

`No space left on device` and `Disk quota exceeded` mean the same here. Find out which disk it is.

| Where | How to look | What helps |
|---|---|---|
| The folder of your program | `du -sh vine-run-info` while the program runs | `params={"vault-disk-limit": 20}` allows 20 GB of copies. Without the line it is 1,536 GB. When the limit is reached the run goes on, and results wait on the workers for longer. The logs of old runs stay until you delete them |
| The disk of a worker | `python3 disk.py` after a run | `params={"task-priority-mode": "depth-first"}`, a small task in front of the one that reads everything, or a larger disk with `vine_worker --workspace FOLDER`. `--disk 20000` tells the worker that it may use 20,000 MB |

`task-priority-mode` can be `largest-input-first`, which is what you get without the line, `depth-first`, or `fifo`. No order is the best one for every graph, so run yours with two of them and ask `disk.py`.

## What stays, and until when

| What | It stays until |
|---|---|
| A result between two steps | All tasks that read it are done, and their results are safe |
| A result that you asked for, or that no task reads | Your program lets go of the task, with `del` or at the end of a function |
| A `vg.File` or a value | The end of the run |
| A result in a store ([Change One Line, Run One Task](../lesson-03)) | You delete it |

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| The program gets slower or runs out of memory with more files | A list of `.result()` goes into other tasks, so all of it is in your program at once | Give the tasks to the next ones |
| Each task gets a copy of its own | The object is made again inside of the list, as in `np.load(...)` for each task | Load it once before the list |
| `FileNotFoundError` in a task | The function opened a path of your machine | `vg.File(path)`, and open the path that the function gets |
| A `.result()` after the run takes seconds | The result had been deleted, so its task runs again | Ask with `ex.run([last_task, clean_tasks[5]])` when you know it before |
| `vg.Each` is slow in a function | The function goes through it several times, and each pass loads everything again | One loop, or a list when the function needs all of them |

## The numbers

One run each on 2026-12-29 on eight cores, with 64 tiles of 0.5 MB.

| Program | Sent | On the disk at most |
|---|---|---|
| `home.py` | 64 MB | |
| `stay.py` | 32 MB | |
| `one_file.py` | 1.2 MB | 31 MB |
| `deep.py` | 1.2 MB | 4 MB |

The sum of twenty pictures needed 761 MB of memory with the list and 138 MB with `vg.Each`. A picture has 34 MB there, and the rest is Python with its packages.
