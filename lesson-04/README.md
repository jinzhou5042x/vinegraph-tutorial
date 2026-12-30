# Why Vine Graph?

After this video you can say what Vine Graph does by itself, and when another system is the better choice.

```python
clean_tasks = [vg.Function(clean, vg.File(path)) for path in paths]
try_tasks = [vg.Function(try_often, task, seed)
             for seed, task in enumerate(clean_tasks)]
```

The second step gets the task that will make its data. That line is the graph.

**Notebook.** [lesson-04.ipynb](lesson-04.ipynb) has the programs of the video, and a run in which a machine dies. Before it, [When Something Goes Wrong](../lesson-03). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## Which one fits

| Your work | Take |
|---|---|
| Arrays or data frames that are larger than your memory | [Dask](https://docs.dask.org/en/latest/why.html) |
| Training a model on many graphics cards, serving it, actors | [Ray](https://docs.ray.io/en/latest/ray-overview/index.html) |
| Commands from file to file, with rules that a group shares | [Snakemake](https://snakemake.readthedocs.io/en/stable/) |
| Python apps on a supercomputer that has a ready configuration | [Parsl](https://parsl.readthedocs.io/en/latest/userguide/configuration/examples.html) |
| Functions and commands on many files, on machines that come and go | Vine Graph |

You can mix them. A training with Ray or a pipeline of Snakemake can be one task here, and `from_dask` takes a Dask graph as it is.

## The same call in each system

| | A call | The answer | Results from the last run |
|---|---|---|---|
| Vine Graph | `vg.Function(f, x)`, `vg.Command("tool {x}", x=...)` | `ex.run(task).result()` | `.set(cache=True)` and `store="results"` |
| Dask | `dask.delayed(f)(x)` | `total.compute()` | `persist` keeps them in memory while the cluster is up |
| Ray | `@ray.remote`, `f.remote(x)` | `ray.get(ref)` | In your own files |
| Parsl | `@python_app`, `f(x)` | `future.result()` | `cache=True` and [checkpoints](https://parsl.readthedocs.io/en/latest/userguide/workflows/checkpoints.html) |
| Snakemake | `rule` with `input`, `output`, `shell` | A file | The output files, checked by [code, inputs, times, parameters, and software](https://snakemake.readthedocs.io/en/stable/executing/cli.html) |

## What a graph knows

| Question during a run | Two loops | One graph |
|---|---|---|
| Which task can run now? | All of one loop, and then all of the next one | Each task whose inputs are there |
| Which data can be deleted? | You clean up | A result goes when its last reader is done |
| What has to be repaired after a loss? | You find out | The tasks that were running, and the results that somebody still needs |

Ten files, two steps, and eight cores took 9.2 seconds with two loops and 7.0 seconds with one graph, from the first start to the last end. With sixteen files both take the same time, because each loop fills all cores twice.

## What runs again when a machine is lost

| On the lost machine | What happens |
|---|---|
| A task that was running | It starts again on another worker |
| A result with a copy | It's read from the copy |
| A result without a copy that a task still needs | Its task runs again |
| A result that nobody needs any more | Nothing |

A result of at most 64 KB goes to your program at once. A larger one is copied when the tasks that read it are done, and otherwise after about ten seconds. The copies are gone when the program ends.

**A machine without power sends no message.** Your program asks each worker every 120 seconds whether it's still there, and waits up to 900 seconds for the answer.

## A long graph in three systems

Sixty rounds with eight tasks each, and each task reads three results of the round before, 0.5 MB each. Two workers with two cores on one computer, and one of them was killed. The table counts the tasks that ran again, of 480. Each number is one run on 2026-12-29.

| Lost in round | 20 | 26 | 32 | 38 | 45 |
|---|---|---|---|---|---|
| Vine Graph | 2 | 3 | 3 | 2 | 2 |
| Parsl 2026.12.14, `retries=2` | 2 | 1 | 2 | 2 | 2 |
| Dask 2026.11.0 | 151 | 206 | 250 | 298 | 2 |
| Dask with `replicate(..., 2)` every ten rounds | 64 | 40 | 2 | 59 | 30 |

- [Dask](https://distributed.dask.org/en/latest/resilience.html) makes lost results again. It had deleted the rounds that nobody needed any more, so it went back to the first one.
- [Parsl](https://parsl.readthedocs.io/en/latest/userguide/workflows/exceptions.html) brings every result into the memory of the program, which grew by 292 MB here. Vine Graph had at most 9 MB of copies at a time.
- [Snakemake](https://snakemake.readthedocs.io/en/stable/) writes every result to a shared disk, so a lost machine takes no finished result with it.

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| The second worker says `Connection refused` | The program has ended, or the port is another one | Start the program first, and read the port that it prints |
| The program ends before you can press Control C | Your files are done too fast | Take more files, or empty `my_results` |
| The program waits after both workers are gone | It needs a worker | Start one, and it goes on |

Next, **Change One Line, Run One Task**, the first video of Going Deeper.
