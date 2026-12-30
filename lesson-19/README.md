# Why Is It Slow?

After this video you can draw a run, read the picture, and choose how much work goes into one task.

```sh
LOG=vine-run-info/most-recent/vine-logs/transactions
vine_plot_txn_log $LOG run.png --legend none
```

**Notebook.** [lesson-19.ipynb](lesson-19.ipynb) has the programs with their pictures, and an exercise. Before it, [Tasks That Make Tasks](../lesson-18). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## What you see, and what to change

Each worker is a gray band. It has a blue row for each task that ran at the same time as others, and a gray and an orange row for files under them.

| In the picture | What happened | You do this |
|---|---|---|
| One blue row | One task exists at a time | Move `ex.run()` or `.result()` out of the loop. Make all tasks, then one `ex.run(tasks)` |
| A hole in the middle | The program waits for a whole batch before it makes the next tasks | One list for all of them, or give the tasks to the next tasks as arguments ([Why a Graph?](../lesson-12)) |
| Fewer rows than cores, all the way | Each task holds more cores than it uses, or more memory | A smaller `cores=` or `memory=` ([Memory, Cores, and GPUs](../lesson-09)) |
| Full rows, thousands of thin boxes | The tasks are so short that their price is larger than their work | Several items in each task, and `library_modules=` |
| Full rows, long boxes | Vine Graph does all it can | A faster function, or more cores ([Many Machines](../lesson-07)) |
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

| You see | What happened |
|---|---|
| The picture of an older run | The last program ran with `local=True`. It has no worker and writes no log |
| `No such file or directory` | No program with a worker ran in this folder. `vine-run-info` is in the folder where the program was started |
| `No module named 'pandas'` | `conda install -c conda-forge pandas matplotlib` in your environment |

## The numbers

One run each on 2026-12-29 on eight cores, with 16 tiles or 2,520 galaxies.

| Program | Seconds | | Program | Seconds |
|---|---|---|---|---|
| `good.py` | 7.0 | | `loop.py`, one core | 33 |
| `batches.py` | 8.8 | | `groups.py 1` | 26 |
| `two_rows.py` | 21 | | `groups.py 10` | 7.7 |
| `one_row.py` | 41 | | `groups.py 100` | 7.7 |
| | | | `no_modules.py 10` | 31 |
