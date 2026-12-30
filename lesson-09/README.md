# Why Is It Slow?

After this video you can draw a run, read the picture, and pick the right size of a task.

```sh
LOG=vine-run-info/most-recent/vine-logs/transactions
vine_plot_txn_log $LOG run.png --legend none
```

**Notebook.** [lesson-09.ipynb](lesson-09.ipynb) has the programs with their pictures, and an exercise. Before it, [What a Task Needs](../lesson-07). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## What you see, and what to change

Each worker is a gray band. It has a blue row for each task that ran at the same time as others, and a gray and an orange row for files under them.

| In the picture | What happened | You do this |
|---|---|---|
| One blue row | One task exists at a time | Move `ex.run()` or `.result()` out of the loop. Make all tasks, then one `ex.run(tasks)` |
| A hole in the middle | The program waits for a whole batch before it makes the next tasks | One list for all of them, or give the tasks to the next tasks as arguments |
| Fewer rows than cores, all the way | Each task holds more cores than it uses, or more memory | A smaller `cores=` or `memory=` ([What a Task Needs](../lesson-07)) |
| Full rows, thousands of thin boxes | The tasks are so short that their price is larger than their work | Several items in each task, and `library_modules=` |
| Full rows, long boxes | Vine Graph does all it can | A faster function, or more cores ([Your Program on More Machines](../lesson-02)) |
| One long box at the end | One task takes much longer than the others | Cut its input into smaller pieces |
| Gray at the left of a band | The worker connected and loaded its modules, or it came later | Nothing, it happens once for each worker |

## How many items go into one task?

| Rule | How to get it | 2,520 galaxies on 8 cores |
|---|---|---|
| A task takes a second or longer | 1 second / time of one item | 1 / 0.013 = 77 or more |
| At least three tasks for each core | Number of items / (3 × cores) | 2,520 / 24 = 105 or fewer |

You needn't be exact. When one item already takes a second, one item in each task is fine. When the first number is larger than the second one, there is little work for so many cores, so use fewer cores.

```python
SIZE = 100
tasks = [vg.Function(widths, vg.File(path), places[k:k + SIZE])
         for k in range(0, len(places), SIZE)]
```

A task has a price, because the worker starts a process of its own for it, which reads its input and writes its result into a file. That is also why a crashed task takes no other task with it.

## Load the modules once

```python
with vg.Executor(library_modules=["numpy", "scipy.optimize"]) as ex:
```

The worker loads these modules one time, and each task starts with them. Write every module that your function uses and that takes long to import.

## Which way for which data

With `vine_plot_txn_log --mode stats $LOG`, the line `Bytes transferred` is what your program has sent.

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
| The disk of a worker | `df -h` in its folder while a run is going | `params={"task-priority-mode": "depth-first"}`, a small task in front of the one that reads everything, or a larger disk with `vine_worker --workspace FOLDER`. `--disk 20000` tells the worker that it may use 20,000 MB |

`task-priority-mode` can be `largest-input-first`, which is what you get without the line, `depth-first`, or `fifo`. No order is the best one for every graph, so run yours with two of them.

## What stays, and until when

| What | It stays until |
|---|---|
| A result between two steps | All tasks that read it are done, and their results are safe |
| A result that you asked for, or that no task reads | Your program lets go of the task, with `del` or at the end of a function |
| A `vg.File` or a value | The end of the run |
| A result in a store ([Change One Line, Run One Task](../lesson-05)) | You delete it |

## More pictures

| You want | You type |
|---|---|
| All pictures of a run in one web page | `vine_plot_run --log vine-run-info/most-recent` |
| An older run | `ls vine-run-info`, and its name in place of `most-recent` |
| The tasks one below the other | `vine_plot_txn_log --mode tasks $LOG tasks.png --legend none` |
| The number of tasks and the bytes that moved | `vine_plot_txn_log --mode stats $LOG` |
| Tables for a program of your own | `vine_plot_txn_log --mode csv $LOG run` |

On a login machine, copy the picture to your own computer and open it there.

## When something goes wrong

| You see | What happened | You do this |
|---|---|---|
| The program gets slower or runs out of memory with more files | A list of `.result()` goes into other tasks, so all of it is in your program at once | Give the tasks to the next ones |
| Each task gets a copy of its own | The object is made again inside of the list, as in `np.load(...)` for each task | Load it once before the list |
| `FileNotFoundError` in a task | The function opened a path of your machine | `vg.File(path)`, and open the path that the function gets |
| A `.result()` after the run takes seconds | The result had been deleted, so its task runs again | Ask with `ex.run([last_task, clean_tasks[5]])` when you know it before |
| `vg.Each` is slow in a function | The function goes through it several times, and each pass loads everything again | One loop, or a list when the function needs all of them |
| The picture of an older run | The last program ran with `local=True`. It has no worker and writes no log | Take it out |
| `No such file or directory` | No program with a worker ran in this folder. `vine-run-info` is in the folder where the program was started | Go to that folder |
| `No module named 'pandas'` | The plot programs need it | `conda install -c conda-forge pandas matplotlib` in your environment |

## The numbers

One run each on 2026-12-29 and 30 on eight cores, with 16 tiles or 2,520 galaxies.

| Program | Seconds | | Program | Seconds |
|---|---|---|---|---|
| `good.py` | 7.0 | | `loop.py`, one core | 33 |
| `batches.py` | 8.8 | | `groups.py 1` | 26 |
| `two_rows.py` | 21 | | `groups.py 10` | 7.7 |
| `one_row.py` | 41 | | `groups.py 100` | 7.0 |
| | | | `no_modules.py 10` | 31 |

With 64 tiles of 0.5 MB, `home.py` sends 64 MB, `stay.py` 32 MB, and `one_file.py` 1.2 MB. With `depth-first`, at most 4 MB of clean tiles were on the disk of the worker at a time, and 31 MB without it. A sum of twenty pictures of 34 MB each needed 761 MB of memory with a list, and 138 MB with `vg.Each`.
