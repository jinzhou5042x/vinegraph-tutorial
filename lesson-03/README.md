# Change One Line, Run One Task

After this video you can say before a run which tasks a change brings back.

```python
tables = [vg.Function(find, vg.File(path)).set(cache=True) for path in paths]
line = vg.Function(report, tables).set(cache=True)
with vg.Executor(store="results") as ex:
    print(ex.run(line).result())
```

A task can be an argument of another task. `report` waits for all the tables, and it runs again when one of them has changed.

**Notebook.** [lesson-03.ipynb](lesson-03.ipynb) has the program and every change of the video. Before it, [One Broken File out of 800](../lesson-02). Next, [Run a Command on Every File](../lesson-04). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## What makes a task run again

| Change | It runs again |
|---|---|
| A line of its function, or of a function or a number that it uses | Yes |
| The text under the `def` | Yes |
| An argument | Yes |
| The path, the size, or the time of a `vg.File` | Yes |
| A result that it reads comes from a task that ran again | Yes |
| Any line in a module of your own that the function imports, also a comment | Yes |
| Another version of Python, or of an installed package that it imports | Yes |
| A comment or an empty line in the main program | No |
| Other tasks in the main program, or its name | No |
| The number of cores or workers | No |
| Back to a setting that you had before | No, its results are still in the store |
| A file that the function opens by itself, without `vg.File` | **No, and nobody tells you** |
| New data on a website or in a database | **No, and nobody tells you** |

For the last two rows, give the file as `vg.File(path)`, and leave `cache=True` away from a task that asks a website.

## Good to know

- `cp` gives a copy a new time, and everything runs again. `cp -p` and `rsync -t` keep the time.
- A folder that you move has other paths, so its tasks run again.
- A task is kept only when each task that it reads has `cache=True` too.
- For random numbers, give the seed as an argument, `vg.Function(simulate, seed)`. Each seed has its own result then.
- The folder of the store grows with each setting that you try. Delete it when you want to start over, while no program uses it.

## Errors and surprises

| You see | What happened | You do this |
|---|---|---|
| Nothing, and the answer is old | The function opens a file by its name, and the file has changed | Give it to the task with `vg.File(path)` |
| Everything runs again after a comment | The comment is in a module of your own, and a module counts as a whole file | Keep functions that change often in a module of their own |
| `it reads Task(..), whose function is not cache=True` | The task reads one that is not kept | `.set(cache=True)` on that one as well |
| `0 hits, 0 stored` | There is a store, and no task has `cache=True` | Mark the tasks |
