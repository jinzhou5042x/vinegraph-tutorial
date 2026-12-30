# Tasks That Make Tasks

After this lesson you can make one task for each item of a list that another task finds.

```python
def per_galaxy(path, places):
    return [vg.Function(look, vg.File(path), place) for place in places]

find_task = vg.Function(find, vg.File(path))
look_tasks = vg.Expand(per_galaxy, path, find_task)
```

This lesson has no video. **Notebook.** [lesson-13.ipynb](lesson-13.ipynb) has the five programs and an exercise. Before it, [Why a Graph?](../lesson-11). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## Which one when

| Your question | What you write |
|---|---|
| I know all tasks before the start | A list and `ex.run(tasks)` |
| One result says how many there are | `ex.run(task)`, then a list, then `ex.run(tasks)` |
| Each file has its own number of tasks | `vg.Expand(builder, task)` |
| I want each result when it's done, or stop early | `ex.submit(tasks)` and `ex.as_completed(tasks)` |

## About the builder

- It runs in your program, one after the other. So it makes tasks and computes nothing.
- It gets the results of the tasks in its arguments, and everything else as you wrote it. A `path` stays a path of your computer, so write `vg.File(path)` inside of it.
- It returns a list of `vg.Function`, `vg.Command`, or `vg.Expand`. An empty list is fine.
- The result of the Expand is the list of the results, in the same order. Another task can take it as an argument, `vg.Function(max, look_tasks)`.
- `.set(cores=2, cache=True)` on the Expand goes to all of its tasks.
- When one of its tasks fails, the Expand has failed, and the others still run.

## Stop early

`ex.as_completed(tasks)` gives you each task in the order in which they finish. `task.cancel()` takes away a task that hasn't started. A function that is running already goes on to its end, and its result is thrown away.

A search in rounds, where each round looks around the best place of the round before, is a plain Python loop with `ex.run()` in it.

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| `its builder returned a list that holds tuple` | The builder has called your function itself | `vg.Function(look, ...)` around it |
| `its builder returned NoneType` | `return` is missing | `return [...]` |
| The new files aren't in the graph | The list of files is a cached task from yesterday | No `cache=True` on a task that lists a folder or asks a server |

## The numbers

One run each on 2026-12-29 on eight cores. The eight files are a quarter of the picture and seven tiles. Two runs one after the other took 17 seconds, and the Expand took 14. When all files have the same size, both take about the same time.
