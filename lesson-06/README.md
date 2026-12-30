# Lesson 6. When a task fails

After this lesson you can find the file behind a failed task, finish all the others, and repair the rest without starting over.

Before it, [Many Tasks, Files, and Commands](../lesson-05). Next, [From a Script to Functions](../lesson-07). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Notebook.** [lesson-06.ipynb](lesson-06.ipynb) has the programs, their runs, and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

## Start here when a task of yours failed

`my_tasks.py` in the [notebook](lesson-06.ipynb) keeps the good results and prints the names of the failed tasks. Put in your function, your files, and your next step in place of `sum`. `my_commands.py` is the same for shell commands.

`run` raises the error of one task. These lines after it print the error of every failed task.

```python
    for task in my_tasks:
        if task.failed():
            try:
                task.result()
            except vg.TaskError as error:
                print(error)
```

New here? [Lesson 3](../lesson-03) has the installation and `vg.Function`, [lesson 5](../lesson-05) has `vg.Command`, `vg.File`, and `.file()`, and [lesson 2](../lesson-02) has `cache` and `store`.

## What went wrong, and what you write

| What went wrong | You write |
|---|---|
| A broken file, a wrong name, a mistake in the code | `my_tasks.py`, then repair the rest |
| A server that is busy | `.set(retries=2)`, two more tries after the first |
| A command that never answers | `.set(time_limit=60, retries=2)`, in seconds |
| A Python function that never answers | `urlopen(url, timeout=60)` in the function, and `.set(retries=2)` on the task |
| Only some errors are worth another try | `.set(retries=2, retry_on=OSError)` for a function. A failed command counts as `subprocess.CalledProcessError`, and a time limit as `TimeoutError`, which is an `OSError` too |
| A server that needs a moment | `curl --retry 3 --retry-delay 5`, which waits between its tries. Vine Graph tries again at once |
| You want to know why | `error.source`, `error.reason`, `error.exception`, and `error.exit_code` of the `vg.TaskError` |
| You want to react while others run | `for task in ex.as_completed(ex.submit(tasks))`, which gives you failed tasks too |
| A lost machine | Nothing. The task runs again on another worker |
| A task that eats all memory of its worker | `.set(retries=2)`, because without it the task starts again and again |

With `retries=2` a task also fails when it loses its worker for the third time. A time limit stops a command. A Python function runs until it returns, and with a worker its task then counts as failed.

## The reasons of a failure

| `error.reason` | What happened |
|---|---|
| `function` | The function raised an error, which is in `error.exception` |
| `command` | The command ended with an error, or a file of `outputs` is missing. The number is in `error.exit_code` |
| `timeout` | It ran longer than its `time_limit` |
| `input` | An address could not be fetched, or a file went away before the task read it |
| `submit` | It could not be sent, for example because its `vg.File` does not exist |
| `resources` | With a worker, a command asked for memory with `.set(memory=...)` and was killed with status 137, as happens when the memory runs out |
| `workers` | It has `retries`, and it lost its worker too often |
| `signal` | With a worker, its function was killed, for example by a crash in a C library. With `local=True` such a crash ends the whole program |
| `result` | It finished, and its result could not be loaded |
| `expand` | The builder of a `vg.Expand` failed |
| `retries` | More tries failed for reasons outside the task than `max-retries` allows |

## Errors

| You did | You see | Do this |
|---|---|---|
| You wrote all tiles again to repair one | No error, and all sixteen tasks run. A file counts as changed when its path, size, or time of change is new | Copy the one good file into the folder |
| `cache=True` without `store=` | `ValueError` when the task is submitted, above some warnings | Name a folder, `vg.Executor(store="tables")` |
| `store=` without `cache=True` | No error, and nothing is kept | `.set(cache=True)` on the tasks |
| `task.file("objects.csv")` for the first time after the run | `ValueError: the file 'objects.csv' of Task(1, 00) was asked for after the task was submitted, so it was not kept`, at the line that makes the next task | `.set(outputs=["objects.csv"])` where you make the task |
| `if not task.failed` | No error, and the list is empty. `sum` gives 0, and `max` says `ValueError: max() iterable argument is empty` | `if not task.failed()`, with the parentheses |
| `.set(name="sample 3")` or `.set(name=2019)` | `ValueError: name must be 1 to 64 letters, digits, or _.+-` | `name=path.stem.replace(" ", "_")` or `name=str(year)` |
| `download.py` without `server.py` | `curl: (7) Failed to connect`, `0 of 16 tables`, and an empty `catalog.csv` | Start `server.py` in a second terminal |
| `ex.run(catalog_task)` with a broken tile | The first error, and the program ends while other tasks still wait | `ex.run(find_tasks)` first |

## The same step in other systems

- Slurm. `afterok` waits until all tasks of an array ended well, and `afterany` until they ended. https://slurm.schedmd.com/job_array.html
- Snakemake. `--keep-going` goes on with independent jobs, and `--retries` starts a failed job again. https://snakemake.readthedocs.io/en/stable/executing/cli.html
- Nextflow. `errorStrategy` with `ignore`, `finish`, or `retry`. https://docs.seqera.io/nextflow/reference/process/directives/error-strategy
- Ray. The other tasks go on, and `ray.get()` raises the error of its task, so each one gets a `try`. https://docs.ray.io/en/latest/ray-core/fault_tolerance/tasks.html
- Dask. `client.gather(futures, errors="skip")` and `retries=`. https://docs.dask.org/en/latest/futures.html
- Parsl. Tasks that do not depend on the failed one go on, `future.exception()` says what went wrong, and `retries` stands in the configuration. https://parsl.readthedocs.io/en/latest/userguide/workflows/exceptions.html

## Credit

Picture NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0. Weather data from the National Centers for Environmental Information of NOAA, Global Historical Climatology Network daily, public domain.
