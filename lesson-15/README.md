# Lesson 15. Where the data is

After this lesson you can say how many megabytes a run sends from your machine, and change the program so that less of it travels.

Before it, [The Life of a Task](../lesson-14). Next, [When a Result Can Go](../lesson-16). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has the programs, the Hubble picture, the logs of our runs, and the exercise.

## The programs

You need the environment of lesson 3 with `numpy`, `scipy`, `pillow`, `matplotlib`, and `pandas`.

| File | What it is | Sent |
|---|---|---|
| `home.py` | Asks for each clean tile with `.result()`, and gives it to a fit | 64.27 MB |
| `widths.py` | Gives the clean task to the fit | 32.26 MB |
| `one_file.py` | Also gives the picture to each clean task as a file | 2.33 MB |
| `lookup.py` | 200 tasks read one dictionary with a million entries | 26.67 MB |
| `lookup_file.py` | The same, and each task loads the dictionary from a file | 26.73 MB |
| `lookup_shared.py` | The same with `vg.Shared` | 26.69 MB |
| `keep.py` | `widths.py`, and one clean tile comes home as `tile5.npy` | 32.26 MB |
| `checks/by_path.py` | The habit of a shared disk, where the tasks open the picture and write the clean tiles by their paths. It needs workers that see the same folder | 0.3 MB |

Start two workers with two cores each, every one in a terminal of its own. They stop by themselves after ten minutes without work, or with control C.

```sh
vine_worker localhost 9123 --cores 2 --memory 4000 --timeout 600     # in the second terminal, and in the third one
python3 home.py                                                      # in the first one, about 30 seconds
vine_plot_txn_log --mode stats vine-run-info/most-recent/vine-logs/transactions
python3 widths.py
python3 one_file.py
python3 lookup.py                                                    # about 4 seconds
python3 lookup_file.py                                               # about 14 seconds
python3 lookup_shared.py
python3 keep.py
```

Give the command for the stats after each program, because it reads the last run. `Bytes transferred` is what the manager sent to the workers. The tool counts 1,048,576 bytes as one MB. What comes back is not in it, and `Size of outputs returned` stays 0 with Vine Graph, because the results come home on another way. Small results are copied to your machine at once. A large one is copied when it has waited ten seconds for the task that reads it.

`one_file.py` sends 1 MB or 2 MB, depending on whether the first worker has reported the picture when the second one needs it.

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
- **"URL/Worker transfers: 0" in the stats.** The tool does not count what goes from one worker to another. `python3 checks/beside.py vine-run-info/most-recent/vine-logs` finds these files in the log.

## Exercise

`exercise/start.py` has one more input, a made-up table with the widths of 250,000 stars.

```sh
cp exercise/start.py exercise/make_stars.py .
python3 make_stars.py
python3 start.py
vine_plot_txn_log --mode stats vine-run-info/most-recent/vine-logs/transactions
```

How much did the run send, and which input makes most of it? Then change the program so that it sends less than 8 MB and still finds 4113 objects.

<details><summary>Hint 1</summary>All fits get the same table. How often does it leave your machine?</details>

<details><summary>Hint 2</summary>The 64 tiles come from a file of 1 MB.</details>

<details><summary>Answer</summary>

The run sent 34.16 MB. The table has 2 MB and is sent once or twice, and the 64 tiles are 32 MB. Give the picture to the clean tasks as `vg.File("hubble.jpg")`, with a row and a column, as `one_file.py` does. `exercise/solution.py` sent 4.26 MB. The table can stay a value, because the worker keeps it in memory. With the table alone as a file, in `checks/table_only.py`, the run sent 36.1 MB. The picture and the table can each leave your machine once or twice, so a right program sends between 3 and about 6 MB.

</details>

## Sources

- The two programs in other systems are in `checks/others/`. They were run with [Dask](https://distributed.dask.org/en/latest/locality.html) 2026.11.0, [Ray](https://docs.ray.io/en/latest/ray-core/objects.html) 2.61.0, and [Parsl](https://parsl.readthedocs.io/en/stable/1-parsl-introduction.html) 2026.12.14 on one computer. `sent.py` reads the bytes from the sockets of the program. For Ray these are the sockets of the first node, with everything that its services send. `look_dask.py`, `look_ray.py`, `look_parsl.py`, and `look_vine.py` have the 200 tasks with one catalog. The dictionary is inside of an object there, because Dask searches a plain dictionary for tasks, entry by entry. The lines for this case are [`client.scatter`](https://docs.dask.org/en/stable/best-practices.html) and [`ray.put`](https://docs.ray.io/en/latest/ray-core/patterns/pass-large-arg-by-value.html).
- [Snakemake](https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html) hands results on as files.
