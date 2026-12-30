# Coming from Another System

After this video you can move a program that you have, piece by piece, and find the name of each call.

| You come from | Go to |
|---|---|
| Dask | [Dask](#dask) |
| Snakemake or Nextflow | [Snakemake](#snakemake), [Nextflow](#nextflow) |
| SGE, HTCondor, or a script around an array | [Job arrays](#job-arrays) |
| Parsl or Ray | [Parsl](#parsl), [Ray](#ray) |

**Notebook.** [lesson-10.ipynb](lesson-10.ipynb) has a program for each of them, with its output and one to practice. Before it, [Why Is It Slow?](../lesson-09). Which system is made for which work is in [Why Vine Graph?](../lesson-04). The installation is in [Run a Python Loop in Parallel](../lesson-01).

In the tables, `ex` is the open `vg.Executor`, `f` is your function, and `client` is the one of `dask.distributed`.

## Dask

```python
from ndcctools.vine_graph.adaptors import from_dask

tasks = from_dask(dict(total.dask))
with vg.Executor() as ex:
    print(ex.run(tasks[total.key]).result())
```

### Your graph

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| `total = dask.delayed(f)(x)`, `total.compute()` | `tasks = from_dask(dict(total.dask))`, `ex.run(tasks[total.key]).result()` | It runs only what `total` needs |
| The same, written new | `task = vg.Function(f, x)`, `ex.run(task).result()` | A list of tasks is an argument like any other |
| `dask.array`, `dask.bag` | `total = dask.delayed(x)` first, then the same two lines | `dask.delayed` puts the whole answer under one key |
| `dask.dataframe` | The same | Shuffles need `dask.config.set({"dataframe.shuffle.method": "tasks"})`. We haven't tried data frames for this class |
| A file that the graph opens by its path | The path goes to the task as text | Write complete paths, `Path("tiles").resolve()`, and the workers need the shared file system. With `vg.Function` and `vg.File(path)` the file travels |
| `dask.annotate(retries=...)` | `.set(...)` on the tasks of `from_dask`, before the run | `from_dask` doesn't read annotations |
| `get_client()` inside a task | `vg.Expand(builder, task)` | See [Tasks That Make Tasks](../lesson-13) |

### Futures

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| `client.submit(f, x)` | `ex.submit(vg.Function(f, x))` | It starts at once, and you get the task back |
| `client.map(f, xs)` | `ex.submit([vg.Function(f, x) for x in xs])` | |
| `client.gather(futures)` | `[task.result() for task in tasks]` | Read results before the `with` block ends |
| `as_completed(futures)` | `ex.as_completed(tasks)` | Submit them first |
| `future.cancel()` | `task.cancel()` | Tasks that read a cancelled one are cancelled too |
| `future.exception()` | `error.exception` of a `vg.TaskError` | |
| `client.scatter(model, broadcast=True)` | `shared={"model": model}` on the Executor, and `vg.Shared("model")` as the argument | Loaded once for each worker. Tasks that read it aren't kept in the store |

### Settings and machines

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| `Client()` on a laptop | `vg.Executor()` | It starts a worker with at most 8 cores |
| `SGECluster(...)`, `HTCondorCluster(...)` | `vine_factory -T uge` or `-T condor`, with `--max-workers 100` | See [Your Program on More Machines](../lesson-02) |
| `cluster.adapt(minimum=0, maximum=100)` | `--min-workers 0 --max-workers 100` | |
| `resources={"GPU": 1}`, threads for a task | `.set(cores=4, memory=8000, gpus=1)` | Memory is in megabytes |
| `retries=3` | `.set(retries=3, retry_on=OSError)` | |
| `KilledWorker` after 4 lost workers | A lost worker never ends a task, until you give `retries` | |
| `client.upload_file("helpers.py")` | `library_files={"helpers.py": "helpers.py"}`, `library_modules=["helpers"]` | See [When Something Goes Wrong](../lesson-03) |
| The dashboard | A bar in the terminal, and `vine_plot_run` after the run | |

### Results that stay

With `.set(cache=True)` on the tasks and `store="results"` on the Executor, a second start takes what is there. In the video 32 of 33 tasks come from the store. The sum runs again, because its argument is a list to which `dask.delayed` gives a new key in
every run.

### Only in Dask

`Lock`, `Semaphore`, `Queue`, `Variable`, `Event`, actors, `add_done_callback`, the asynchronous client, `client.run`, and the live page in the browser.

## Snakemake

| In Snakemake | In Vine Graph | Good to know |
|---|---|---|
| `shell: "tool {input} > {output}"` | `vg.Command("tool {x} > y.txt", x=...)` | You choose the names in braces |
| `input: "tiles/{tile}.npy"` | `tile=vg.File(path)` | A script that the command starts is an input too |
| `output: "counts/{tile}.txt"` | `task.file("count.txt")` | Each task has a folder of its own, so all of them can use one name |
| The wildcard `{tile}` | A loop over the files | |
| `expand(...)` as an input | A list of `task.file(name)` | The list is written into the command with spaces between |
| `rule all` | `ex.run(task)`, or a list of tasks | It runs what these tasks need |
| The files in your folder | `task.file(name).save(path)` | Without it, a file stays on the workers |
| `script:`, `run:` | `vg.Function(f, ...)` | It can read files, and results of other functions |
| `threads: 4`, `resources: mem_mb=8000` | `.set(cores=4, memory=8000)` | |
| `retries: 3` | `.set(retries=3)` | |
| `checkpoint` | `vg.Expand(builder, task)` | See [Tasks That Make Tasks](../lesson-13) |
| It runs what is out of date | `.set(cache=True)` and `store="results"` | Both look at the inputs, the arguments, and the code |
| `temp("x.txt")` | Nothing to write | A file that no task needs any more is deleted |
| `--cores 8` | `vg.Executor()` | At most 8 cores of this computer |
| `--executor ...` | `vine_factory` | See [Your Program on More Machines](../lesson-02) |

## Nextflow

| In Nextflow | In Vine Graph | Good to know |
|---|---|---|
| `process COUNT { ... }` | A function of yours that returns a `vg.Command` | |
| `channel.fromPath("tiles/*")` | `Path("tiles").glob("*")` | A channel is a list here |
| `input: path tile` | `tile=vg.File(path)`, or `tile=other.file("x.txt")` | |
| `input: val limit` | `limit=8` | The value is written into the command |
| `output: path "count.txt"` | `task.file("count.txt")` | |
| `stdout` | `task.result()` | |
| `publishDir` | `task.file(name).save(path)` | |
| `collect()` | A list as one argument | |
| `cpus 4`, `memory "8 GB"` | `.set(cores=4, memory=8000)` | |
| `errorStrategy "retry"`, `maxRetries 3` | `.set(retries=3)` | |
| `-resume` | `.set(cache=True)` and `store="results"` | Both know a file by its path, size, and time |
| `executor "sge"` | `vine_factory -T uge` | Nextflow submits a job for each task. A worker of Vine Graph takes many tasks |

### What is at home there

- Snakemake has the dry run, an environment for each rule, and reports.
- Nextflow has a container for each process, and nf-core has many finished pipelines.

You can run such a pipeline as one command of a graph, and a command can start a container that your cluster has.

## Job arrays

| | SGE | HTCondor | Vine Graph |
|---|---|---|---|
| How many | `-t 1-800` | `queue file matching files tiles/*.npy` | `for path in paths` |
| Which file | `$SGE_TASK_ID` | `$(file)` | `file=vg.File(path)` |
| Memory for one file | `-l h_vmem=2G` | `request_memory = 2000` | `.set(memory=2000)` |
| Cores for one file | `-pe smp 4` | `request_cpus = 4` | `.set(cores=4)` |
| How many jobs at a time | `-tc 10` | `max_materialize = 10` | `vine_factory --max-workers 10` |
| Look at them | `qstat` | `condor_q` | `ex.run(tasks)` waits and shows a bar |
| The outputs | One file for each job | One file for each job | `task.result()` is what the command printed, and `task.file(name)` is a file that it wrote |
| One has failed | Find its number, `qsub -t 7` | `max_retries = 2`, or submit it alone | The error names the task. Repair it and start the program again |
| A second step | `-hold_jid` | DAGMan | The task as an argument |

### The workers

An array asks for a machine for each file. With Vine Graph each job is a worker that takes one file after the other, so only the workers wait in the queue.

```sh
vine_factory -T uge login.example.edu 9000 \
    --cores 4 --memory 8000 --disk 16000 --min-workers 0 --max-workers 10
vine_factory -T condor login.example.edu 9000 \
    --cores 4 --memory 8000 --disk 16000 --min-workers 0 --max-workers 10
```

The program needs `vg.Executor(port=(9000, 9100), store="results")` for that, and `--memory` is for all four tasks of a worker together. On SGE the limit may count for each core, so ask your site. Everything else is in [Your Program on More Machines](../lesson-02).

## When a task starts

`vg.Function(f, x)` is a plan. `ex.run(task)` runs what the task needs and waits for it. `ex.submit(tasks)` starts them and goes on at once, as a call in Parsl or Ray does.

## Parsl

| In Parsl | In Vine Graph | Good to know |
|---|---|---|
| `@python_app` and a call | `vg.Function(f, x)` | The function stays a plain one |
| `@bash_app` | `vg.Command("tool {x} > y.txt", x=...)` | |
| `@join_app` | `vg.Expand(builder, task)` | See [Tasks That Make Tasks](../lesson-13) |
| `future.result()` | `ex.run(task).result()` | Read results before the `with` block ends |
| `File("a.csv")` in `inputs` | `vg.File("a.csv")` as an argument | The file travels to the worker |
| `outputs=[File("b.csv")]` | `task.file("b.csv")` | |
| `@python_app(cache=True)` and checkpoints | `.set(cache=True)` and `store="results"` | The store also sees a change in a function that yours calls |
| `Config(executors=[HighThroughputExecutor(...)])` | `vg.Executor()` | At most 8 cores of this computer |
| A provider, `CondorProvider(...)` | `vine_factory -T condor` | See [Your Program on More Machines](../lesson-02) |
| `Config(retries=3)` | `.set(retries=3)` | A lost worker doesn't count, until you set it |
| `parsl_resource_specification` | `.set(cores=4, memory=8000)` | |

## Ray

| In Ray | In Vine Graph | Good to know |
|---|---|---|
| `@ray.remote`, `f.remote(x)` | `vg.Function(f, x)` | |
| `f.remote(*refs)` | `vg.Function(f, *tasks)` | Without the star, the list is one argument, and the function gets a list |
| `ray.get(refs)` | `[task.result() for task in ex.run(tasks)]` | |
| `ray.wait(refs)` | `ex.as_completed(tasks)` | Submit them first |
| `ray.put(table)` | `vg.Function(f, x, table)` with the same `table` for all | It goes to each worker once. For a model that takes long to load there is `shared={"model": model}` and `vg.Shared("model")`, and tasks that read it aren't kept in the store |
| `f.options(num_cpus=4, num_gpus=1, memory=...)` | `.set(cores=4, gpus=1, memory=8000)` | Ray counts memory in bytes, Vine Graph in megabytes |
| `max_retries=5` | Nothing to write | A lost worker never ends a task |
| `retry_exceptions=[OSError]` | `.set(retries=3, retry_on=OSError)` | |
| A task that starts tasks | `vg.Expand(builder, task)` | |
| `num_returns=2` | `task[0]`, `task[1]` | An item of a result is an argument too |
| `ray.init()` | `vg.Executor()` | |
| `ray.cancel(ref)` | `task.cancel()` | |
| Actors | Only in Ray | |
| Ray Train, Tune, Serve | Only in Ray | A task can be one training run |

## Five lost workers

One task of ten seconds loses its worker five times, each time after it has started.

| | Starts of the task | What the program says | The setting for more |
|---|---|---|---|
| Vine Graph | 6 | The result | None needed |
| Ray | 4 | `NodeDiedError` | `max_retries`, 3 |
| Parsl | 1 | `BadStateException` | `retries`, 0 |

Each system ran once on 2026-12-29 on one host, with Ray 2.61.0 and Parsl 2026.12.14 and their own numbers of new starts. Parsl had `heartbeat_period=2` and `heartbeat_threshold=8`, so that it sees the loss early.

A task that eats up the memory of its machines goes on forever this way. `.set(retries=2)` ends it.

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| `No such file or directory: 'tiles/00.npy'` | The task runs in a folder of its own | Give Dask complete paths |
| `No module named 'dask'` on a worker | The graph has Dask's own functions in it | Dask 2024.12 or later in the environment of the workers |
| `'Array' object has no attribute 'key'` | `total` is an array, which has a key for each block | `total = dask.delayed(array)` first |
| `can't open file 'count_one.py'` | The script is in the command by its name | `{script}` with `script=vg.File("count_one.py")` |
| `a placeholder of a command line is a name in braces` | The braces belong to `awk` | Double them, `awk '{{print $1}}'` |
| The files aren't in your folder | Nobody saved them | `task.file(name).save(path)` inside the `with` block |
| `No such file or directory` for a file that the script opens by itself | The command runs in a folder of its own | Name the file in the command, `{limits}`, and give it with `vg.File` |
| All files run again after a copy of the data | The copies have other times | `cp -p`, or `rsync -t` |

## The numbers

Each program ran once on 2026-12-29. Snakemake 9.27.2 ran 17 jobs, and 2 after `touch tiles/07.npy`. Vine Graph ran 17 tasks, and 2 after it. Snakemake compares the content of small files, so it can skip a small file that has only a new time. The tiles have 2 MB each. Nextflow didn't run here, and its table follows the documentation.

## Sources

- Dask, [task graphs](https://docs.dask.org/en/stable/graphs.html), [futures](https://docs.dask.org/en/stable/futures.html), [memory](https://distributed.dask.org/en/stable/memory.html), [killed workers](https://distributed.dask.org/en/stable/killed.html)
- Snakemake, [rules](https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html), [the command line](https://snakemake.readthedocs.io/en/stable/executing/cli.html)
- Nextflow, [processes](https://docs.seqera.io/nextflow/process), [caching](https://docs.seqera.io/nextflow/cache-and-resume), [SGE](https://docs.seqera.io/nextflow/reference/executor/sge)
- SGE, `man qsub`
- HTCondor, [submitting many similar jobs](https://htcondor.readthedocs.io/en/latest/users-manual/submitting-a-job.html)
- Parsl, [overview](https://parsl.readthedocs.io/en/stable/userguide/overview.html), [errors](https://parsl.readthedocs.io/en/stable/userguide/workflows/exceptions.html), [checkpoints](https://parsl.readthedocs.io/en/stable/userguide/workflows/checkpoints.html)
- Ray, [tasks](https://docs.ray.io/en/latest/ray-core/tasks.html), [lost tasks](https://docs.ray.io/en/latest/ray-core/fault_tolerance/tasks.html), [actors](https://docs.ray.io/en/latest/ray-core/actors.html)
