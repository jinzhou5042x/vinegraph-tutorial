# Lesson 4. Vine Graph as a one stop solution

After this lesson you can pick the line of Vine Graph for your own work, when you know the same need from Dask, Ray, Parsl, Snakemake, or Nextflow.

Before it, [Your First Graph](../lesson-03). Next, [Many Tasks, Files, and Commands](../lesson-05).

**Notebook.** [lesson-04.ipynb](lesson-04.ipynb) has the programs, their runs, and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

## What you want, and how to say it

| You want | You may know it from | In Vine Graph |
|---|---|---|
| Tasks that start right away | Dask, Ray, Parsl | `ex.submit(task)`, `ex.as_completed(tasks)` |
| Only what the answer needs | Dask, Snakemake | `ex.run(task)` |
| Arrays and data frames | Dask, and Ray runs such graphs too | `from_dask(graph)` |
| GPUs and retries | Ray | `task.set(gpus=1, retries=3, retry_on=ConnectionError)` |
| One model for many tasks | Ray, Dask | `vg.Executor(shared={"model": model})` and `vg.Shared("model")` |
| Tasks that make tasks | Dask, Ray, Parsl, Snakemake | `vg.Expand(builder, task)` |
| Python and shell together | Parsl, Snakemake | `vg.Function` and `vg.Command` |
| Files, and skip what is done | Parsl, Snakemake, Nextflow | `vg.File`, `task.set(cache=True)`, and `vg.Executor(store="results")` |
| Go on after a crash | Nextflow, Parsl | `vg.Executor(port=9123, resume="my-run")` |
| A fixed second port for a firewall | Dask, Ray | `vg.Executor(port=(9123, 9124))` |
| Cores and memory for a task | Ray, Snakemake | `task.set(cores=4, memory=8000)` |
| Several files from one command | Snakemake, Parsl | `task.set(outputs=["a.csv", "b.csv"])` and `task.file("a.csv")` |

`cache=True` on a task needs `store=` on the Executor. A task is kept only when every task that it reads has `cache=True` too. Tasks that read a `vg.URL` or a `vg.Shared` object run every time. `resume` works with workers.

### Before a run of several days

- Keep the folder of your data. The store knows a `vg.File` by its path, so data in another folder is computed again. The name of your program can change.
- Give every input file with `vg.File`. The store compares path, size, and time of these files, and it cannot see a file that a function opens by itself.
- Tasks that read a shared object run again after a stop, also with `resume`. Give a large table with `vg.File` when that would hurt.
- A task with `gpus=` loads the shared object anew each time.
- `retries=3` also ends a task whose worker is lost too often. Without `retries` a lost worker never ends a task. So set it on a task that may use up the memory of its machine.

## Coming from Dask

`dask.delayed` graphs, arrays, and bags go in as they are. Futures get a new line each. The last part lists what Vine Graph does not have today.

The names in the table are `ex` for the open `vg.Executor`, `f` for your function, and `client` for the one of `dask.distributed`.

### Your graph

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| `total = dask.delayed(f)(x)`, `total.compute()` | `key_tasks = from_dask(dict(total.dask))`, `ex.run(key_tasks[total.key]).result()` | `count_from_dask.py` in the notebook is such a program. Vine Graph runs only what the task needs |
| The same, written new | `task = vg.Function(f, x)`, `ex.run(task).result()` | A list of tasks is an argument like any other |
| `dask.array`, `dask.bag` | `whole = dask.delayed(x)`, then `from_dask(dict(whole.dask))[whole.key]` | `dask.delayed` puts the whole answer under one key. `one_stop_4.py` does this with an array |
| `dask.dataframe` | The same two lines | Shuffles need `dask.config.set({"dataframe.shuffle.method": "tasks"})`, also for `bag.groupby`. Not tried for this class yet |
| Files that a Dask graph opens by path | The path goes to the task as text | The workers need the shared file system. In a `vg.Function` use `vg.File(path)`, and the file travels |
| `dask.annotate(resources=..., retries=...)` | `.set(...)` on the tasks in `key_tasks`, before the run | `from_dask` does not read annotations |
| `get_client()` inside a task | `vg.Expand(builder, task)` | The builder runs in your program and gets the value |

### Futures

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| `client.submit(f, x)` | `ex.submit(vg.Function(f, x))` | It starts at once, and you get the task back |
| `client.map(f, xs)` | `ex.submit([vg.Function(f, x) for x in xs])` | |
| `client.gather(futures)` | `[task.result() for task in tasks]` | Read results before the `with` block ends |
| `as_completed(futures)` | `ex.as_completed(tasks)` | Submit them first. `.add(task)` works too |
| `future.cancel()`, `future.exception()` | `task.cancel()`, and `error.exception` of a `vg.TaskError` | Tasks that read a cancelled one are cancelled too |
| Holding a future | A result that you have read, or that no task reads, stays while you hold the task | A result that another task has read goes away. Asking again computes it again |
| `client.persist(x)` | Part of it. `.set(cache=True)` with `store="results"` serves every later reader from the disk of your program | `params={"release-outputs": 0}` keeps every result on the workers |
| `client.scatter(model, broadcast=True)` | `shared={"model": model}` on the Executor and `vg.Shared("model")` as the argument | Given before the run. A worker that joins later loads it too. Its tasks are never cached, and with `resume` they run again. A task with `gpus=` loads it anew each time |
| The same, for days of work | `vg.File("table.npy")` as the argument | Sent once to each worker, and the tasks can be cached and resumed |

### Resources and trouble

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| `resources={"GPU": 1}`, threads per task | `.set(cores=4, memory=8000, gpus=1)` | Memory is in MB, a request and not a limit. Labels of your own, not there today |
| `retries=3` | `.set(retries=3, retry_on=OSError)` | The same number then limits lost workers for each attempt |
| `allowed-failures: 3`, `KilledWorker` | No limit without `retries` | A task that eats the memory of its workers goes on forever. `retries=2` ends it with the reason `workers` |
| Spill, pause, and restart at 95 percent of memory | Results are files on the disk of the worker | A limit on the memory of a running task, not there today |
| The scheduler dies | `vg.Executor(port=9123, resume="my-run")`, and the same command again | Dask documents that the record of the computation is lost |

### Cluster

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| `Client()` on a laptop | `vg.Executor(port=9123)` and `vine_worker localhost 9123 --cores 8` in a second terminal | `local=True` runs one task at a time, like `scheduler="synchronous"` |
| `SLURMCluster(...)`, `cluster.adapt(minimum=0, maximum=100)` | `vine_factory -T slurm --min-workers 0 --max-workers 100 HOST 9123` | Also `condor`, `uge`, `pbs`, and `lsf`. Not tried on Slurm for this class yet |
| `client.upload_file("helpers.py")` | `library_files={"helpers.py": "helpers.py"}`, `library_modules=["helpers"]` | |
| The same environment everywhere | The same rule. `poncho_package_create "$CONDA_PREFIX" env.tar.gz`, `vine_factory --poncho-env env.tar.gz` | `from_dask` needs Dask 2024.12 or later, also on the workers |
| Workers behind a firewall | `port=(9123, 9124)` | With one number, results use a second port that the system picks |
| Worker plugin, `setup()` | `library_modules` imports once, `shared` loads once | `teardown()`, `client.run()`, not there today |

### Looking at a run

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| Dashboard | A bar in the terminal, `ex.progress()`, `ex.capacity()` | A live page in the browser, not there today |
| `performance_report("run.html")` | `vine_plot_run --log vine-run-info/most-recent` after the run | 21 pictures and one HTML page. `local=True` leaves no log |

### Not there today

`Lock`, `Semaphore`, `Queue`, `Variable`, `Event`, actors, `add_done_callback`, the asynchronous client, and `client.run`.

## The times

The programs are in the notebook. All runs used `local=True` and one core on 2026-12-29.

| Program | First run | Second run | From the store |
|---|---|---|---|
| `count_files.py`, one tile touched in between | 36.5 s | 3.4 s | 15 of 17 |
| `one_stop_3.py`, a new word in the note in between | 38.0 s | 2.0 s | 17 of 19, the cut and the counts |
| `one_stop_helper.py`, `8` becomes `12` in the helper | 37.3 s | 37.1 s | 1 of 19, the cut |
| `one_stop_helper.py`, a new comment in the helper | 37.3 s | 1.6 s | 17 of 19, the cut and the counts |

`one_stop.py` also ran once with `local=True` and then with a worker, both with the same store. The second run took all 17 kept results from the store.

## The killed worker

The graph of lesson 2 with 9 tiles ran in all four systems. Each one has two workers with 4 cores. One second after the first four fits have started, one worker is killed, and the programs count how often each function is called. They are in [other-systems/lesson-04/loss](../other-systems/lesson-04/loss), and the other folders beside it have the counts of the 16 tiles in Dask, Ray, Parsl, and Snakemake.

| | `clean` | `fit` | `report` | Calls that ran again |
|---|---|---|---|---|
| Without a loss | 9 | 9 | 1 | 0 |
| Vine Graph | 12 | 13 | 1 | 7 |
| Dask | 13 | 13 | 1 | 8 |
| Ray | 14 | 12 | 1 | 8 |
| Parsl with `retries=2` | 9 | 13 | 1 | 4 |
| Parsl with its defaults | 9 | 8 | 0 | The report fails |

Each system ran once on 2026-12-29, on one host. The numbers change a little from run to run, because they depend on what runs at the moment of the
kill. Parsl ran with `heartbeat_period=2` and `heartbeat_threshold=8`, so that it notices the loss after 8 seconds. By default that takes 120.

### Five killed workers

One task of ten seconds loses its worker five times, each time after it has started. All of them use the default number of new starts.

| | Starts of the task | What the program says | The setting for more |
|---|---|---|---|
| Dask | 4 | `KilledWorker` | `distributed.scheduler.allowed-failures`, 3 |
| Ray | 4 | `NodeDiedError` | `max_retries`, 3 |
| Parsl | 1 | `BadStateException` | `retries`, 0 |
| Vine Graph | 6 | The result | No limit, until you give `retries` |

Each system ran once on 2026-12-29, on one host. Parsl had `heartbeat_period=2` and `heartbeat_threshold=8` again, so that the loss shows early. That does not change the number of starts.

There is no comparison of speed here, because one run on one host shows nothing about a cluster. The runs used Dask 2026.11.0, Ray 2.61.0, Parsl 2026.12.14, Snakemake 9.27.2, and Python 3.14.

## Where the statements come from

- Vine Graph, the manual `doc/manuals/taskvine/vine-graph.md`
- Dask, [Resilience](https://distributed.dask.org/en/stable/resilience.html), [Managing Memory](https://distributed.dask.org/en/stable/memory.html), [Killed workers](https://distributed.dask.org/en/stable/killed.html), and
  [Dask-Jobqueue](https://jobqueue.dask.org/en/latest/)
- Ray, [Objects](https://docs.ray.io/en/latest/ray-core/objects.html), [Object fault tolerance](https://docs.ray.io/en/latest/ray-core/fault_tolerance/objects.html),
  and [Object spilling](https://docs.ray.io/en/latest/ray-core/objects/object-spilling.html)
- Parsl, [Overview](https://parsl.readthedocs.io/en/stable/userguide/overview.html), [Error handling](https://parsl.readthedocs.io/en/stable/userguide/workflows/exceptions.html),
  and [Checkpointing](https://parsl.readthedocs.io/en/stable/userguide/workflows/checkpoints.html)
- [Snakemake](https://snakemake.readthedocs.io/en/stable/tutorial/basics.html) and [Nextflow](https://www.nextflow.io/docs/latest/cache-and-resume.html)
