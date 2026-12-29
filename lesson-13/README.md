# Lesson 13. Plot a run

After this lesson you can draw a run with one command, and you can say what to look for from the plot.

Before it, [Compute It Once](../lesson-12). Next, [The Life of a Task](../lesson-14). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has the programs, the Hubble picture, and the logs of the exercise.

## The programs

You need the environment of lesson 3 with `numpy`, `scipy`, `pillow`, and `matplotlib`. The two commands that draw, `vine_plot_run` and `vine_plot_txn_log`, came with Vine Graph.

| File | What it is |
|---|---|
| `widths.py` | Measures the width of about 5,000 objects in the Hubble picture, with 64 tiles and 129 tasks |
| `changed.py` | The same with one small change, which page 9 of the video shows |
| `one_by_one.py` | The same, and a loop waits for each result |
| `small_tiles.py` | The same with 1,024 tiles and 2,049 tasks. It finds 5,698 objects where the others find 5,069, because an object that a tile cuts counts twice |
| `strip.py` | The same, and the last row of tiles is one long strip |
| `exercise/` | The logs of four runs, `a` to `d` |

Start two workers with two cores each, every one in a terminal of its own. They stay for all programs, and they stop by themselves after ten minutes without work, or with control C.

```sh
vine_worker localhost 9123 --cores 2 --memory 4000 --timeout 600     # in the second terminal, and in the third one
time python3 widths.py                                               # in the first one, about 35 seconds
vine_plot_run --log vine-run-info/most-recent                        # about 30 seconds
```

The last line of `vine_plot_run` has the path of the web page. Open it in a browser. When the run was on a login machine, copy the file to your own computer first. It is one file with all its plots inside.

Then run the other four and draw each one. Your computer needs four free cores for the times of the video.

## The rows of a worker

Each worker is a gray band. It has a blue row for each task that ran at the same time as others, and two rows for files under them.

| Row | What it shows |
|---|---|
| Blue | The tasks, one box for each. A box holds the start of the process, the input, the function, and the result |
| Gray, with thin lines | Files that came to the worker |
| Orange | Files that the tasks wrote there |

## What you see, and what it often means

| You see | It often means | You look at |
|---|---|---|
| White at the left of a band | The worker connected later | The queue of the cluster. The program is fine |
| Gray before the first box | The worker starts Python and loads the modules of `library_modules` | Nothing. It happens once for each worker |
| Fewer blue rows than the worker has cores, on all workers | The tasks hold more cores than they use, or the graph has fewer tasks ready than you have cores | `cores=` first, then the graph |
| Fewer blue rows on one worker | It was started with fewer cores, or its memory holds fewer tasks | The command that started it |
| One row in the whole plot | One task exists at a time | `.result()` in a loop. Make all the tasks, then one `ex.run()` for the last one |
| A hole in the middle | The program waits for all results before it makes the next tasks | `.result()` between two steps. Give the tasks to the next tasks as arguments |
| Full rows, and a slow run | The functions take long, or the tasks are so short that starting them costs more than the work | The number of tasks, with `--mode stats` below. Starting one took 22 thousandths of a second here |
| Fewer bands than workers | A worker that had no task is missing in the plot | The program first, then `vine_status` |

## The commands

| You want | You type |
|---|---|
| All 21 plots in one web page | `vine_plot_run --log vine-run-info/most-recent` |
| The same again, after the run has gone on | `vine_plot_run --log vine-run-info/most-recent --refresh` |
| An older run | `ls vine-run-info`, and its name in place of `most-recent` |
| The plot of the workers alone, in a few seconds | `vine_plot_txn_log vine-run-info/most-recent/vine-logs/transactions workers.png --legend none` |
| The tasks one below the other | The same with `--mode tasks` |
| The number of tasks and the bytes that moved | `vine_plot_txn_log --mode stats vine-run-info/most-recent/vine-logs/transactions` |
| Tables for a program of your own | `vine_plot_txn_log --mode csv vine-run-info/most-recent/vine-logs/transactions run`. It writes `run_0_tasks.csv`, `run_0_workers.csv`, and `run_0_transfers.csv` into the current folder |
| Tasks that were lost with a worker, in red | `--expand-waiting` |
| The logs in another folder | `vg.Executor(..., run_info_path="folder")` |

## When something goes wrong

- **The plot is the one of an older run.** Your last program ran with `local=True`, which has no workers and writes no log, so `most-recent` is still the run before it.
- **`no such path`.** No program with a worker ran in this folder. `vine-run-info` is in the folder in which the program was started.
- **The plot shows an older state of the same run.** The command keeps the plots that are already there and prints `reuse`. Add `--refresh`.
- **`no transactions under`.** The path is the folder above. It has to be the folder of one run, such as `vine-run-info/most-recent`.
- **`[WARN] failures`.** No task of the run finished, so four plots have nothing to show. The others are there.
- **`ModuleNotFoundError: No module named 'matplotlib'`.** `conda install -c conda-forge matplotlib` in the environment of lesson 3.

## Exercise

Draw the four runs in `exercise/`, and find the cause of each one in this list.

1. The program waits for all results in the middle.
2. One worker was started with one core.
3. Each task asks for two cores.
4. One worker came later.

```sh
vine_plot_txn_log exercise/a/vine-logs/transactions a.png --legend none
```

Then draw a run of your own with a worker, such as one from lessons 9 to 11, and write one sentence about it.

<details><summary>Hint 1</summary>Count the blue rows of each worker first. All workers had two cores, apart from one.</details>

<details><summary>Hint 2</summary>For a hole, look at what the other rows do at that time. One long box at the same place is the task that everybody waits for.</details>

<details><summary>Answer</summary>

- `a` is number 3. Both workers have one blue row, so it is the tasks.
- `b` is number 4. The upper band starts later.
- `c` is number 1. Three rows are empty while one long clean task runs. The program collects all results with `.result()` before it makes the fits. `checks/exercise/hole.py` is the program, and `checks/exercise/no_hole.py` gives the clean tasks to the fits and has no hole.
- `d` is number 2. The lower worker has two blue rows and the upper one has one, so it is the worker.

</details>

## Sources

- The systems in the table of the video, [Dask](https://distributed.dask.org/en/latest/diagnosing-performance.html), [Ray](https://docs.ray.io/en/latest/ray-core/api/doc/ray.timeline.html), [Parsl](https://parsl.readthedocs.io/en/stable/userguide/advanced/monitoring.html), [Snakemake](https://snakemake.readthedocs.io/en/stable/snakefiles/reporting.html), [Slurm](https://slurm.schedmd.com/sacct.html). Parsl needs `pip install 'parsl[monitoring,visualization]'` for its two commands. The manual of Ray asks for `RAY_PROFILING=1`, and version 2.61 wrote the file without it. `ray.timeline()` has to run before the program ends. [Nextflow](https://docs.seqera.io/nextflow/reports) draws a timeline when it is started with `-with-timeline`.
- The time inside of the functions for the two sizes of tiles comes from `checks/small/`.
- The programs behind the page with the long strip are in `checks/strip/`. All systems had four processes on the same four cores, and the time goes from the first call to the last one. With the strip put first by hand the pool takes 25 seconds, and Dask takes 27 with [`priority=`](https://distributed.dask.org/en/latest/priority.html).
