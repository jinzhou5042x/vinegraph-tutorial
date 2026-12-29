# Lesson 14. The life of a task

After this lesson you can take a hole in the plot of your own run, and say from the log what the idle cores waited for.

Before it, [Plot a Run](../lesson-13). Next, [Where the Data Is](../lesson-15). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has the programs, the Hubble picture, the logs of our runs, and the exercise.

## The programs

You need the environment of lesson 3 with `numpy`, `scipy`, `pillow`, `matplotlib`, and `pandas`.

| File | What it is |
|---|---|
| `rounds.py` | Cleans 41 tiles of the Hubble picture, waits for all of them, and then makes 164 fits. The first tile is 24 times as large as the others |
| `one_graph.py` | The same tasks in one graph, where each fit gets its clean task as an argument |
| `hole.py` | Says which tasks were ready and which were running at one second of a plot |
| `exercise/` | A program with one fault, and the log of its run |
| `logs/` | The logs of the runs in the video. `logs/changed` is the slow run of lesson 13 |

Start two workers with two cores each, every one in a terminal of its own. They stop by themselves after ten minutes without work, or with control C. When a program waits and nothing happens, look whether your workers are still there.

```sh
vine_worker localhost 9123 --cores 2 --memory 4000 --timeout 600     # in the second terminal, and in the third one
python3 rounds.py                                                    # in the first one, about 40 seconds
grep 'TASK 17 ' vine-run-info/most-recent/vine-logs/transactions | cut -d' ' -f1,4,5
vine_plot_txn_log --mode csv vine-run-info/most-recent/vine-logs/transactions run
python3 hole.py 12
python3 one_graph.py                                                 # about 35 seconds
vine_plot_txn_log --mode csv vine-run-info/most-recent/vine-logs/transactions run
python3 hole.py 12
```

The first `hole.py` says `0 ready` and one running task with 12 MB, and the second one has about 30 ready tasks and four running ones. Without a worker of your own, read our logs, for example with `vine_plot_txn_log --mode csv logs/rounds/vine-logs/transactions run`. For the slow run of lesson 13, write the tables of `logs/changed` first, and then ask for second 20.

```sh
vine_plot_txn_log --mode csv logs/changed/vine-logs/transactions run
python3 hole.py 20
```

## A hole in your own run

1. Draw the plot of the workers as in lesson 13, and read a second in the middle of the hole.
2. Write the tables with `vine_plot_txn_log --mode csv vine-run-info/most-recent/vine-logs/transactions run`.
3. Run `python3 hole.py SECOND`.

| `hole.py` says | You look at | Often it is |
|---|---|---|
| `0 ready`, and cores are idle | The task that runs, the size of its input, and the line of your program that waits for it | `.result()` too early, between two steps, or one piece that is much larger than the others |
| Many are ready, and cores are idle | `requested_cores` and `requested_memory` | A setting that is higher than the task needs, so a second task has no room on the worker |
| Many are ready, and all cores are busy | The workers | A good run. More workers make it faster |
| Many are ready, in the first seconds | The start of the workers | The workers load Python and the packages in `library_modules`. The first tasks are sent already, so `hole.py` counts them as running |
| `0 ready` and `0 running` | The program | The run is over at that second, or the program computes something itself between two steps |

## The five lines of a task

| Line | What it means |
|---|---|
| `READY` | All inputs of the task are there. A task that still waits for another task has no line yet |
| `RUNNING` | The manager has sent it to a worker. The first tasks of a worker start after it has loaded your packages |
| `WAITING_RETRIEVAL` | Its function has ended |
| `RETRIEVED` | The manager has taken note of the result |
| `DONE` | Vine Graph has finished with the task, and the tasks after it can get ready |

These are the lines of a task that runs once on a worker. One that was lost with its worker has `READY` and `RUNNING` again. The first word of each line is the time in millionths of a second since 1970. The tasks get their numbers when they are ready. So the tasks that wait for nothing have the order of your list, and task 1 is the first tile. After them come one or two numbers for the libraries, the processes that run your functions on the workers, and then the other tasks. To get from one of those back to your list, look into `taskgraph` with `grep 'TASK T100 '`. The word after `INPUTS` that starts with `temp-` is the file that it read, and a `grep` for this word finds the task that made it.

## The columns of the tables

`run_0_tasks.csv` has one row for each task that has come back. A task that was lost with a worker and ran again has one row, and with `--expand-waiting` it has one for each time. While a program still runs, the tasks that wait or run are missing, so `hole.py` is for runs that have ended.

| Column | What it has |
|---|---|
| `READY`, `RUNNING`, `WAITING_RETRIEVAL`, `RETRIEVED`, `DONE` | The five lines in seconds, counted from the start of the Executor |
| `time_worker_start`, `time_worker_end` | The box in the plot |
| `requested_cores`, `requested_memory` | What you gave to `.set()`. 0.0 means that you said nothing, and then a task gets one core |
| `size_input_mgr` | Megabytes that the manager sent to the worker for this task. Results that came from another worker are not in it |
| `worker_id` | The worker that ran it, with the same name as in `run_0_workers.csv` |

## The four logs

All are in `vine-run-info/most-recent/vine-logs`.

| File | You ask | One way to read it |
|---|---|---|
| `transactions` | What did this task wait for? | `grep 'TASK 17 '` |
| `performance` | How many tasks waited, and when? | `cut -d' ' -f1,14` has the time and the ready tasks. The first line names the columns, and it starts with a sign that makes them one too many |
| `taskgraph` | Where does this file come from? | `grep 'TASK T17 '`, and then a `grep` for the last word of that line. After `one_graph.py` it finds task 17 and the four fits that read its file |
| `debug` | What went wrong? | Send it along when you ask for help. It has the names of your machines and folders, so read it first |

`vine_plot_run` from lesson 13 has the ready tasks as a line too, in its last plot, "Compose - task-state".

## When something goes wrong

- **The tables are from an older run.** `vine_plot_txn_log` writes them when you ask for it, so give the command again after each run. After a run with `local=True` there is no new log, and `most-recent` is the run before it.
- **`FileNotFoundError: ... 'run_0_tasks.csv'`.** The tables are in the folder in which you gave the command, without the folder of the name that you typed. Run `hole.py` there.
- **`IndexError: list index out of range`.** `hole.py` needs a second, as in `python3 hole.py 12`.
- **`grep` finds nothing.** The space after the number belongs to the pattern, and it keeps 170 out when you look for 17.
- **`ModuleNotFoundError: No module named 'pandas'`.** `conda install -c conda-forge pandas` in the environment of lesson 3.

## Exercise

A run of `exercise/start.py` took 45 seconds. From second 20 on, each worker has one blue row.

```sh
vine_plot_txn_log --mode csv exercise/vine-logs/transactions run
python3 hole.py 30
```

Say which kind of hole it is and what the idle cores waited for, in one sentence. Then change one line in `exercise/start.py`, and run it with `cp exercise/start.py . && python3 start.py`, because it reads `hubble.jpg` from the folder in which it is started.

<details><summary>Hint 1</summary>Read the first line of the output. It says whether a task was ready.</details>

<details><summary>Hint 2</summary>Compare the columns of the ready tasks with the command that started the workers.</details>

<details><summary>Answer</summary>

68 tasks were ready, and each one asked for 3,000 MB. A worker has 4,000 MB, so it ran one fit at a time, and its other core had no task with enough memory. Take `.set(memory=3000)` out, and the program is the same as `one_graph.py` and takes about 34 seconds. When a task of yours needs a lot of memory, keep the setting, give it the number that you measured in lesson 10, and start the workers with more memory.

</details>

## Sources

- The names of the two waits in the table of the video come from [Slurm](https://slurm.schedmd.com/job_reason_codes.html), Dask with one page for the [scheduler](https://distributed.dask.org/en/latest/scheduling-state.html) and one for the [worker](https://distributed.dask.org/en/latest/worker-state.html), [Ray](https://raw.githubusercontent.com/ray-project/ray/master/src/ray/protobuf/common.proto), and [Parsl](https://parsl.readthedocs.io/en/stable/stubs/parsl.dataflow.states.States.html).
- After the run, [`sacct`](https://slurm.schedmd.com/sacct.html) has the time at which a job of Slurm became eligible, the time at which it started, and the wait between them as `Planned`. For Ray, [`ray list tasks --detail`](https://docs.ray.io/en/latest/ray-observability/user-guides/cli-sdk.html) needs a running cluster with its dashboard. For Parsl, [`MonitoringHub`](https://parsl.readthedocs.io/en/stable/userguide/advanced/monitoring.html) goes into the config, and `checks/others/parsl_states.py` reads its database.
- The programs in `checks/others/` ask Dask, Ray, and Parsl for the times of one fit. `checks/pairs.py` measures the time from a task to the next one, as in `python3 checks/pairs.py logs/one_graph/vine-logs`. It starts when the manager hears that a task has ended. In a version from before December 29, 2026 the manager could hold a finished task for up to 340 thousandths of a second.
- `checks/memory.py` measures what one fit of the largest tile needs.
