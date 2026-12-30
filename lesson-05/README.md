# Change One Line, Run One Task

After this video you can say before a run which tasks a change brings back, and when you can trust an old result.

```python
tables = [vg.Function(find, vg.File(path)).set(cache=True) for path in paths]
line = vg.Function(report, tables).set(cache=True)
with vg.Executor(store="results") as ex:
    print(ex.run(line).result())
```

A task can be an argument of another task. `report` waits for all the tables, and it runs again when one of them has changed.

**Notebook.** [lesson-05.ipynb](lesson-05.ipynb) has the program and every change of the video. Before it, [Why Vine Graph?](../lesson-04). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## What makes a task run again

| Change | It runs again |
|---|---|
| A line of its function, or of a function or a number that it uses | Yes |
| The text under the `def` | Yes |
| An argument | Yes |
| The path, the size, or the time of a `vg.File` | Yes |
| A result that it reads comes from a task that ran again | Yes |
| Any line in a module of your own that the function imports, also a comment | Yes |
| Another version of Python, or of an installed package that it imports | Yes |
| A comment or an empty line in the main program | No |
| Other tasks in the main program, or its name | No |
| The number of cores or workers | No |
| Back to a setting that you had before | No, its results are still in the store |
| A file that the function opens by itself, without `vg.File` | **No, and nobody tells you** |
| New data on a website or in a database | **No, and nobody tells you** |

For the last two rows, give the file as `vg.File(path)`, and leave `cache=True` away from a task that asks a website. When a function looks at the clock, give it the date as an argument.

## Good to know

- `cp` gives a copy a new time, and everything runs again. `cp -p` and `rsync -t` keep the time.
- A folder that you move has other paths, so its tasks run again.
- A task is kept only when each task that it reads has `cache=True` too.
- For random numbers, give the seed as an argument, `vg.Function(simulate, seed)`. Each seed has its own result then.
- The folder of the store grows with each setting that you try. Delete it when you want to start over, while no program uses it.

## A program that was stopped

```python
with vg.Executor(resume="unfinished") as ex:
    ex.run(tasks)
```

Start the same program again, and only the rest runs.

| | `store="results"` | `resume="unfinished"` |
|---|---|---|
| It's for | Results that you want again, next week or in another program | The end of this one run |
| It takes | Tasks with `.set(cache=True)` | All results that have been computed, without a mark |
| After a stop | The finished ones are there | The finished ones are there |
| After a good end | They stay until you delete the folder | The folder is emptied |
| After a failed task | They stay | They stay, so you can repair the function and go on |

Both in one program work too, `vg.Executor(store="results", resume="unfinished")`.

### Three rules

1. The setting is in the program before the first start.
2. The folder is on a disk that stays and that all machines see, with room for the results. A scratch folder is good, and a home folder often has a quota. One program uses it at a time.
3. Each task is shorter than the time limit. A task that was cut off starts from its beginning.

The copies are made in the background, so after a kill the last few results can be missing, and their tasks run again.

### Two jobs in a row

This is `job.sh` for SGE. When the program ends well, the folder of `resume` is empty, so a job that comes later would compute everything again. The file `finished` prevents that.

```sh
#!/bin/bash
#$ -S /bin/bash -cwd -V -pe smp 8 -l h_rt=02:00:00
[ -e finished ] || { python3 limits.py && touch finished; }
```

```sh
qsub -N limits job.sh
qsub -N limits2 -hold_jid limits job.sh
```

With HTCondor one job is enough. When its machine is needed for something else, HTCondor stops the job and starts it again on another machine, where the same program goes on. The folder has to be on a disk that both machines see.

Delete `finished` before you compute with new data. We have not submitted these jobs. They follow the manuals of the batch systems.

### What runs in every run

- Tasks with a `vg.Shared` argument, and everything that reads them.
- Tasks that write a directory, while their result is needed.
- The builder of a `vg.Expand`. The tasks that it returned are kept.

## Errors and surprises

| You see | What happened | You do this |
|---|---|---|
| Nothing, and the answer is old | The function opens a file by its name, and the file has changed | Give it to the task with `vg.File(path)` |
| Everything runs again after a comment | The comment is in a module of your own, and a module counts as a whole file | Keep functions that change often in a module of their own |
| `it reads Task(..), whose function is not cache=True` | The task reads one that is not kept | `.set(cache=True)` on that one as well |
| `0 hits, 0 stored` | There is a store, and no task has `cache=True` | Mark the tasks |
| Everything runs again | `resume=` was not there at the first start, or the folder is another one | Give a full path, `resume="/scratch/you/unfinished"` |
| Everything runs again after a good end | The folder is emptied at a good end | Use `store=` for results that you want again |
| `resume=path cannot be combined with local=True` | In the process of your program nothing is kept | Take one of the two away |
| The same task is cut off in each job | It takes longer than the time limit | Cut its file into parts, or ask for more time |

## Sources

- SGE, `man qsub`, the options `-hold_jid` and `-l h_rt`
- HTCondor, [what happens to a job that is evicted](https://htcondor.readthedocs.io/en/latest/users-manual/checkpointing.html)
