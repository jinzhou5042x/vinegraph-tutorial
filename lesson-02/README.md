# One Broken File out of 800

After this video you can keep every good result when some files are broken, read the name of each broken one, and repair one without starting over.

```python
tasks = [vg.Function(count, vg.File(path)).set(cache=True, name=path.name) for path in paths]
with vg.Executor(store="results") as ex:
    try:
        ex.run(tasks)
    except vg.TaskError:
        pass
    for path, task in zip(paths, tasks):
        try:
            print(path.name, task.result())
        except vg.TaskError as error:
            print(path.name, "is broken,", error.exception)
```

[my_loop.py](../templates/my_loop.py) goes on after an error in the same way, and writes the good results into a table.

**Notebook.** [lesson-02.ipynb](lesson-02.ipynb) has every program of the video with its output. Before it, [Run a Python Loop in Parallel](../lesson-01), with the installation. Next, [Change One Line, Run One Task](../lesson-03).

## What went wrong, and what you do

| What went wrong | What you do | What runs again |
|---|---|---|
| A file is broken or empty | Bring a good one | That one task |
| The function has a mistake | Correct it | All tasks, because the function is another one now |
| A server is busy, a disk is slow for a moment | `.set(retries=2)`, two more tries after the first | The task, by itself |
| Only some errors are worth another try | `.set(retries=2, retry_on=OSError)` | The task, for this kind of error |
| The computer went down | Start the program again | What was not finished |

## Reading the error

| Part | Meaning |
|---|---|
| `Task(8, 07.npy)` | The number of the task, and its name. Without `name=` it is the name of the function |
| `File "<dynamic-code>", line 9, in count` | Line 9 of your program, in the function `count` |
| The last line | What went wrong |

A `vg.TaskError` has more. `error.exception` is the error that your function raised, and `error.reason` says what kind of failure it was, for example `function`, or `signal` when a crash in a C library killed it.

## Mistakes

| You wrote | You see | Write this |
|---|---|---|
| `name="sample 3"` or `name=2019` | `ValueError: name must be 1 to 64 letters, digits, or _.+-` | `name=path.name.replace(" ", "_")` or `name=str(year)` |
| `if not task.failed` | No error, and the list is empty | `if not task.failed()`, with the parentheses |
| All files copied again to repair one | All tasks run, because each file has a new time | Copy the one good file, or use `cp -p` |

## Questions

- **Can a broken file stop the others?** No. Each task stands for itself. A task that reads the result of the broken one fails with it.
- **Can I stop at the first error?** Yes, leave out the `try` around `ex.run(tasks)`. The other tasks still run to the end, and their results are in the store.
- **Can I see results while others still run?** Yes, `for task in ex.as_completed(ex.submit(tasks))` gives you each task when it is done, the failed ones too.
