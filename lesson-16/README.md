# Coming from Parsl or Ray

After this video you can find the call of Vine Graph for each call of Parsl or Ray that you use.

```python
count_tasks = [vg.Function(count_objects, tile) for tile in tiles]
total_task = vg.Function(sum, count_tasks)
with vg.Executor() as ex:
    print(ex.run(total_task).result())
```

**Notebook.** [lesson-16.ipynb](lesson-16.ipynb) has the same graph in the three systems. Before it, [Why a Graph?](../lesson-12). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## When a task starts

`vg.Function(f, x)` is a plan. `ex.run(task)` runs what the task needs and waits for it. `ex.submit(tasks)` starts them and goes on at once, as a call in Parsl or Ray does.

## From Parsl

| In Parsl | In Vine Graph | Good to know |
|---|---|---|
| `@python_app` and a call | `vg.Function(f, x)` | The function stays a plain one |
| `@bash_app` | `vg.Command("tool {x} > y.txt", x=...)` | |
| `@join_app` | `vg.Expand(builder, task)` | See [Tasks That Make Tasks](../lesson-18) |
| `future.result()` | `ex.run(task).result()` | Read results before the `with` block ends |
| `File("a.csv")` in `inputs` | `vg.File("a.csv")` as an argument | The file travels to the worker |
| `outputs=[File("b.csv")]` | `task.file("b.csv")` | |
| `@python_app(cache=True)` and checkpoints | `.set(cache=True)` and `store="results"` | The store also sees a change in a function that yours calls |
| `Config(executors=[HighThroughputExecutor(...)])` | `vg.Executor()` | At most 8 cores of this computer |
| A provider, `CondorProvider(...)` | `vine_factory -T condor` | See [Many Machines](../lesson-07) |
| `Config(retries=3)` | `.set(retries=3)` | A lost worker doesn't count, until you set it |
| `parsl_resource_specification` | `.set(cores=4, memory=8000)` | |

## From Ray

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

## Sources

- Parsl, [overview](https://parsl.readthedocs.io/en/stable/userguide/overview.html), [errors](https://parsl.readthedocs.io/en/stable/userguide/workflows/exceptions.html), [checkpoints](https://parsl.readthedocs.io/en/stable/userguide/workflows/checkpoints.html)
- Ray, [tasks](https://docs.ray.io/en/latest/ray-core/tasks.html), [lost tasks](https://docs.ray.io/en/latest/ray-core/fault_tolerance/tasks.html), [actors](https://docs.ray.io/en/latest/ray-core/actors.html)
