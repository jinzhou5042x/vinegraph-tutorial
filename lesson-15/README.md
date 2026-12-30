# Lesson 15. Where the data is

After this lesson you can say how many megabytes a run sends from your machine, and change the program so that less of it travels.

Before it, [The Life of a Task](../lesson-14). Next, [When a Result Can Go](../lesson-16). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Notebook.** [lesson-15.ipynb](lesson-15.ipynb) has the programs, what each of them sends, and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

## What the stats count

`Bytes transferred` is what the manager sent to the workers, and one MB is 1,048,576 bytes there. What comes back is not in it, and `Size of outputs returned` stays 0 with Vine Graph, because the results come home on another way. Small results are copied to your machine at once. A large one is copied when it has waited ten seconds for the task that reads it.

## Which way for which data

| You have | You write | What travels |
|---|---|---|
| A small value | `vg.Function(fit, 5)` | It goes with the task |
| The result of another task | `vg.Function(fit, clean_task)` | It stays on its worker, or goes to the one that runs the next task |
| A file on your disk | `vg.File("hubble.jpg")` | One copy for each worker. The function gets a path |
| One object for many tasks | The same object as an argument of each task | One copy for each worker. The worker keeps it in memory from the second task on, when loading it takes a task a hundredth of a second or more. There is room for a 32nd of the memory of the machine, and for 1 GB at most, for all such objects together |
| One object that is larger | `vg.Executor(shared={"stars": stars})` and `vg.Shared("stars")` | One copy for each worker, loaded when the worker starts. While it loads, the worker needs about twice the memory of the object. Tasks that read it run again in each run, also with `store=` or `resume=` |
| A folder that all machines see | The path as a string | Each task reads it from the shared disk |
| One result that you want to see | `ex.submit(report_task)`, then `clean_tasks[5].result()` | It comes home once, while the run goes on |

## When something goes wrong

- **The program gets slower or runs out of memory with more tiles.** Look for a list of `.result()` whose values go into other tasks. All of them are in your program at once. Give the tasks to the next ones.
- **The number of tasks in the stats is higher than you expect.** You asked for a result after its readers were done, so it had been deleted, and it was computed again. Ask for it during the run, as `keep.py` does.
- **Each task gets a copy of its own.** An object that is made again inside of the loop, as in `vg.Function(fit, light, np.load("stars.npy"))`, is a new one for each task. Load it once before the loop.
- **`FileNotFoundError` in a task.** The function opened a path of your machine. Give it the file with `vg.File`, and open the path that the function gets.
- **"URL/Worker transfers: 0" in the stats.** The tool does not count what goes from one worker to another.

## Sources

- The two programs in other systems are in [other-systems/lesson-15](../other-systems/lesson-15). They were run with [Dask](https://distributed.dask.org/en/latest/locality.html) 2026.11.0, [Ray](https://docs.ray.io/en/latest/ray-core/objects.html) 2.61.0, and [Parsl](https://parsl.readthedocs.io/en/stable/1-parsl-introduction.html) 2026.12.14 on one computer. `sent.py` reads the bytes from the sockets of the program. For Ray these are the sockets of the first node, with everything that its services send. `look_dask.py`, `look_ray.py`, `look_parsl.py`, and `look_vine.py` have the 200 tasks with one catalog. The dictionary is inside of an object there, because Dask searches a plain dictionary for tasks, entry by entry. The lines for this case are [`client.scatter`](https://docs.dask.org/en/stable/best-practices.html) and [`ray.put`](https://docs.ray.io/en/latest/ray-core/patterns/pass-large-arg-by-value.html).
- [Snakemake](https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html) hands results on as files.
