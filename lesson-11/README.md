# Why a Graph?

After this lesson you can draw the graph of your own work, and say what it is good for.

```python
clean_tasks = [vg.Function(clean, vg.File(path)) for path in paths]
try_tasks = [vg.Function(try_often, task, seed)
             for seed, task in enumerate(clean_tasks)]
```

The second step gets the task that will make its data. That line is the graph.

This lesson has no video. **Notebook.** [lesson-11.ipynb](lesson-11.ipynb) has both programs. Before it, [When a Worker Disappears](../lesson-08). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## Five questions

| Question during a run | Two loops | One graph |
|---|---|---|
| Which task can run now? | All of one loop, and then all of the next one | Each task whose inputs are there |
| Where should it run? | Anywhere, because its data comes from your program | On the worker that has its data, when a core is free there |
| Which data can be deleted? | You clean up | A result goes when its last reader is done |
| What has to be repaired after a loss? | You find out | [The tasks that were running, and the results that somebody still needs](../lesson-08) |
| What has to run again after a change? | You decide | [Everything below the change](../lesson-05) |

## The measured runs

Ten files, two steps, eight cores, one run each on 2026-12-29.

| | From the first start to the last end |
|---|---|
| Two loops | 9.2 s |
| One graph | 7.0 s |

With sixteen files on eight cores both take the same time, because each loop fills all cores twice. The gap comes when a loop has a slowest file, and it comes once for each step.

## Draw your own work

1. A circle for each step, for three of your files.
2. A square for each file or result.
3. An arrow from a square to each circle that reads it.

| Shape | In the program | Example |
|---|---|---|
| Each file for itself | `[vg.Function(count, vg.File(path)) for path in paths]` | [Run a Python Loop in Parallel](../lesson-01) |
| Two steps in a row | `[vg.Function(try_often, task, seed) for seed, task in enumerate(clean_tasks)]` | This lesson |
| All together at the end | `vg.Function(add, try_tasks)`, a list of tasks as one argument | The exercise |
| Everybody reads one result | The same task as an argument of many others | A reference file that is made once |

## Order in a batch system

| | Order | Data |
|---|---|---|
| SGE | `qsub -hold_jid clean ...`, and `-hold_jid_ad` for the matching tasks of two arrays | In your scripts |
| HTCondor [DAGMan](https://htcondor.readthedocs.io/en/latest/automated-workflows/dagman-introduction.html) | `PARENT clean CHILD count` | In your scripts |
| Vine Graph | The task as an argument | The same line |

With DAGMan and with Vine Graph, tile 5 is counted when tile 5 is clean, if each tile is a node of its own.
