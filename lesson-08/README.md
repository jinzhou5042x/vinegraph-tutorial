# Lesson 8. Graphs that grow

After this lesson you can make one task for each item of a list that another task finds.

Before it, [From a Script to Functions](../lesson-07). Next, [The Same Program on Workers](../lesson-09). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has the programs and the data of this lesson.

## The programs

They need nothing besides Vine Graph. Run them in this order in this folder.

```sh
python3 town_loop.py       # 11 stations, 1934 52.3 hot days
python3 town_expand.py     # 1934 52.3 hot days
python3 two_expand.py      # South Bend 1934 52.3 hot days, Dodge City 1956 119.4 hot days
python3 first_find.py      # Task(9, USC00140365), 9 cancelled
python3 town_store.py      # 0 hits, 11 stored, 1934 52.3 hot days
python3 town_store.py      # 11 hits, 0 stored, the same answer
```

`two_loop.py` needs a worker in a second terminal, and prints the same two lines as `two_expand.py`. Control C stops the worker afterwards.

```sh
vine_worker localhost 9123 --cores 2
```

In the video you type into a copy of the starter file, `cp town_start.py my_town.py`. It has the three functions, and your lines go below them. `town_loop.py` is your file after the first half of the video, `town_expand.py` after the Expand, and `two_expand.py` at the end.

The evening and the morning of the video work like this. Take one station out of the list, run the program, and put the list back.

```sh
rm -r kept
cp stations.txt all.txt
grep -v USC00208184 all.txt > stations.txt
python3 town_store.py      # 0 hits, 10 stored, 1934 52.6 hot days
cp all.txt stations.txt
python3 town_store.py      # 10 hits, 1 stored, 1934 52.3 hot days
```

The folder `kept` and the file `all.txt` stay until you delete them.

**What the store compares.** The function, its arguments, and the path, size, and time of each `vg.File`. `nearby` has no `cache=True`, so it runs each time. Leave it like this for a task that asks a server, because its function and its arguments are the same every day, and a cache would give you yesterday's list. A task that reads a `vg.URL` is never kept, because nobody can see whether the file on the server has changed.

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

## Exercise

`exercise/start.py` finds the hottest year around South Bend and around a town of your own. It has two gaps. The files come from NOAA's server, 30 for these two towns, and that takes about half a minute.

```sh
cd exercise
python3 start.py           # stops with a TypeError until the second gap is filled, then with "its builder returned NoneType" until the first one is
```

South Bend has to give `1934 49.5 hot days`. The list takes stations with highs from 1960 to 2020 here, so there are 15 of them, and the number differs from the one in the video.

<details><summary>Hint 1, the builder</summary>

It gets the names. It returns one `vg.Function(hot_days, ...)` for each of them, and it never calls `result()`.

</details>

<details><summary>Hint 2, the Expand</summary>

Two lines for each town. The Expand gets the builder and `near_task`. A task with `hottest` reads the Expand, and this task goes on the list `town_tasks`.

</details>

<details><summary>Answer</summary>

It is in `solution.py`. With the place that is in the file, which is Berlin, the second line is `My town 2018 14.4 hot days`. If your town says `too few stations`, no year has data from three stations. Check the line of South Bend first. Then write 2 in place of 1 in both lines of `near`, and the box is twice as wide, for South Bend too.

</details>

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
