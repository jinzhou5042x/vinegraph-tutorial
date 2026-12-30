# When Something Goes Wrong

After this video you know the first place to look when a program stops, waits, or gives a wrong number.

| You say | Look here first | Then |
|---|---|---|
| It stopped | The last line of the message | Your own line above it, and the name of the task |
| It hangs | The terminal of the worker | What the task asks for, then your function by hand with one file |
| The number is wrong | Each `task.result()` by itself | One task from inside, with `local=True` and `breakpoint()` |

A program that goes on when one file is broken, and names it.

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

[my_loop.py](../templates/my_loop.py) does the same, and writes the good results into a table.

**Notebook.** [lesson-03.ipynb](lesson-03.ipynb) has every program of the video with its output. Before it, [Your Program on More Machines](../lesson-02). The installation is in [Run a Python Loop in Parallel](../lesson-01).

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

## Faults with a message

| The last line | The reason | What you do |
|---|---|---|
| `FileNotFoundError: No such file or directory` | The task runs in a folder of its own | `vg.File(path)` around the path |
| `ModuleNotFoundError: No module named 'model'`, a file of your own | The worker has not got it | `vg.Executor(library_files={"model.py": "model.py"})` |
| `ValueError: Failed to read all data for array` | The file is shorter than it should be | Copy this one file again |
| `ValueError: max() iterable argument is empty`, and others from your own line | Often the input of the task | `task.result()` of the tasks before it |
| A failure with `signal` | The function was killed, for example by a crash in a C library or without memory | Call it by hand with this file, and watch the memory |

## Faults without a message

| What you see | The fault | The repair |
|---|---|---|
| All tasks have the same result | `vg.Function(lambda: work(path))` in a loop. The function looks `path` up when it runs, and by then the loop is over | `vg.Function(work, vg.File(path))` |
| A list stays empty that the function should fill | The worker fills its own copy | Return the list |
| All tasks have the same random numbers | The state of the random numbers came with the function | A seed for each task, as an argument |
| An old result after new data | The function opens the file by itself | `vg.File(path)` as an argument |

## Nothing happens

| You see | The reason | What you do |
|---|---|---|
| `0/16`, and an empty second terminal | No worker was started | `vine_worker localhost 9000` |
| `Connection refused` at the worker | The port is wrong, or the program has ended | Take the number that the program printed |
| `Connection timed out` at the worker | A firewall, or a wrong name | [Your Program on More Machines](../lesson-02) has the three things to check |
| `requests 16 cores; the largest connected Worker has 8` | The task asks for more than there is | Ask for less, or start a worker on a larger machine |
| `14/16` for a long time | The function does not end for some files | Call it by hand with one of them, and press Control C after a few seconds |

To see which tasks are not done, put these lines in the place of `ex.run(tasks)`, with `import time` at the top.

```python
    ex.submit(tasks)
    while not all(task.done() for task in tasks):
        time.sleep(5)
        print([task for task in tasks if not task.done()][:10])
```

`.set(time_limit=60)` stops a command after a minute. A Python function runs until it returns, so give each loop in it an end, and each download a timeout.

## Looking inside

With `vg.Executor(local=True)` the tasks run in your own program, one after the other, and `breakpoint()` stops in the function. `p name` prints a value, `n` goes on by a line, `c` goes on to the next stop, and `q` ends it. Local tasks share the objects of your program. A fault that comes from the copy that each task gets shows only with a worker.

## Mistakes

| You wrote | You see | Write this |
|---|---|---|
| `name="sample 3"` or `name=2019` | `ValueError: name must be 1 to 64 letters, digits, or _.+-` | `name=path.name.replace(" ", "_")` or `name=str(year)` |
| `if not task.failed` | No error, and the list is empty | `if not task.failed()`, with the parentheses |
| All files copied again to repair one | All tasks run, because each file has a new time | Copy the one good file, or use `cp -p` |

## Asking for help

Write to https://github.com/jinzhou5042x/vinegraph-tutorial/issues with four things.

1. The whole message, as text.
2. The smallest program that shows the problem, with one input file.
3. The version, from `vine_worker --version`.
4. The log of the last run. `vine-run-info/most-recent` is a link, so pack it with `tar czhf log.tgz vine-run-info/most-recent`. It has the names of your machines, files, and folders in it, so think about who can read it.
