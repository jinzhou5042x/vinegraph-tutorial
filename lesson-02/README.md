# Lesson 2. Why a graph?

After this lesson you can draw the graph of your own work and say what has to run again after a change.

Before it, [The Big Picture](../lesson-01). Next, [Your First Graph](../lesson-03), where you write one line by line.

**Notebook.** [lesson-02.ipynb](lesson-02.ipynb) has the programs, their runs, and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

The worker may print a line with `curl: (26)`. The results are right all the same.

## The measured runs

Each program ran once on 2026-12-29 with Python 3.14 and one worker with 8 cores on
the same host. The times go from the start of the first task to the end of the last one.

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

These lines are clean and fit of one tile. DAGMan takes all jobs of a node as one, so nine tiles need nine such pairs. With one node of nine jobs every fit waits for all nine cleans.

```
JOB clean5 clean.sub
VARS clean5 tile="5"
JOB fit5 fit.sub
VARS fit5 tile="5"
PARENT clean5 CHILD fit5
```

## A graph of another shape

300 files, 5 channels, and one limit make 306 tasks, when each channel reads all 300 files. A change in the fit of a channel runs 6 of them, and a change in the first step runs all 306. A file
of the first step can go when all 5 channels have read it.

## Read more

- The run with 185,000 tasks, https://doi.org/10.1109/SC41406.2024.00068
- Order in batch systems, https://slurm.schedmd.com/sbatch.html (`--dependency`, with `aftercorr` for the matching task of an array) and https://htcondor.readthedocs.io/en/latest/automated-workflows/dagman-introduction.html

Picture NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0. The tiles are drawn from it.
