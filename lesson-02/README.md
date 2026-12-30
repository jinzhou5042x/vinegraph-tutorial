# Your Program on More Machines

After this video you can run your own function on your own files, with workers on this computer, on another one, or from a cluster.

```python
with vg.Executor(port=(9000, 9100), store="my_results",
                 library_files={"my_work.py": "my_work.py"}) as ex:
    print("The port is", ex.port)
    ex.run(tasks)
```

```sh
vine_worker lab.example.edu 9000 --cores 4
```

**Notebook.** [lesson-02.ipynb](lesson-02.ipynb) has the programs, and it needs one computer. The installation is in [Run a Python Loop in Parallel](../lesson-01).

## Another machine

`lab.example.edu` is the machine where your program runs.

1. Install the environment there with `bash install.sh`, and type `conda activate vinegraph` in the terminal of the worker. When both machines see the same home folder, only activate it.
2. Type `hostname -f` on the machine with your program. That name goes into the command of the worker.
3. The port is the one that your program printed. The worker makes the connection, so only the machine with the program needs an open port. Vine Graph uses a second port from the same range for large results.

Files in `vg.File` and functions of your main program travel with the tasks. Your own modules travel with `library_files`. Packages come from the environment of the machine.

## The command for your cluster

`lab.example.edu` is the machine where your program runs, and `hostname -f` prints its name. 9000 is the port that your program printed. Start the command in a folder that all machines of the cluster see, with your environment active.

**HTCondor.** Without `--memory` and `--disk` a worker gets very little of both.

```sh
vine_factory -T condor lab.example.edu 9000 \
    --cores 4 --memory 8000 --disk 16000 \
    --min-workers 0 --max-workers 10
```

**HTCondor without a shared disk** gets the environment as one file of a few hundred megabytes. Each worker unpacks it once.

```sh
poncho_package_create "$CONDA_PREFIX" env.tar.gz
vine_factory --poncho-env env.tar.gz -T condor ...
```

**SGE.** The name of the system is `uge`. The factory asks for the cores with `-pe smp 4`, and `qconf -spl` lists the names of your site. On many sites `h_vmem` counts for each core, so four cores with `--memory 8000` ask for 32 GB there. Then put a quarter of the memory of the job into your line, and tell the worker the whole number with `--extra-options="--memory 8000"`.

```sh
vine_factory -T uge lab.example.edu 9000 \
    --cores 4 --memory 8000 --disk 16000 \
    --min-workers 0 --max-workers 10 \
    --batch-options="-l h_rt=02:00:00"
```

**Your own computer.** This one is for trying it out.

```sh
vine_factory -T local localhost 9000 \
    --cores 1 --memory 1000 --disk 1000 \
    --min-workers 0 --max-workers 4
```

We ran the command with `-T local`. For HTCondor and SGE we wrote down what the factory asks them for. Your site can have rules of its own.

## The options

| You want | You write |
|---|---|
| More workers | `--max-workers 100` |
| More than five new jobs at a time | `--workers-per-cycle 20` |
| No jobs while your program has nothing to do | `--min-workers 0`. The default is 5 |
| Fewer workers for the same tasks | `--tasks-per-worker 8`. Without it the factory asks for one worker for each waiting task |
| Workers that wait longer for the next task | `--timeout 900`. The default is 300 seconds, and then the job ends |
| Workers with GPUs | `--gpus 1`, and what your site asks for in `--batch-options` |
| Another option of your batch system | `--batch-options="..."`. The text goes to `qsub`, or into the submit file of HTCondor, as it is |
| Machines from two clusters | A factory on each of them. Each one counts all workers of the program |

- **Stop the factory** with Control C. It takes its jobs back, and tasks that ran on them run again on other workers. You can start it again with other numbers while your program runs.
- **The login machine.** Many sites end long programs there. Ask which machine is meant for them.
- **The disk of the program.** Copies of results are in `vine-run-info` in the folder of the program, up to 1,536 GB. With a smaller quota write `vg.Executor(..., params={"vault-disk-limit": 100})` for 100 GB.

## No worker comes

Go through the places in this order. The first no is the place with the problem.

| Place | Ask | You type | When the answer is no |
|---|---|---|---|
| 1. The factory | Is `needed` more than zero, and does the table have a row? | Look at its terminal | It asks at another machine or port, or your program has ended |
| 2. The batch system | Are my jobs in the queue, or running? | `condor_q` or `qstat` | Read the terminal of the factory for a message of the batch system. Without one the job ended at once, and then the folder is often the reason |
| 3. A machine | Does a worker connect? | `condor_submit -i` or `qlogin`, and there `vine_worker lab.example.edu 9000 --cores 4` | Its message says why |

| You see | What happened | You do this |
|---|---|---|
| `couldn't connect to ... port 9005: Connection refused` | No program listens at this port | Compare it with the port that your program printed |
| `couldn't connect to ...: Connection timed out` | A firewall is between the two machines | Ask your site for open ports |
| `waiting connection: 1` for minutes, and an empty queue | The job ended at once. With SGE a factory in `/tmp` does this, since the other machines have another `/tmp` | Start the factory in a shared folder |
| Workers are there, and nothing runs | The tasks are larger than the workers | Look for `requests` in the terminal of your program, and give the workers more |
| `unknown batch queue type: sge` | The name is `uge` | `-T uge` |
| `environment does not match the Manager's` | The worker has another environment than the program | Activate the same one before you start the factory, or pack it again |
| `No module named 'my_work'` | Your function comes from a file of yours | `library_files={"my_work.py": "my_work.py"}` in the Executor. A folder with modules works too |
| `Disk quota exceeded` | The copies of results fill your folder | See the disk of the program above |

## Who can connect

Any worker that reaches the port gets tasks, and results travel without encryption. So take ports that only the machines of your cluster can reach, and ask your site about them.

A program can also have a name, `vg.Executor(port=(9000, 9100), name="galaxies-ana")`, and then workers find it with `-M galaxies-ana` in the place of the machine and the port. The name is on a public list, together with your login name, the address, and the folder of the program.
