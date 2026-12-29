# Lesson 2. Why a graph?

After this lesson you can draw the graph of your own work and say what has to run again after a change.

Before it, [The Big Picture](../lesson-01). Next, [Your First Graph](../lesson-03), where you write one line by line.

**Files.** This folder has the programs and `hubble.jpg`. They need `numpy`, `scipy`, and `pillow` besides Vine Graph, see the [installation](../lesson-03/README.md#installation).

In one terminal, and leave it open.

```sh
vine_worker localhost 9123 --cores 8
```

In a second one.

```sh
python3 in_rounds.py
python3 as_a_graph.py
```

The worker may print a line with `curl: (26)`. The results are right all the same.

| Program | What it does |
|---|---|
| `in_rounds.py` | Runs all clean tasks, takes the results, and then runs all fit tasks |
| `as_a_graph.py` | Gives the clean tasks to the fit tasks and runs the report |
| `only_one.py` | Asks for the tile in the middle. It ends with a warning, because the report was never submitted |
| `with_a_store.py` | Keeps the results of clean and fit in the directory `results` |

Both `in_rounds.py` and `as_a_graph.py` print `4943 objects, half of them wider than 2.3 pixels`.

## The measured runs

`runs.json` has the start and the end of every task. Each program ran once on 2026-12-29 with Python 3.14 and one worker with 8 cores on
the same host. The times go from the start of the first task to the end of the last one. `measure.py` puts the clock around the tasks.

| | In rounds | As a graph |
|---|---|---|
| 9 tiles | 18.8 s | 15.4 s |
| 25 tiles | 14.4 s | 13.2 s |
| Sent to the worker, 9 tiles | 67.2 MB | 33.6 MB |

With the store, the times are those of the whole program.

| Change before the run | Tasks that run | Time |
|---|---|---|
| First run | 19 | 18.9 s |
| Nothing | 1 | 3.7 s |
| `report()` | 1 | 3.9 s |
| `fit()` | 10 | 11.5 s |

Two things are needed, `store="results"` on the Executor and `.set(cache=True)` on each task whose result you want to keep. The store knows a function by its code and a `vg.File` by its path, so keep the data where it is between runs. `library_modules` in the programs loads `scipy` once for each worker, and the results are the same without it.

## Clean and fit in one function

The page "One Function for Each Tile" is computed. It takes the times of the 18 tasks from the run with the graph and gives a tile to a core until both of its steps are done.

## The same order in DAGMan

`tile5.dag` has clean and fit of one tile. DAGMan takes all jobs of a node as one, so nine tiles need nine such pairs. With one node of nine jobs every fit waits for all nine cleans.

```
JOB clean5 clean.sub
VARS clean5 tile="5"
JOB fit5 fit.sub
VARS fit5 tile="5"
PARENT clean5 CHILD fit5
```

## Exercise

1. `fit()` has changed. How many of the 19 tasks run again?
2. `clean()` has changed. How many now?
3. 24 samples go through trim, align, and count, and one merge reads all counts. That's 73 tasks. `align` has changed. How many run?

<details><summary>Hint</summary>

Mark every task that calls the changed function and follow the arrows. What you marked and what you reach runs.

</details>

<details><summary>Answer</summary>

1. Ten, the 9 fits and the report. The 9 clean tasks come before the change, and their results are in the store.
2. All 19, because every fit reads a clean tile, and the report reads every fit.
3. 49, which is 24 aligns, 24 counts, and the merge.

</details>

**See it yourself.** Run `with_a_store.py`. Change `2.355` to `2.36` in `fit()` and run it again. Ten tasks run.

## A graph of another shape

300 files, 5 channels, and one limit make 306 tasks, when each channel reads all 300 files. A change in the fit of a channel runs 6 of them, and a change in the first step runs all 306. A file
of the first step can go when all 5 channels have read it.

## Read more

- The run with 185,000 tasks, https://doi.org/10.1109/SC41406.2024.00068
- Order in batch systems, https://slurm.schedmd.com/sbatch.html (`--dependency`, with `aftercorr` for the matching task of an array) and https://htcondor.readthedocs.io/en/latest/automated-workflows/dagman-introduction.html

Picture NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0. The tiles are drawn from it.
