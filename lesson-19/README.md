# Lesson 19. Debug a graph

After this lesson you can go from what a broken program shows to the first place to look.

Before it, [Where the Time Goes](../lesson-18). Next, [Share Your Graph](../lesson-20). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Notebook.** [lesson-19.ipynb](lesson-19.ipynb) has the programs with their faults, and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

## Where to look first

| You say | Look here first | Then |
|---|---|---|
| It crashed | The last line of the message, and the line of your file above it | The inputs of the task that failed, `task.result()` of the tasks before it |
| It's stuck | `ex.progress()` and `ex.capacity()` | The names of the tasks that are not done |
| The number looks wrong | The results of the tasks before it, inside of the `with` block | One of these tasks, by hand |
| It's slow | [Plot a Run](../lesson-13) | [The Life of a Task](../lesson-14) and [Where the Time Goes](../lesson-18) |

To stop inside of a function, write `breakpoint()` into it and run the program with `local=True`. Then `p len(total)` prints a variable, `n` goes to the next line, and `c` goes on to the end. All commands are in the [documentation of pdb](https://docs.python.org/3/library/pdb.html).

## Is it stuck, and why?

| `ex.capacity()` | Notice | Tasks done | The reason | What you do |
|---|---|---|---|---|
| `workers=0` | none | none | No worker is connected | Start one. Compare its host and port with the program ([lesson 9](../lesson-09)), and on a cluster look at the queue ([lesson 11](../lesson-11)) |
| `workers=1` or more | `requests 16 cores; the largest connected Worker has 4` | all that fit | A task asks for more than any worker has | Ask for less, or start a larger worker ([lesson 10](../lesson-10)) |
| `workers=1` or more | none | some or none | Often a function that runs on | Call it by hand with its input, and press Control C after a few seconds. When it works by hand, look at what the worker adds, which is a folder of its own and other packages |

These lines ask for all of it every five seconds. Copy them into a program of yours in the place of `ex.run()`. The last line prints the answer, or raises the error of a task that failed.

```python
import time

with vg.Executor(port=9123) as ex:
    ex.submit(last_task)
    while not last_task.done():
        time.sleep(5)
        print(ex.progress())
        print(ex.capacity())
        print([task for task in my_tasks if not task.done()])
    print(last_task.result())
```

`waiting` in the output counts all tasks that are not done, also those that run. `.set(name=...)` gives the tasks the names that you see there. `.set(time_limit=60)` stops a command after a minute ([lesson 6](../lesson-06)). A Python function runs until it returns, so give each loop in it an end, and each download a timeout.

## Faults with a message

| The last line | The reason | Look at |
|---|---|---|
| `FileNotFoundError: No such file or directory` | The function gets a path, and the task runs in a folder of its own | `vg.File(path)` around the path ([lesson 5](../lesson-05)) |
| `ModuleNotFoundError: No module named ...` | The package is missing where the worker runs | [Lesson 10](../lesson-10) and [lesson 11](../lesson-11) |
| `ValueError: max() iterable argument is empty`, and others from your own line | Often the input of the task | `task.result()` of the tasks before it |
| `failed` with `signal`, `resources`, or `timeout` | The task was stopped from outside | [Lesson 6](../lesson-06) |

## Faults without a message

| What you see | The fault | The repair |
|---|---|---|
| All tasks have the same result | `vg.Function(lambda: work(path))` in a loop. The function looks `path` up when the task is submitted, and by then the loop is over. The tasks have the name `<lambda>` | `vg.Function(work, vg.File(path))` |
| A result is empty | A condition that no input passes, such as `total[y] > 366` | Stop in the function with `breakpoint()` |
| A list stays empty that the function should fill | The worker fills its own copy | Return the list ([lesson 7](../lesson-07)) |
| All tasks have the same random numbers | The state of the random numbers came with the function | A seed for each task ([lesson 9](../lesson-09)) |

## From small to large

| Run | What it can show for the first time |
|---|---|
| The function by hand, one file | A wrong line |
| `local=True`, three files | A wrong input from the task before, a file without `vg.File` |
| One worker on the machine where it will run, three files | A package or a folder that is missing there |
| All workers, all files | Tasks without room, long tasks, lost machines |

Take three files for `hot_days.py`, `for path in paths[:3]`. With two of them it stops like `empty.py`, because `hottest` wants three stations in a year.

## Asking for help

Send three things. A small program that shows the problem, with three input files. What it printed, from the first line to the last. And the folder `vine-run-info/most-recent`, which is the log of the last run with a worker. It is a link, so pack it with `tar czhf log.tgz vine-run-info/most-recent`. The log has the names of your machines and folders in it, so think about who can read it.

## The same in other systems

- [Dask](https://docs.dask.org/en/latest/how-to/debug.html) has `x.compute(scheduler="single-threaded")`, which runs everything in one thread, so that `pdb` works. `client.recreate_error_locally(future)` fetches a failed task with its inputs and runs it on your machine.
- [Ray](https://docs.ray.io/en/latest/ray-observability/ray-distributed-debugger.html) stops at `breakpoint()` in a task on the cluster, with an extension for VS Code or Cursor. [`ray stack`](https://docs.ray.io/en/latest/ray-observability/user-guides/debug-apps/debug-hangs.html) prints where each process of one machine is. It also warns when a task asks for more than any machine has.
- [Snakemake](https://snakemake.readthedocs.io/en/stable/executing/cli.html) has `--debug` for a debugger in a rule and `--notemp` to keep the files between two rules.
