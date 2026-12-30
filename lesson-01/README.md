# Lesson 1. The big picture

After this lesson you can say what a batch system does, what Vine Graph does, and what is left for you.

You can watch it with nothing installed. If you want to type along later, start the installation now, with the commands on the [page of lesson 3](../lesson-03/README.md#installation). Want to type first? "Your First Graph"
needs only this lesson. The next one in order is [Why a Graph?](../lesson-02).

**Notebook.** [lesson-01.ipynb](lesson-01.ipynb) has the two programs of the video and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

## The job file for HTCondor

This is `count.sub`, started with `condor_submit count.sub`. Job 0 gets `list_0.txt`, job 1 gets `list_1.txt`, and so on. The lists, the script, and the pictures are
on a file system that all machines share. On a pool without one, HTCondor has to send the files, with `transfer_input_files`.

```
executable   = count.sh
arguments    = list_$(Process).txt
output       = count_$(Process).txt
request_cpus = 8
queue 10
```

The [notebook](lesson-01.ipynb) has `count.sh`, which counts eight pictures at a time and prints the sum.

### The same with Slurm

This is `count.slurm`, started with `sbatch --array=0-9 count.slurm`. It uses the same `count.sh`.

```sh
#!/bin/bash
#SBATCH --cpus-per-task=8
#SBATCH --time=16:00:00
#SBATCH --output=count_%a.txt
sh count.sh list_$SLURM_ARRAY_TASK_ID.txt
```

The lesson "On a Cluster" has the same job for SGE.

## The factory on your cluster

```sh
vine_factory -T condor -M galaxies-ana --cores 8 --memory 8000 --disk 16000 --min-workers 0 --max-workers 10
```

- `-T` names the batch system. `slurm` and, for SGE, `uge` work too, and `vine_factory --help` has the whole list.
- `-B` hands over options of your site, for example the account or the partition. `-B "--account=abc --partition=short"` is one for Slurm.
- Memory and disk are in megabytes. Without them a batch system may give each worker very little.
- With `--min-workers 0` no worker stays when your program has ended. Stop the factory with control C.
- Choose a name of your own. Names, addresses, login names, and directories of all programs are on a public list at http://catalog.cse.nd.edu:9097.
- `port=(9000, 9100)` is what the firewall of our cluster lets in. Ask your site for its range.
- The program and the factory have to run until the last picture is counted. Start them inside `tmux`, on a machine where long programs are allowed.

## What your site will ask

| Question | Answer |
|---|---|
| What opens a port? | Your program, on the machine where it runs. One port takes the workers, and a second one copies results. The workers open these connections, and they also send files to one another. Take a range that only the cluster can reach. |
| Who can connect? | Every worker that reaches the port. It gets your functions and your data, and your program loads what it sends back. The Executor has no password today. `ssl=True` encrypts the messages, and results above 64 KiB travel as plain http. Ask your site first when the data is private. |
| What is public? | With `name=`, the name, the address, your login name, and the directory of your program. `vine_factory -T slurm HOST PORT` finds a program without a name, and the factory still puts your login name on the list. |
| Where may it run? | On a machine where your site allows programs that run all night, or in a small job of its own. It has to live as long as the run. |
| What about the time limit of Slurm? | The factory sets none, so give one with `-B`, as below. When a job reaches it, its unfinished tasks run on other workers and the factory hands in a new job. A task has to be much shorter than the limit. |
| What do the admins see? | At most `--max-workers` jobs. In Slurm they are called `makeflow0`, `makeflow1`, and so on. Hundreds of tasks are one line in `sacct`. |
| How do I stop everything? | Control C in your program, then control C in the factory, which cancels its jobs. A worker without work leaves after five minutes. `squeue --me` shows what is left. |
| Who maintains it? | The Cooperative Computing Lab at the University of Notre Dame, under the GPL, version 2. Questions go to https://github.com/cooperative-computing-lab/cctools/issues. Vine Graph is in development and is installed from source, see lesson 3. |

Start the factory in a directory that all machines share, because it keeps the worker and its status files there.

```sh
vine_factory -T slurm -M galaxies-ana --cores 8 --memory 8000 --disk 16000 --min-workers 0 --max-workers 10 -B "--time=04:00:00 --partition=NAME"
```

## Other tools for work with one step

A thousand short jobs, GNU parallel inside a job (https://docs.nersc.gov/jobs/workflow/gnuparallel/), and HyperQueue (https://it4innovations.github.io/hyperqueue/stable/) do this night well too. Vine Graph pays off
when a second step reads the results of the first, or when you change a function and run again.

## Numbers in the video

35.5 seconds is the program with `local=True`, and 6.2 seconds is the same program with one worker that has 8 cores, both on the same machine. The archive is computed
with one core for each picture, so 100,000 pictures take 41 days on one core, 5 days on eight, and 12 hours on eighty. The night with ten jobs, the night with ten workers, and the lost worker are drawn as examples.

## Questions

- **Do I need a server or the rights of an administrator?** You need neither. The manager is part of your program and ends with it.
- **Does Vine Graph take the place of Slurm or HTCondor?** They work together. The batch system gives you machines, and Vine Graph uses them.
- **Do my machines need a shared file system?** `vg.File` sends a file along with the task that reads it.
- **What happens when my program itself stops?** Lesson 4 shows `resume`, which goes on from the finished tasks.

## Read more

- HTCondor, https://htcondor.readthedocs.io/en/latest/users-manual/
- Slurm job arrays, https://slurm.schedmd.com/job_array.html
- Pilot jobs, "A Comprehensive Perspective on Pilot-Job Systems", ACM Computing Surveys 2018

Picture NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0.
