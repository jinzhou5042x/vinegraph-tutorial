# Lesson 18. Where the time goes

After this lesson you can choose how much work goes into one task, and see in the log whether the choice was good.

Before it, [When a Worker Disappears](../lesson-17). Next, [Debug a Graph](../lesson-19). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Notebook.** [lesson-18.ipynb](lesson-18.ipynb) has the programs, their runs, and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

## How many items go into one task?

| Limit | How to get it | Our fits | The exercise |
|---|---|---|---|
| Smallest group, a task takes a second or longer | 1 second / time of one item | 1 / 0.01 = 100 | 1 / 0.05 = 20 |
| Largest group, each core gets five tasks or more | number of items / (5 × cores) | 4,907 / 20 = 245 | 10,000 / 200 = 50 |

When one item takes a second or longer, one item in each task is enough. When some items take much longer than others, take ten or twenty tasks for each core. On a cluster stay near the smallest group, because a lost worker takes a short task with it then. When the smallest group is larger than the largest one, there is little work for so many cores, so take fewer cores.

## The measured times

| Objects in one task | Tasks | First task to last | Core seconds in tasks | Core seconds empty |
|---|---|---|---|---|
| 1 | 4,907 | 56 s | 213 | 12 |
| 10 | 491 | 16 s | 63 | 2 |
| 100 | 50 | 12 s | 47 | 2 |
| 1,000 | 5 | 18 s | 46 | 25 |

The loop on one core, `loop.py`, took 48 seconds. The last task is the report, so `spent.py` counts one more. Each number is one run on one computer, so yours will differ. One object in a task should be the slowest by far.

## What `spent.py` tells you

It reads the log of the last run in its folder, and it works for a program of yours when its workers stayed from the start to the end. A worker that came late or was lost looks like empty cores. After a run with `local=True` it still reads the run before, because a local run has no log. Take the first row that fits.

| It says | Often it is | What to do |
|---|---|---|
| Many core seconds are empty, and the tasks are short | Tasks wait for other tasks or for their data | Plot the run, as in [lesson 13](../lesson-13) |
| Half of the tasks take far less than a second | The cost of a task. The worker starts a process for it, which reads the input and writes the result into a file | More items in each task |
| Many core seconds are empty, and the tasks are long | The last tasks, while the other cores have nothing to do | Fewer items in each task |
| Nearly all core seconds are in tasks of about a second or longer | Your function | Make the function faster, or take more cores |
| The clock shows many more seconds than `spent.py` | The time before the first task, when the worker connects and loads the packages of `library_modules` | Nothing for a long run. For a short one, `local=True` may be faster |

## The last task reads everything

A function that gets a list of tasks has all their results in memory before its first line runs. With `vg.Each(*tasks)`, and the star, its loop loads one result after the other.

```python
sum_task = vg.Function(add_up, nights)               # 760 MB of memory in our run
sum_task = vg.Function(add_up, vg.Each(*nights))     # 137 MB
```

The function stays as it is when it loops over its argument once. Each pass over a `vg.Each` and each index loads the results again, so a function that needs all of them at once keeps its list.

## The same advice in other systems

[other-systems/lesson-18](../other-systems/lesson-18) has the same fits for a Pool and for Dask, each with four processes on one computer. They need `objects.pkl`, which the notebook makes in `work`.

```sh
cp lesson-18/work/objects.pkl other-systems/lesson-18 && cd other-systems/lesson-18
time python3 fits_pool.py 1                                  # 1 is the chunksize
time python3 fits_dask.py 1                                  # 1 is the number of objects in one task
```

| System | Groups of 100 | 1 object in a task | 100 objects |
|---|---|---|---|
| Pool | `pool.map(width, objects, chunksize=100)`, and `chunksize=1` in the next column | 18 s | 15 s |
| Dask 2026.11.0 | `client.map(widths, groups)` | 23 s | 19 s |
| Vine Graph | `vg.Function(widths, objects[k:k + 100])` | 60 s | 16 s |

The clock has the whole program, with the start of the processes. A Pool and Dask keep their processes from one call to the next. In Vine Graph each task is a process of its own, and its input and its result are files, so a task has a higher price and larger groups pay off more. A killed task takes no other task with it ([lesson 10](../lesson-10)), and its results have copies when a worker is lost ([lesson 17](../lesson-17)).

- [Dask](https://docs.dask.org/en/stable/best-practices.html) documents between 0.2 and 1 millisecond for each task, and advises larger chunks or fused operations.
- [Ray](https://docs.ray.io/en/latest/ray-core/patterns/too-fine-grained-tasks.html) names tasks that are too small an anti-pattern, and its remedy is batching.
- [Python](https://docs.python.org/3/library/multiprocessing.html) has `chunksize` in `Pool.map`. Without it a Pool makes about four groups for each of its processes.
