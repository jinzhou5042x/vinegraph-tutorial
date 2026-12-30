# Crashed, Stuck, or Wrong

After this video you know the first place to look when a program crashes, hangs, or gives a wrong number.

| You say | Look here first | Then |
|---|---|---|
| It crashed | The last line of the message, and the name of the task above it | `task.result()` of the tasks before it |
| It hangs | The tasks that are not done, with the lines below | One of them, called by hand |
| The number is wrong | `task.result()` of the tasks before it, inside of the `with` | One of them, called by hand |
| I want to see what happens | `vg.Executor(local=True)` and `breakpoint()` in the function | `p name` prints, `n` goes on by a line, `c` goes on to the end |

**Notebook.** [lesson-06.ipynb](lesson-06.ipynb) has the three broken programs and every step of the video. Before it, [Run a Command on Every File](../lesson-04). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## Lines for a program that hangs

Copy them into your program in the place of `ex.run(tasks)`, with `import time` at the top.

```python
    ex.submit(tasks)
    while not all(task.done() for task in tasks):
        time.sleep(5)
        print(ex.progress())
        print([task for task in tasks if not task.done()][:10])
```

`waiting` in the output counts all tasks that are not done, also those that run. `.set(name=path.name)` gives the tasks the names that you see there.

## Why nothing moves

| You see | The reason | What you do |
|---|---|---|
| The same few tasks for minutes | Their function does not end | Call it by hand with this file, and press Control C after a few seconds |
| `requests 16 cores; the largest connected Worker has 8` | The task asks for more than there is | Ask for less |
| `completed` grows slowly | It works | Wait, or give each task less to do |

`.set(time_limit=60)` stops a command after a minute. A Python function runs until it returns, so give each loop in it an end, and each download a timeout.

## Faults with a message

| The last line | The reason | What you do |
|---|---|---|
| `FileNotFoundError: No such file or directory` | The task runs in a folder of its own | `vg.File(path)` around the path |
| `ModuleNotFoundError: No module named 'model'`, a file of your own | The worker has not got it | `vg.Executor(library_files={"model.py": "model.py"})` |
| `ValueError: max() iterable argument is empty`, and others from your own line | Often the input of the task | `task.result()` of the tasks before it |
| A failure with `signal` | The function was killed, for example by a crash in a C library or without memory | Call it by hand with this file, and watch the memory |

## Faults without a message

| What you see | The fault | The repair |
|---|---|---|
| All tasks have the same result | `vg.Function(lambda: work(path))` in a loop. The function looks `path` up when it runs, and by then the loop is over | `vg.Function(work, vg.File(path))` |
| A list stays empty that the function should fill | The worker fills its own copy | Return the list |
| All tasks have the same random numbers | The state of the random numbers came with the function | A seed for each task, as an argument |
| An old result after new data | The function opens the file by itself | `vg.File(path)` as an argument |

## From small to large

1. The function by hand, with one file.
2. Three files with `local=True`.
3. Three files with `vg.Executor()`.
4. All files.

## Asking for help

Send a small program that shows the problem, with three input files, and everything that it printed. Add the folder `vine-run-info/most-recent`, which is the log of the last run. It is a link, so pack it with `tar czhf log.tgz vine-run-info/most-recent`. The log has the names of your machines and folders in it, so think about who can read it.
