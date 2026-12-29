# Lesson 11. On a cluster

After this lesson you can start workers through Slurm, HTCondor, or SGE, see them connect, and find out why one does not come.

Before it, [What a Task Needs](../lesson-10). Next, [Compute It Once](../lesson-12). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has the programs and the data of this lesson.

## The programs

You need the environment of lesson 3, and `numpy`, `scipy`, and `pillow`.

| File | What it is |
|---|---|
| `count_colors.py`, `sky.py` | Counts the objects in the red, the green, and the blue part of the Hubble picture. Its `Executor` has a name and a range of ports |
| `workers.sh` | The command for the workers on Slurm. Change the partition |
| `worker.slurm` | The job script that you would write by hand |

**Take a name of your own first.** Replace `galaxies-ana` in `count_colors.py` and in `workers.sh`, for example by `galaxies-` and your login name. The list is public, and workers go to any program with the name that they look for.

Then try it without a cluster. Stop a worker that still runs, with control C, and open two terminals in the folder of the files.

```sh
python3 count_colors.py                                                                                  # in the first terminal
vine_factory -T local -M galaxies-ana --cores 1 --memory 2000 --disk 2000 --min-workers 0 --max-workers 2     # in the second one
```

After one or two minutes two workers start on your own computer, and about a minute later the program prints `4753 objects in red`, `5225 objects in green`, and `4745 objects in blue`. Then stop the factory with control C. It ends its workers too.

## The command for your cluster

Start it in a folder that all machines of the cluster see, with your environment active, and inside `tmux`. `tmux attach` finds it again on the same login machine.

**Slurm**

```sh
vine_factory -T slurm -M galaxies-ana \
    --cores 4 --memory 8000 --disk 16000 \
    --min-workers 0 --max-workers 10 \
    --batch-options="--time=02:00:00 --partition=NAME"
```

**SGE.** The name of the system is `uge`. The factory asks for the cores with `-pe smp 4`, and `qconf -spl` lists the names of your site. When `smp` is missing there, ask your site. On many sites `h_vmem` counts for each core, so four cores with `--memory 8000` ask for 32 GB there. Then write a quarter of the memory of the job in your line, and tell the worker the whole number with `--extra-options="--memory 8000"`. Ask your site which way it counts.

```sh
vine_factory -T uge -M galaxies-ana \
    --cores 4 --memory 8000 --disk 16000 \
    --min-workers 0 --max-workers 10 \
    --batch-options="-l h_rt=02:00:00"
```

**HTCondor.** Without `--memory` and `--disk` a worker gets very little of both. HTCondor sends `vine_worker` along, so the folder needs no shared disk. The factory refuses a folder in `/afs`.

```sh
vine_factory -T condor -M galaxies-ana \
    --cores 4 --memory 8000 --disk 16000 \
    --min-workers 0 --max-workers 10
```

**HTCondor without a shared disk** gets the environment in one file. Slurm and SGE send no files, so with them the environment has to be in a shared folder. It has a few hundred megabytes, and each worker unpacks it once.

```sh
poncho_package_create "$CONDA_PREFIX" env.tar.gz
vine_factory --poncho-env env.tar.gz -T condor ...
```

We ran these commands against a stand-in that writes down what each batch system is asked for. Your site can have rules of its own.

## The options

| You want | You write |
|---|---|
| More workers | `--max-workers 100`. Each factory counts all workers of the program, also those of another factory |
| More than five jobs in the queue at a time | `--workers-per-cycle 20` |
| No jobs while your program has nothing to do | `--min-workers 0`. The default is 5 |
| Fewer workers for the same tasks | `--tasks-per-worker 8`. Without it the factory asks for one worker for each waiting task |
| Workers with GPUs | `--gpus 1`, and what your site asks for in `--batch-options` |
| Workers that wait longer for the next task | `--timeout 900`. The default is 300 seconds, and then the job ends |
| Another option of your batch system | `--batch-options="..."`. The text goes to `sbatch` or `qsub`, or into the submit file of HTCondor, as it is |
| Workers without a name and a list | `vine_factory -T slurm login.example.edu 9000 ...`, with the machine and the port of your program |

- **Disk.** Slurm and SGE are not asked for the `--disk` of a worker. Take a number that their machines have free.
- **Stop the factory** with control C. It cancels its jobs, and the tasks that ran on them run again on other workers. You can start it again with other numbers while your program runs.
- **After the program** the workers leave when they have had no work for 300 seconds, and the factory waits for the next program with this name. Stop it when you are done for the day.
- **The disk of the program.** The copies of results are in `vine-run-info` in the folder of the program, up to 1,536 GB. When your quota is smaller, write `vg.Executor(..., params={"vault-disk-limit": 100})` for 100 GB.
- **The login machine.** Some sites end long programs there. Then run your program inside a small job of its own, with one core and a long time limit, and start the factory from there if your site allows jobs that submit jobs.

## What others can see

A program with a name is on a public list, and everybody can read it, with the name, the address and the port, your login name, and the folder of the program. Any worker that reaches the port gets tasks. Results travel as plain http. So take ports that only the machines of your cluster can reach, and ask your site about them.

Without a name, `vg.Executor(port=(9000, 9100))` is on no list, and the factory gets the machine and the port as in the last row of the table above.

## No worker comes

Go through the four places in this order. The first no is the place with the problem.

| Place | Ask | You type | When the answer is no |
|---|---|---|---|
| 1. The list | Is my program on it? | `vine_status` | The program has no `name=`, or it has ended, or its machine cannot reach the internet |
| 2. The factory | Does its table show my program, and is `needed` more than zero? | Look at its terminal. It prints a table once a minute | The name after `-M` differs from the one in the program. After a start the number of tasks can be a minute old |
| 3. The batch system | Are my jobs in the queue, or running? | `squeue -u $USER`, `condor_q`, or `qstat`. The jobs are called `makeflow0` and so on | Read the terminal of the factory for a message of `sbatch`. Without one the job ended at once. Is the folder of the factory on a shared disk? |
| 4. The worker | Does it connect? | Get a machine by hand, for example with `srun -c 4 --mem=8G --pty bash`, `qlogin`, or `condor_submit -i`, go to the folder of the factory, and type `vine_worker -M galaxies-ana --cores 4 --memory 8000` | Its message says why, for example a port that the machine cannot reach |

**When the machines have no internet,** the workers cannot read the list. Then leave the name out and give the factory the login machine and the port of your program, `vine_factory -T slurm login.example.edu 9000 ...`.

A program that has ended stays on the list for a few minutes.

## Errors

| You see | What happened | You do this |
|---|---|---|
| Nothing. The table of the factory is empty, and it says `needed: 0` | Nobody on the list has the name after `-M` | Compare it with `name=` in the program |
| Nothing. The factory says `waiting connection: 1` for minutes, and the queue is empty | The job ended at once. With Slurm and SGE a factory in `/tmp` does this, and the output of the job, `./vine_worker: No such file or directory`, is thrown away | Start the factory in a shared folder |
| `sbatch: error: ...` and `job submission failed` in the terminal of the factory | Slurm refused the job, often because the partition or the account is missing | Copy both from a job script that works for you into `--batch-options` |
| `vine_status` shows workers and waiting tasks, and nothing runs | The tasks are larger than the workers | Read the line below |
| `Task(1, spread) requests 1200 MB of memory; the largest connected Worker has 1000; it waits for a larger Worker` | The same, and your program says it after ten seconds | A larger `--memory` for the factory |
| `unknown batch queue type: sge` | The name is `uge` | `-T uge` |
| `couldn't connect to ...: Connection refused` | The worker reached the machine, and no program listens there any more | Start the program again |
| `Did not find the manager address '127.0.0.1' in the list of interfaces` | The worker tries the next address. We saw it in runs that went well | Nothing, when the next line says `connected to manager` |
| `environment does not match the Manager's` | The worker has another environment than the program | Activate the same one before you start the factory, or pack it again |
| `Disk quota exceeded` | The copies of results fill your folder | `params={"vault-disk-limit": 100}`, or start the program in the scratch folder of the cluster |

## Exercise

`exercise/stations.py` asks how sure the average of six weather stations is, and it waits for workers. `exercise/workers.sh` starts them on your own computer, and two things in it are wrong. Your login name is a part of the name on the list. Start each one in a terminal of its own.

```sh
cd exercise && python3 stations.py     # in the first terminal
cd exercise && bash workers.sh         # in the second one
```

Stop the factory with control C before each new try, and leave the program running. You are done when the program prints `2 stations at the same time`. A change of the name on the list takes up to a minute, so give each try two minutes.

<details><summary>Hint 1</summary>

Compare the table of `vine_status` with the table that the factory prints.

</details>

<details><summary>Hint 2</summary>

When two workers are connected and all six tasks wait, read the last line in the terminal of the program.

</details>

<details><summary>Answer</summary>

The program is called `stations-` and your login name, and the file has `station-`. Each task asks for 1,200 MB, and a worker offers 1,000. `exercise/solution/workers.sh` has the right name and `--memory 1300`.

</details>

Then take your own cluster. Change `local` into your batch system, add the line with the time limit, and give the workers a few times the size of your largest task.

## Sources

- Slurm, [arrays of jobs](https://slurm.schedmd.com/job_array.html), [sbatch](https://slurm.schedmd.com/sbatch.html), and [how a small job gets into a gap](https://slurm.schedmd.com/sched_config.html)
- Dask, [Dask-Jobqueue](https://jobqueue.dask.org/en/latest/index.html), also for SGE and HTCondor, and [its workers at the time limit](https://jobqueue.dask.org/en/latest/clusters-advanced-tips-and-tricks.html)
- Parsl, [SlurmProvider](https://parsl.readthedocs.io/en/stable/stubs/parsl.providers.SlurmProvider.html), and there are providers for HTCondor and SGE too
- Ray, [Deploying on Slurm](https://docs.ray.io/en/latest/cluster/vms/user-guides/community/slurm.html)
- Snakemake, [the plugin for Slurm](https://snakemake.github.io/snakemake-plugin-catalog/plugins/executor/slurm.html), which can also submit arrays
