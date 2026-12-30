# Lesson 8. Graphs that grow

After this lesson you can make one task for each item of a list that another task finds.

Before it, [From a Script to Functions](../lesson-07). Next, [The Same Program on Workers](../lesson-09). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Notebook.** [lesson-08.ipynb](lesson-08.ipynb) has the programs, their runs, and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

## What the store compares

The function, its arguments, and the path, size, and time of each `vg.File`. `nearby` has no `cache=True`, so it runs each time. Leave it like this for a task that asks a server, because its function and its arguments are the same every day, and a cache would give you yesterday's list. A task that reads a `vg.URL` is never kept, because nobody can see whether the file on the server has changed.

## A loop or an Expand

| Your work | You write |
|---|---|
| You can count the items before the program runs | `[vg.Function(count, vg.File(path)) for path in paths]` |
| One task finds the list, and there is one list | A loop after `ex.run(list_task).result()`, or an Expand |
| Several lists, or other work beside the list | `vg.Expand(builder, list_task)`, one for each list. A loop over `ex.as_completed(ex.submit(list_tasks))` does it too, and it was as fast for the two towns of the video |
| Your program looks at each result and decides | `for task in ex.as_completed(ex.submit(tasks))`, and `task.cancel()` |
| Two results decide together | `vg.Expand(builder, first_task, second_task)`, and the builder gets both results |
| Each item needs two steps | The builder returns the last task of each item, and its first task is the argument, `[vg.Function(measure, vg.Function(cut, name)) for name in names]` |
| An item gives a list of its own | A builder may return Expands |
| You need one table of the Expand | `tables_task[0]` as an argument of the next task |

## What a builder may do

- It gets the results of its arguments and returns a list of tasks, also when there is only one.
- It runs in your own program, one after the other with other builders, so keep it short. Work belongs into the tasks.
- The settings of the Expand, such as `cores`, `retries`, and `cache`, are those of its tasks too. A setting on a task wins.
- With an empty list the Expand has the result `[]`, and the next task gets it. `max([])` fails with a `ValueError`, so test for it, as `hottest` does.

## Errors

| You did | You see | Do this |
|---|---|---|
| The builder calls the function, `hot_days(path)` | `its builder returned a list that holds dict; a builder returns a list of tasks, each a vg.Function, vg.Command, or vg.Expand` | `vg.Function(hot_days, vg.File(path))` |
| The builder has no `return` | `its builder returned NoneType` | `return [...]` |
| `task.result()` in the builder | `has not been submitted; give it to Executor.submit() or Executor.run()` | Give the task to the next task as an argument |
| `for name in near_task` before the run | `TypeError: 'Function' object is not iterable` | An Expand, or `near_task.result()` after a run |
| `ex.as_completed(tasks)` without `ex.submit` | `ValueError`, `has not been submitted; submit it first` | `ex.as_completed(ex.submit(tasks))` |
| `cache=True` without `store=` | `ValueError`, `has cache=True, which needs a store` | `vg.Executor(..., store="kept")` |

## The same step in other systems

We ran the graph of the video in the evening with 10 stations and in the morning with 11, in each system with a task that finds the list. Each program started its own cluster, and every one printed `1934 52.3 hot days` in the morning.

| System | Tasks from a result | Stations counted in the morning |
|---|---|---|
| Dask | A task that calls `get_client()`, submits more tasks, and gives its core back with `secede()` | 11 |
| Ray | A task that calls `.remote()` for each item | 11 |
| Parsl | `@join_app`, with `cache=True` and checkpoints on disk | 1 |
| Snakemake | `checkpoint`, and an input function that reads the list | 1 |
| Vine Graph | `vg.Expand`, with `cache=True` and `store=` | 1 |

In Parsl and in Vine Graph the task that reads the list ran without a cache. Parsl compares the arguments of a function, and for a file that is its path. With a cache on the list too, it printed the answer of the evening, `1934 52.6 hot days`. Its `id_for_memo` lets you write a comparison of your own. A Dask or Ray cluster that stays up can keep results in memory for the next program, for as long as somebody holds them.

- Dask, https://distributed.dask.org/en/latest/task-launch.html
- Ray, https://docs.ray.io/en/latest/ray-core/tasks/nested-tasks.html
- Parsl, https://parsl.readthedocs.io/en/stable/userguide/apps/joins.html and https://parsl.readthedocs.io/en/stable/userguide/workflows/checkpoints.html
- Snakemake, https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html

## Credit

Weather data from the National Centers for Environmental Information of NOAA, Global Historical Climatology Network daily, public domain. `stations.txt` has the lines for the highest temperature from its list `ghcnd-inventory.txt`, as of 2026-12-29, https://www.ncei.noaa.gov/pub/data/ghcn/daily/.
