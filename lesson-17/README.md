# Lesson 17. When a worker disappears

After this lesson you can say which tasks run again when a worker is gone, and make a loss cost less.

Before it, [When a Result Can Go](../lesson-16). Next, Where the Time Goes. Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has the programs, the Hubble picture, and the same long graph for other systems. `lost.py` and `checks/moment.py` read the logs of your own last run.

## Which tasks run again?

| What was on the lost worker | What happens |
|---|---|
| A task that was running | It starts again on another worker, and what it had done is gone |
| A result with a copy, on your machine or on another worker | It is read from the copy, and no task runs |
| A result without a copy that a task still needs | Its task runs again. When the inputs of that task are gone too, their tasks run first |
| A result without a copy that no task needs any more | It stays lost |
| A result that your program asks for later | Its task runs again when you ask |
| An output directory of a command | The same as a result without a copy, because directories are never copied |

**When is a copy made?** A result of at most 64 KB is copied to your machine at once. The copy of a larger one waits until the tasks that read it are done, and ten seconds at most. When large results come faster than they can be copied, Vine Graph copies only some generations of the graph and prints a notice, and a loss then goes back up to 32 generations.

## Lose a worker on purpose

Start the program first. The fifteen seconds begin with the worker.

```sh
python3 one_file.py                                          # in the first terminal
vine_worker localhost 9123 --cores 2 --timeout 600           # in the second one
timeout -s KILL 15 vine_worker localhost 9123 --cores 2      # in the third one, and it says "Killed"
vine_worker localhost 9123 --cores 2 --timeout 600           # in the third one again, right after that
```

Then ask the log in the first terminal.

```sh
python3 lost.py
```

It printed this after our run, which took 40 seconds, and 34 without a loss.

```
Tue Dec 29 18:03:38 2026 a worker was lost
2 running tasks started again
20 results were made again
```

Your numbers differ, because they depend on the speed of your computer and on the moment. When we started the program and the workers in the same second, it was 29. A worker ends by itself when it has had no program for the time of `--timeout`, and Control C ends it at once.

macOS has no `timeout`, so start the worker without it and use `kill -9` with the number of its process after fifteen seconds. A killed worker leaves its folder `worker-...` in `/tmp`, which you can delete when no worker runs.

| File | What it is |
|---|---|
| `one_file.py` | The program of lessons 15 and 16, 64 tiles and 64 fits |
| `pipe.py` | Heat in the wall of a metal pipe, 8 strips over 60 steps. Each step reads three strips of the step before. It takes about 35 seconds with two workers of two cores |
| `lost.py` | Reads the log of the last run in this folder and prints the lost workers and what ran again |
| `checks/silent.py` | Stops a worker so that it says nothing more, and measures how long the program waits. `python3 checks/silent.py 10 20` sets both times in seconds, and without them it takes 17 minutes. It leaves the folders `s0` and `s1`, which you can delete |
| `checks/moment.py` | Counts what was on the lost worker of `one_file.py`. `python3 checks/moment.py vine-run-info/most-recent/vine-logs lanes.txt` |

## How a loss costs less

| What you see | What to do |
|---|---|
| Many results were made again | They waited for their readers without a copy. `params={"task-priority-mode": "depth-first"}` lets them be read sooner |
| Tasks of hours start again from zero | Cut them into shorter tasks. A task that is still running has nothing that could be copied |
| The program says that large outputs complete faster than the vault anchors them | The vault is the place of the copies. Copy less by making the results smaller, or accept that a loss goes back up to 32 steps |
| Copies stop in the middle of a run | They reached `params={"vault-disk-limit": ...}`, which is in GB, and a loss goes further back from then on |
| A worker is gone, and the program waits for it | A machine that lost its power sends no message. The manager asks each worker every `keepalive-interval` seconds (120) and gives up when it has waited `keepalive-timeout` seconds for the answer (900), so 15 to 17 minutes after the last sign. Both are entries of `params`. With short times a worker that answers slowly is thrown out with its results |
| Every worker is lost, one after the other | One task probably takes all the memory. Give it `memory=` as in lesson 10, and `retries=`, which also limits how often a task runs again after a lost worker |
| All workers are gone | The program waits, and goes on when a new worker comes. A factory (lesson 11) starts one for you |
| Your own program was killed | Its graph is gone too. `resume=` keeps the finished results in a folder (lesson 12) |

## Exercise

A loss after fifteen seconds cost 22 tasks in our run of `one_file.py`. Count your own with `lost.py` first. Then copy the program and change one line so that fewer than ten tasks run again. Then say why the line helps.

<details><summary>Hint 1</summary>20 of the 22 were clean tiles that waited for their fit on the lost worker. Can they wait for a shorter time?</details>

<details><summary>Hint 2</summary>Lesson 16 has a line that changes which task goes first.</details>

<details><summary>Answer</summary>

`params={"task-priority-mode": "depth-first"}` in `vg.Executor(...)`, as in `exercise/solution.py`. Each tile is fitted right after it was cleaned, so hardly any tile waits on a worker without a copy. In our run two tasks ran again, and both were running when the worker was killed.

</details>

## The same loss in other systems

The programs in `checks/chain/` run the graph of `pipe.py` on two workers with two cores. One of them is killed in the middle, and a new one takes its place. `steps.py` writes each call into a file and counts those that ran again. Each run needs a folder without `calls.txt` and `strips/` from the run before.

```sh
cd checks/chain
export CALLS=$PWD/calls.txt KILL=310 PORT=9123      # KILL=310 kills when 310 of the 480 steps have started
python3 chain_vine.py 256                           # the strips have 256 x 256 numbers, 0.5 MB
python3 chain_files.py 256                          # or chain_dask.py, chain_dask_copies.py, chain_parsl.py, chain_ray.py
```

| System | What we typed for a loss | Step 20 | 26 | 32 | 38 | 45 |
|---|---|---|---|---|---|---|
| Files that the program writes itself | `chain_files.py` writes each strip under another name, renames it, and skips those that are there | 4 | 4 | 4 | 4 | 2 |
| Vine Graph | nothing | 2 | 3 | 3 | 2 | 2 |
| Dask | nothing | 151 | 206 | 250 | 298 | 2 |
| Dask | `persist` and `replicate(..., 2)` every ten steps, and `active-memory-manager.start` set to `False` | 64 | 40 | 2 | 59 | 30 |
| Parsl | `retries=2` | 2 | 1 | 2 | 2 | 2 |

Tasks that ran again, of 489 in the graph, when the worker is killed at this step. Each number is one run, and the times are not compared. Dask went back to the first step in six of our eight runs. In the two others, three and two tasks ran again, because the second worker had all strips that were still needed.

- [Dask](https://distributed.dask.org/en/latest/resilience.html) 2026.11.0 computes lost results again, and it had deleted the strips that nobody needed any more, so it went back to the first step. With [`replicate`](https://distributed.dask.org/en/latest/api.html#distributed.Client.replicate) every tenth step stays on both workers. Its documentation says that the Active Memory Manager has to be off for that, because it deletes second copies.
- [Parsl](https://parsl.readthedocs.io/en/latest/userguide/workflows/exceptions.html) 2026.12.14 brings every result into the memory of the program, so with `retries` only the running tasks start again. The memory of the program grew by 292 MB. Vine Graph had 9 MB of copies at home at most, and the files of `chain_files.py` are 256 MB.
- [Ray](https://docs.ray.io/en/latest/ray-core/fault_tolerance/objects.html) also runs the tasks again that made a lost object, and their inputs before them when those are gone too, up to three times for each task. We have `chain_ray.py` and no measured number yet.
- [Snakemake](https://snakemake.readthedocs.io/en/stable/executing/cli.html) and Nextflow write every result to the shared disk, so a lost machine takes no finished result with it.
- [Slurm](https://slurm.schedmd.com/sacct.html) shows a job whose machine broke as `NODE_FAIL`. Whether it starts again depends on [`--requeue`](https://slurm.schedmd.com/sbatch.html) and on the settings of the cluster.
