# Lesson 16. When a result can go

After this lesson you can read how much disk a run needs at most, and bring it down.

Before it, [Where the Data Is](../lesson-15). Next, [When a Worker Disappears](../lesson-17). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Notebook.** [lesson-16.ipynb](lesson-16.ipynb) has the programs, their runs, and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

## A disk is full

`Disk quota exceeded` and `No space left on device` mean the same here. Find out which disk it is.

| Where | How to look | What helps |
|---|---|---|
| The folder of your program | `du -sh vine-run-info` while the program runs | `params={"vault-disk-limit": 20}` allows 20 GB of copies, and without the line it is 1,536 GB. When the limit is reached the run goes on, a message says so, and results wait on the workers for longer. The logs of old runs stay in `vine-run-info` until you delete them |
| The disk of a worker | `python3 disk.py` after a run, for all workers together | The next table. `vine_worker -s FOLDER` chooses another disk. Give it an empty folder of its own, because the worker deletes it at the end. `--disk 6000` tells the worker that it may use 6000 MB |

| What `disk.py` shows | What to do |
|---|---|
| The disks fill up at the start of the run and get empty at its end | `params={"task-priority-mode": "depth-first"}`, so that a result is read soon after it was made |
| The disks fill up to the end | One task reads all results. Put a small task in front of it that makes each result smaller, as in `small_first.py`. For a sum, a count, or a largest value, let one task for each result do its part, and a last one put the parts together |
| The most is as large as your inputs | Give a file with `vg.File` in place of many values, as in lesson 15 |

`task-priority-mode` can be `largest-input-first`, which is what you get without the line, `depth-first`, or `fifo`, which takes the tasks in the order in which they became ready. No order is the best one for every graph. `mosaic.py` had 65 MB with depth first and 56 MB without the line. So run yours with two of them and ask `disk.py`.

## How much disk does one worker need?

| One worker | Our run | Yours |
|---|---|---|
| Its inputs, once each | 1 MB | |
| One result between two steps | 0.5 MB | |
| Two results for each of its cores, with `depth-first` | 2 MB | |
| Together | 3 MB | |
| When one task reads many results, those too | 32 MB for `mosaic.py` | |

Give the worker about twice as much with `--disk`, and ask your cluster for it when it wants a number.

## What `disk.py` reads

It reads the column `inuse_cache` of the log `performance` and works for each run with a worker. A new run differs by a few MB from the one before, because the order in which tasks end changes a little.

## What stays, and until when

| What | It stays until |
|---|---|
| A result that other tasks read | The results of all its readers are safe, which means that a copy is on your machine. A reader that failed, or whose own result was deleted, counts too |
| A result that you asked for, or that no task reads | Your program lets go of the task, with `del` or at the end of a function |
| An input, a `vg.File` or a value | The end of the run |
| An output directory of a command | The same rule. A directory gets no copy, so the results that it was made from stay as long as it does |
| A result in a store (lesson 12), or a file that you saved | You delete it |

## When something goes wrong

- **A result after the run takes seconds.** It had been deleted, and `.result()` runs its task again. When you know before the run that you want it, use `ex.submit(report_task)` and then `clean_tasks[5].result()`, as in lesson 15.
- **`disk.py` finds no file.** It looks for `vine-run-info` in the folder in which you start it. A run with `local=True` has no log.

## Sources

The same steps in other systems are in [other-systems/lesson-16](../other-systems/lesson-16). They ran on one computer with two workers of two cores, or with four cores in Snakemake. The numbers are the most that the clean tiles took, in million bytes.

| System | At most | With this line | At most |
|---|---|---|---|
| Dask, futures | 33.8 | `del cleaned` | 3.3 |
| Dask, `delayed` | 3.8 | | |
| Ray | 33.6 | `del cleaned` | 2.6 |
| Parsl | 38.7 | `del cleaned` | 39.2 |
| Snakemake | 33.6 | `temp()` around the clean tile, and `priority: 1` for the fit | 2.1 |
| Vine Graph | 33.6 | `params={"task-priority-mode": "depth-first"}` | 4.2 |

With `temp()` alone Snakemake had 14.7 million bytes.

- [Dask](https://distributed.dask.org/en/latest/memory.html) 2026.11.0. A result stays while the program has a [future](https://docs.dask.org/en/latest/futures.html) for it. With `dask.delayed` the program has no futures for the steps between, so they go by themselves, and `.compute()` on one of them after the run runs its tasks again. A tile goes when its fit is done. In Vine Graph it goes when the widths of the fit are also on your machine, and lesson 17 shows what happens in both when a worker is lost.
- [Ray](https://docs.ray.io/en/latest/ray-core/scheduling/memory-management.html) 2.61.0. An object stays while a reference to it exists, and [goes to disk](https://docs.ray.io/en/latest/ray-core/objects/object-spilling.html) when the memory for objects is full.
- [Parsl](https://parsl.readthedocs.io/en/stable/userguide/apps/python.html) 2026.12.14. The result of a Python app comes back into the memory of the program. The number is what the program grew by.
- [Snakemake](https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html) 9.27.2. A file with `temp()` is deleted when all rules that use it have run, and made again when you ask for it. A job with a higher `priority` goes first, so each tile is fitted right after it was cleaned.
