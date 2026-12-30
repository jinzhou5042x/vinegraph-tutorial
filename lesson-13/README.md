# Coming from a Job Array

After this video you can move a job array to Vine Graph, and the script that does the work stays as it is.

```python
tasks = [vg.Command("python3 {script} {file}", script=vg.File("count_one.py"),
                    file=vg.File(path)).set(cache=True, memory=2000)
         for path in paths]
```

**Notebook.** [lesson-13.ipynb](lesson-13.ipynb) has the array and the graph. Before it, [Why a Graph?](../lesson-12). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## The options side by side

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

## The workers

An array asks for a machine for each file. With Vine Graph each job is a worker that takes one file after the other, so only the workers wait in the queue.

```sh
vine_factory -T uge login.example.edu 9000 \
    --cores 4 --memory 8000 --disk 16000 --min-workers 0 --max-workers 10
vine_factory -T condor login.example.edu 9000 \
    --cores 4 --memory 8000 --disk 16000 --min-workers 0 --max-workers 10
```

The program needs `vg.Executor(port=(9000, 9100), store="results")` for that, and `--memory` is for all four tasks of a worker together. On SGE the limit may count for each core, so ask your site. Everything else is in [Many Machines](../lesson-07).

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| `No such file or directory` for a file that the script opens by itself | The command runs in a folder of its own | Name the file in the command, `{limits}`, and give it with `vg.File` |
| `python3: can't open file 'count_one.py'` | The script is in the text of the command by its name | `{script}` with `script=vg.File("count_one.py")` |
| All files run again after a copy of the data | The copies have other times | `cp -p`, or `rsync -t` |

## Sources

- SGE, `man qsub`
- HTCondor, [submitting many similar jobs](https://htcondor.readthedocs.io/en/latest/users-manual/submitting-a-job.html)
