# Coming from Dask

After this video you can run a Dask graph on the workers of Vine Graph, and write your futures anew.

```python
from ndcctools.vine_graph.adaptors import from_dask

tasks = from_dask(dict(total.dask))
with vg.Executor() as ex:
    print(ex.run(tasks[total.key]).result())
```

**Notebook.** [lesson-14.ipynb](lesson-14.ipynb) has a graph with `dask.delayed`, the same graph in Vine Graph, and a program with futures. Before it, [Why a Graph?](../lesson-12). The installation is in [Run a Python Loop in Parallel](../lesson-01),
and this video needs `pip install "dask[array]"` too.

In the tables, `ex` is the open `vg.Executor`, `f` is your function, and `client` is the one of `dask.distributed`.

## Your graph

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| `total = dask.delayed(f)(x)`, `total.compute()` | `tasks = from_dask(dict(total.dask))`, `ex.run(tasks[total.key]).result()` | It runs only what `total` needs |
| The same, written new | `task = vg.Function(f, x)`, `ex.run(task).result()` | A list of tasks is an argument like any other |
| `dask.array`, `dask.bag` | `total = dask.delayed(x)` first, then the same two lines | `dask.delayed` puts the whole answer under one key |
| `dask.dataframe` | The same | Shuffles need `dask.config.set({"dataframe.shuffle.method": "tasks"})`. We haven't tried data frames for this class |
| A file that the graph opens by its path | The path goes to the task as text | Write complete paths, `Path("tiles").resolve()`, and the workers need the shared file system. With `vg.Function` and `vg.File(path)` the file travels |
| `dask.annotate(retries=...)` | `.set(...)` on the tasks of `from_dask`, before the run | `from_dask` doesn't read annotations |
| `get_client()` inside a task | `vg.Expand(builder, task)` | See [Tasks That Make Tasks](../lesson-18) |

## Futures

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| `client.submit(f, x)` | `ex.submit(vg.Function(f, x))` | It starts at once, and you get the task back |
| `client.map(f, xs)` | `ex.submit([vg.Function(f, x) for x in xs])` | |
| `client.gather(futures)` | `[task.result() for task in tasks]` | Read results before the `with` block ends |
| `as_completed(futures)` | `ex.as_completed(tasks)` | Submit them first |
| `future.cancel()` | `task.cancel()` | Tasks that read a cancelled one are cancelled too |
| `future.exception()` | `error.exception` of a `vg.TaskError` | |
| `client.scatter(model, broadcast=True)` | `shared={"model": model}` on the Executor, and `vg.Shared("model")` as the argument | Loaded once for each worker. Tasks that read it aren't kept in the store |

## Settings and machines

| In Dask | In Vine Graph | Good to know |
|---|---|---|
| `Client()` on a laptop | `vg.Executor()` | It starts a worker with at most 8 cores |
| `SGECluster(...)`, `HTCondorCluster(...)` | `vine_factory -T uge` or `-T condor`, with `--max-workers 100` | See [Many Machines](../lesson-07) |
| `cluster.adapt(minimum=0, maximum=100)` | `--min-workers 0 --max-workers 100` | |
| `resources={"GPU": 1}`, threads for a task | `.set(cores=4, memory=8000, gpus=1)` | Memory is in megabytes |
| `retries=3` | `.set(retries=3, retry_on=OSError)` | |
| `KilledWorker` after 4 lost workers | A lost worker never ends a task, until you give `retries` | |
| `client.upload_file("helpers.py")` | `library_files={"helpers.py": "helpers.py"}`, `library_modules=["helpers"]` | See [What a Worker Lacks](../lesson-08) |
| The dashboard | A bar in the terminal, and `vine_plot_run` after the run | |

## Results that stay

With `.set(cache=True)` on the tasks and `store="results"` on the Executor, a second start takes what is there. In the video 32 of 33 tasks come from the store. The sum runs again, because its argument is a list to which `dask.delayed` gives a new key in
every run.

## Only in Dask

`Lock`, `Semaphore`, `Queue`, `Variable`, `Event`, actors, `add_done_callback`, the asynchronous client, `client.run`, and the live page in the browser.

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| `No such file or directory: 'tiles/00.npy'` | The task runs in a folder of its own | Give Dask complete paths |
| `No module named 'dask'` on a worker | The graph has Dask's own functions in it | Dask 2024.12 or later in the environment of the workers |
| `'Array' object has no attribute 'key'` | `total` is an array, which has a key for each block | `total = dask.delayed(array)` first |

## The lost worker

298 and 2 tasks come from the runs of [When a Worker Disappears](../lesson-11). A graph has 480 tasks in 60 rounds, and one of two workers is lost in round 38. Each system ran once on 2026-12-29, with Dask 2026.11.0.

## Sources

- Dask, [task graphs](https://docs.dask.org/en/stable/graphs.html), [futures](https://docs.dask.org/en/stable/futures.html), [memory](https://distributed.dask.org/en/stable/memory.html), [killed workers](https://distributed.dask.org/en/stable/killed.html)
