# The Time Limit Is Up

After this video you can start a stopped program again, and only the rest runs.

```python
with vg.Executor(resume="unfinished") as ex:
    ex.run(tasks)
```

**Notebook.** [lesson-10.ipynb](lesson-10.ipynb) stops a program after ten seconds and starts it again. Before it, [Memory, Cores, and GPUs](../lesson-09). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## Resume or store?

| | `store="results"` | `resume="unfinished"` |
|---|---|---|
| It's for | Results that you want again, next week or in another program | The end of this one run |
| It takes | Tasks with `.set(cache=True)` | All results that have been computed, without a mark |
| After a stop | The finished ones are there | The finished ones are there |
| After a good end | They stay until you delete the folder | The folder is emptied |
| After a failed task | They stay | They stay, so you can repair the function and go on |

Both in one program work too, `vg.Executor(store="results", resume="unfinished")`.

## Three rules

1. The setting is in the program before the first start.
2. The folder is on a disk that stays and that all machines see, with room for the results. A scratch folder is good, and a home folder often has a quota. One program uses it at a time.
3. Each task is shorter than the time limit. A task that was cut off starts from its beginning.

The copies are made in the background, so after a kill the last few results can be missing, and their tasks run again.

## Two jobs in a row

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

## What runs in every run

- Tasks with a `vg.Shared` argument, and everything that reads them.
- Tasks that write a directory, while their result is needed.
- The builder of a `vg.Expand`. The tasks that it returned are kept.

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| Everything runs again | `resume=` was not there at the first start, or the folder is another one | Give a full path, `resume="/scratch/you/unfinished"` |
| Everything runs again after a good end | The folder is emptied at a good end | Use `store=` for results that you want again |
| `resume=path cannot be combined with local=True` | In the process of your program nothing is kept | Take one of the two away |
| The same task is cut off in each job | It takes longer than the time limit | Cut its file into parts, or ask for more time |

## Sources

- SGE, `man qsub`, the options `-hold_jid` and `-l h_rt`
- HTCondor, [what happens to a job that is evicted](https://htcondor.readthedocs.io/en/latest/users-manual/checkpointing.html)
