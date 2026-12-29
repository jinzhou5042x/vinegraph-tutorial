# Lesson 6. When a task fails

After this lesson you can find the file behind a failed task, finish all the others, and repair the rest without starting over.

Before it, [Many Tasks, Files, and Commands](../lesson-05). Next, [From a Script to Functions](../lesson-07). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has everything of this page.

## Start here when a task of yours failed

`my_tasks.py` keeps the good results and prints the names of the failed tasks. Put in your function, your files, and your next step in place of `sum`.

```python
from pathlib import Path

import ndcctools.vine_graph as vg


def my_function(path):
    return int(Path(path).read_text())


paths = sorted(Path("samples").glob("*.txt"))
my_tasks = [vg.Function(my_function, vg.File(path))
            .set(name=path.stem.replace(" ", "_"))
            for path in paths]

with vg.Executor(local=True) as ex:
    try:
        ex.run(my_tasks)
    except vg.TaskError as error:
        print(error)
    print("failed", [task for task in my_tasks if task.failed()])
    good_tasks = [task for task in my_tasks if not task.failed()]
    print(ex.run(vg.Function(sum, good_tasks)).result())
```

`samples/s3.txt` is empty, so it prints the error of `s3` and then `49`, the sum of the other three. `my_commands.py` is the same for shell commands, and it saves the file of each good task in the folder `kept`.

`run` raises the error of one task. These lines print the error of every failed task.

```python
    for task in my_tasks:
        if task.failed():
            try:
                task.result()
            except vg.TaskError as error:
                print(error)
```

New here? [Lesson 3](../lesson-03) has the installation and `vg.Function`, [lesson 5](../lesson-05) has `vg.Command`, `vg.File`, and `.file()`, and [lesson 2](../lesson-02) has `cache` and `store`.

## The programs of the lesson

They need `numpy`, `scipy`, and `pillow`, and `download.py` needs `curl`. Run them in this order in one folder.

```sh
python3 cut.py hubble.jpg
mkdir good && cp tiles/07.npy good/
: > tiles/07.npy                     # now tile seven is empty
python3 catalog.py                   # 15 of 16 tables, after about 50 seconds
cp good/07.npy tiles/
python3 catalog.py                   # 16 of 16 tables, after about 3 seconds
```

`catalog.csv` has 4694 rows after the first run and 5015 after the second one. The folder `tables` is the store. Delete it to start from the beginning.

For the downloads start the server in a second terminal, in the same folder. It is too busy for the first request of five tiles, and it never answers the first request for tile 10. Start it again before each run, because it counts the requests.

```sh
: > tiles/07.npy                     # tile seven is empty again
python3 server.py                    # in a second terminal, control C stops it
python3 download.py                  # 15 of 16 tables, after about a minute
```

**With a worker.** Write `port=9123` in place of `local=True`, and start `vine_worker localhost 9123 --cores 8` in a second terminal, in the same environment. Many tasks run at the same time then, so more than seven tables are done when tile seven fails.

## What went wrong, and what you write

| What went wrong | You write |
|---|---|
| A broken file, a wrong name, a mistake in the code | The program at the top of this page, then repair the rest |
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

## Exercise

`exercise/` has eleven weather stations around South Bend, Indiana. One file was cut off in the middle. `start.py` has the functions and three gaps.

```sh
cd exercise
python3 start.py
```

<details><summary>Hint 1</summary>

Each task is a `vg.Function` with `hot_days` and a `vg.File`. The name of a file without its two endings is `path.name.split(".")[0]`.

</details>

<details><summary>Hint 2</summary>

Two of the gaps are the same list, once with `if task.failed()` and once with `if not task.failed()`.

</details>

<details><summary>Answer</summary>

It is in `solution.py`. The broken station is `USC00124837`, and the year is 1934 with 52.3 hot days.

</details>

A hot day has 32 degrees Celsius or more. The year is the one with the most of them at an average station, from the stations that have data for nearly the whole year.

## The same step in other systems

- Slurm. `afterok` waits until all tasks of an array ended well, and `afterany` until they ended. https://slurm.schedmd.com/job_array.html
- Snakemake. `--keep-going` goes on with independent jobs, and `--retries` starts a failed job again. https://snakemake.readthedocs.io/en/stable/executing/cli.html
- Nextflow. `errorStrategy` with `ignore`, `finish`, or `retry`. https://docs.seqera.io/nextflow/reference/process/directives/error-strategy
- Ray. The other tasks go on, and `ray.get()` raises the error of its task, so each one gets a `try`. https://docs.ray.io/en/latest/ray-core/fault_tolerance/tasks.html
- Dask. `client.gather(futures, errors="skip")` and `retries=`. https://docs.dask.org/en/latest/futures.html
- Parsl. Tasks that do not depend on the failed one go on, `future.exception()` says what went wrong, and `retries` stands in the configuration. https://parsl.readthedocs.io/en/latest/userguide/workflows/exceptions.html

## Credit

Picture NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0. Weather data from the National Centers for Environmental Information of NOAA, Global Historical Climatology Network daily, public domain.
