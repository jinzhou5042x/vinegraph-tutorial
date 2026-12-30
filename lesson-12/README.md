# Lesson 12. Compute it once

After this lesson you can start a stopped program again so that only the rest runs, and you can say before a run which tasks a change brings back.

Before it, [On a Cluster](../lesson-11). Next, [Plot a Run](../lesson-13). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Notebook.** [lesson-12.ipynb](lesson-12.ipynb) has the programs, their runs, and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

## The code

| You want | You write |
|---|---|
| A program that goes on after a stop | `vg.Executor(port=9123, resume="folder")` |
| Results that stay for the next runs | `.set(cache=True)` on the tasks, and `vg.Executor(..., store="folder")` |
| Both | `vg.Executor(..., resume="run", store="kept")` |
| To forget everything | Delete the folder while no program uses it |
| A file whose changes count | `vg.File(path)` as the argument |
| Data from the internet that is kept | A function of your own that downloads, `vg.Function(fetch, name, month).set(cache=True)`. The month is there for the key, so a new month brings new data |
| A result that is new each time | No `cache=True`. After a stop, `resume` still takes what was finished in the stopped run |
| One store for several programs | The same path in each of them. They may run at the same time |

## A program in a job

This is `run.slurm`, the program of the notebook as a job with a time limit of eight hours.

```sh
#!/bin/bash
#SBATCH --time=08:00:00
#SBATCH --cpus-per-task=2 --mem=4000M
python3 count_colors.py
```

Submit it twice, with the number that Slurm gives to the first job.

```sh
sbatch run.slurm
sbatch --dependency=afternotok:4711 --kill-on-invalid-dep=yes run.slurm
```

The second job starts when the first one has failed or its time is up. When the first one ends well, the second one is cancelled.

For three jobs or more, let the program leave a mark at a good end, and make each job wait with `afterany` for the one before it. A cancelled job counts as failed for the next one, which would then compute everything again. Write this as the last line of `run.slurm`.

```sh
[ -e finished ] || { python3 count_colors.py && touch finished; }
```

- Give the program a name and a range of ports, `port=(9000, 9100), name="colors-ana"`, and start the workers with `-M colors-ana` as in the lesson before. The second job may run on another machine, and the workers find it by its name.
- The folder of `resume` is on a disk that all machines see, and only one program uses it at a time.
- Each task has to be shorter than the time limit. A task that was cut off starts from zero in the next job.
- When the machine of your program restarts, a factory that ran on it is gone too. Start it again beside the program.
- We have not run these lines on a real Slurm. They follow its documentation.

## What makes a task new

| Change | The task runs again |
|---|---|
| A line of its function, or of a function or a number that it uses | Yes |
| An argument | Yes |
| The path, the size, or the time of the last change of a `vg.File` | Yes |
| A result that it reads comes from a task that ran again | Yes |
| Any line in a module of your own that the function imports, also a comment, or its time, as after `touch` or `git checkout` | Yes |
| Another version of Python, or of an installed package that it imports | Yes |
| A comment, an empty line, or other tasks in the main program | No |
| The name or the folder of the main program | No, as long as the paths of its files stay the same |
| The number of workers, their size, or `cores=` and `memory=` | No |
| A file that the function opens by itself, without `vg.File` | **No, and nobody tells you** |
| A program that a `vg.Command` starts, compiled again under the same path | **No, and nobody tells you.** Give the program too, `vg.Command("./{tool} {data}", tool=vg.File("count"), ...)` |

`cp` and `touch` change the time of a file, and `cp -p` keeps it. A folder that you move has other paths, so its tasks run again.

## What `resume` keeps

- It keeps the results of all tasks that return a value or write files, and `cache=True` is not needed.
- It has to be in the program before the first start. The folder needs room for the results, and a home folder often has a quota, so take a scratch folder that stays.
- The copies are made in the background. After a kill the last few results can be missing, and their tasks run again.
- A run that ends well empties the folder. After a failed task, control C, or a kill it stays.
- Builders of a `vg.Expand`, tasks that write a directory, and tasks with a `vg.Shared` argument run again in each run.
- It needs a worker. With `local=True` you get an error.

## Errors and surprises

| You see | What happened | You do this |
|---|---|---|
| Nothing, and the answer is old | The function opens a file by its name, and the file has changed | Give it to the task with `vg.File(path)` |
| Everything runs again after a comment | The comment is in a module of your own, and a module counts as a whole file | Keep functions that change often in a module of their own |
| Everything runs again after a copy of the data | The copy has another time | `cp -p` or `rsync -t` |
| `tasks of count_lines are not cached: it reads a URL, whose content may change` | A task with `cache=True` has a `vg.URL` | Download in a function of your own, as in `fetch.py` of the notebook |
| `it reads Task(..), whose function is not cache=True` | A task is kept only when each task that it reads is kept too | `.set(cache=True)` on that one as well |
| `it reads a shared object` or `its code imports modules by a computed name` | Vine Graph cannot see what such a task depends on | Leave it out of the store, or pass the value as an argument |
| `0 hits, 0 stored` | There is a store, and no task has `cache=True` | Mark the tasks |

## Sources

- Slurm, [sbatch with `afternotok`](https://slurm.schedmd.com/sbatch.html)
- Dask, [what happens when a part of it fails](https://distributed.dask.org/en/latest/resilience.html). In our test the whole system stopped with the program. A scheduler that runs on its own keeps results that you [publish](https://distributed.dask.org/en/latest/publish.html) in memory
- Ray, [failures and retries of tasks](https://docs.ray.io/en/latest/ray-core/fault_tolerance/tasks.html)
- Parsl, [caching and checkpoints](https://parsl.readthedocs.io/en/stable/userguide/workflows/checkpoints.html). The page says that changes inside the app do not invalidate cached values
- Snakemake, [`--rerun-incomplete` and `--rerun-triggers`](https://snakemake.readthedocs.io/en/stable/executing/cli.html). A module that you name as an input of the rule counts too
- Nextflow, [`-resume` and what is in its hash](https://docs.seqera.io/nextflow/cache-and-resume)
- joblib, [Memory](https://joblib.readthedocs.io/en/stable/user_guide/memory.html)
