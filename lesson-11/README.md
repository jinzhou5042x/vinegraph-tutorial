# When a Worker Disappears

After this video you can say which tasks run again when a machine is gone. You write nothing for it.

**Notebook.** [lesson-11.ipynb](lesson-11.ipynb) kills a worker in the middle of a run. Before it, [The Time Limit Is Up](../lesson-10). The installation is in [Run a Python Loop in Parallel](../lesson-01).

```sh
python3 how_sure.py                                          # in one terminal
vine_worker localhost 9000 --cores 4                         # in the second one
timeout -s KILL 7 vine_worker localhost 9000 --cores 4       # in the third one, killed after 7 seconds
```

## What runs again

| On the lost worker | What happens |
|---|---|
| A task that was running | It starts again on another worker |
| A result with a copy | It's read from the copy |
| A result without a copy that a task still needs | Its task runs again. When the inputs of that task are gone too, their tasks run first |
| A result that nobody needs any more | Nothing. When your program asks for it later, its task runs again |
| A folder that a command wrote | It has no copy, so it's made again when a task needs it |

**When is there a copy?** A result of at most 64 KB goes to your program at once. A larger one is copied when the tasks that read it are done, and otherwise after about ten seconds. When large results come faster than they can be copied, Vine Graph copies only some rounds of the graph and prints a notice.

## How a loss costs less

| It's gone | What helps |
|---|---|
| A long task | Tasks of minutes. A task of hours that was cut off starts from its beginning |
| A worker | `vine_factory`, so that a new one comes |
| All workers | Your program waits, and goes on with the next one |
| One worker after the other | One task probably takes all the memory. Give it `memory=`, as in [Memory, Cores, and GPUs](../lesson-09) |
| Many results that waited for their readers | `vg.Executor(params={"task-priority-mode": "depth-first"})`, so each result is used sooner |
| Your own program | `resume=`, as in [The Time Limit Is Up](../lesson-10) |

**A machine without power sends no message.** Your program asks each worker every 120 seconds whether it's still there, and waits up to 900 seconds for the answer. `vg.Executor(params={"keepalive-interval": 10, "keepalive-timeout": 30})` finds out in half a minute. With such short times a worker that answers slowly is thrown out with its results.

## A long graph in three systems

Sixty rounds with eight tasks each, and each task reads three results of the round before, 0.5 MB each. Two workers with two cores, and one of them was killed. The table counts the tasks that ran again, of 480. Each number is one run on 2026-12-29.

| Lost in round | 20 | 26 | 32 | 38 | 45 |
|---|---|---|---|---|---|
| Vine Graph | 2 | 3 | 3 | 2 | 2 |
| Parsl 2026.12.14, `retries=2` | 2 | 1 | 2 | 2 | 2 |
| Dask 2026.11.0 | 151 | 206 | 250 | 298 | 2 |
| Dask with `replicate(..., 2)` every ten rounds | 64 | 40 | 2 | 59 | 30 |

- [Dask](https://distributed.dask.org/en/latest/resilience.html) makes lost results again. It had deleted the rounds that nobody needed any more, so it went back to the first one. [`replicate`](https://distributed.dask.org/en/latest/api.html#distributed.Client.replicate) needs the Active Memory Manager switched off, because that one deletes second copies.
- [Parsl](https://parsl.readthedocs.io/en/latest/userguide/workflows/exceptions.html) brings every result into the memory of the program, which grew by 292 MB here. Vine Graph had at most 9 MB of copies at a time.
- [Snakemake](https://snakemake.readthedocs.io/en/stable/) and [Nextflow](https://docs.seqera.io/nextflow/) write every result to the shared disk, so a lost machine takes no finished result with it.
