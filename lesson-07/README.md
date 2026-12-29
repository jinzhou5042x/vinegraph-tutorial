# Lesson 7. From a script to functions

After this lesson you can cut a script or a notebook of your own into functions that become tasks.

Before it, [When a Task Fails](../lesson-06). Next, [Graphs That Grow](../lesson-08). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has everything of this page.

## The programs

They need nothing besides Vine Graph. Run them in this order in this folder.

```sh
python3 hot_days_script.py           # 1934 52.3 hot days, after about 4 seconds
python3 one_cut.py                   # the same line, with 11 tasks
python3 hot_days_tasks.py            # the same line below a line about the store, with 12 tasks
python3 hot_days_tasks.py            # the same line, in less than a second
```

In the video you type into a copy of the script, `cp hot_days_script.py my_days.py`. `one_cut.py` is this copy after the first cut. The loop is a list of tasks, and the last lines are the old ones. `hot_days_tasks.py` has both functions. Its results are in the folder `tables`. Delete that folder to start from the beginning.

The store prints `0 hits, 12 stored` in the first run, so 12 tasks ran, and `12 hits, 0 stored` in the second one, so none did.

All programs have `local=True` and run one task at a time. For several cores write `port=9123` in its place, and start a worker in a second terminal with `vine_worker localhost 9123 --cores 8`, as in [Your First Graph](../lesson-03).

Change `HOT = 320` to `HOT = 300` in `hot_days_tasks.py` and start it again. All 12 tasks run, and it prints `1934 74.0 hot days`. Change `len(hot) >= 3` to `len(hot) >= 5`, and one task runs.

## A clock for each block

```python
import time

start = time.time()
...                                  # one block of your script
print(f"loop {time.time() - start:.3f} s")
```

## A sheet for your own script

One row for each block. Print it, or copy it.

| Block | What goes in | What comes out | Seconds | How many times |
|---|---|---|---|---|
| Loop over the stations | `path`, and `HOT` stays on top | `table` | 0.3 | 11 |
| Average and best year | `tables` | one line of text | 0.002 | 1 |
| | | | | |

A name that the block uses and does not make goes in. A name that a later block uses comes out. Seconds times how many times, divided by the cores, is the time to expect. Measure ten of your files first. A real run takes a little longer, because workers have to start and files have to get there. With thousands of files that take less than a second each, give a task a list of a hundred files and put the loop into the function. Our eleven are few enough.

## What your script does, and what you write

| Your script | You write |
|---|---|
| A loop that reads one file each time | `[vg.Function(count, vg.File(path)) for path in paths]` |
| A round that needs the result of the round before | Keep the whole loop in one function. The tasks are what surrounds it, such as one population, one start value, or one sample each |
| A loop over parameters | `[vg.Function(simulate, value) for value in values]` |
| `results.append(result)` in the loop | `return result` in the function, and `results = [task.result() for task in tasks]` after the run |
| `results[name] = result` in the loop | `return result`, and `results = {name: task.result() for name, task in zip(names, tasks)}` after the run |
| A block that makes two things for later | `return table, picture`, and `task[0]` and `task[1]` as arguments of the next tasks |
| A constant at the top | Leave it there. It goes with the function, and the store notices when it changes |
| `table.to_csv("year.csv")` in the loop | The same line in the function, and `task.file("year.csv")` where you make the task. See [Many Tasks, Files, and Commands](../lesson-05) |
| `os.chdir(...)` or a path that starts in your home directory | `vg.File(path)` as an argument. The function gets a path that works where it runs |
| A data frame that later blocks change in place, `df["ratio"] = ...` | `return df` at the end of the function, and the new name in the next one. Each task has its own copy |
| Methods of one large object | A function that gets the object, calls the method, and returns the result |
| Functions in a file of your own | With a worker, `library_files={"helpers.py": "helpers.py"}` on the Executor. See [The Same Program on Workers](../lesson-09) |
| A plot or a print at the very end | Leave it in the program, after `ex.run()` |

## In a notebook

`hot_days.ipynb` has the program in five cells, and it needs Jupyter. `ex = vg.Executor(local=True)` has its own cell, and `ex.close()` is in the last one. Choose "Restart and run all" once, because a name from a deleted cell is in memory until then.

## Errors

| You did | You see | Do this |
|---|---|---|
| A function adds to a list of the program, `tables.append(table)` | No error. With a worker the list is empty after the run, and with a store it is empty in the second run | `return table`, and read `task.result()` |
| A name of the script is missing in the function | `NameError: name 'HOT' is not defined` | Make it an argument, or a constant at the top |
| `return` is missing | No error from this function, and every result is `None`. The function that reads them fails | `return table` in the last line |
| `path.name` in a function that gets `vg.File(path)` | `AttributeError: 'str' object has no attribute 'name'`, because a task gets the path as text | `Path(path).name` |
| The call by hand prints `False` | The function used a name that the loop had left behind | Call it above the loop, as in the video, and Python names the missing one |
| `vg.Function(hot_days(path))` | `TypeError`, because the function ran already | `vg.Function(hot_days, vg.File(path))` |

## Exercise

`exercise/start.py` finds the longest frost at each of eleven weather stations. It is one long script. Cut it into functions and make a graph that prints the same table.

```sh
cd exercise
python3 start.py
```

<details><summary>Hint 1</summary>

What a block reads and does not make itself is an argument. The first step in the loop needs `path`. The second step needs `highs` and the name of the station.

</details>

<details><summary>Hint 2</summary>

What a later block reads is returned. The table needs `longest`, the name of the station, and `end`.

</details>

<details><summary>Answer</summary>

It is in `solution.py`. The first line is `45 days until 1977-02-08 at USC00123418`. One function for both steps is fine too. Compare your call by hand with `rows[0]` of the script.

</details>

## The same step in other systems

`hot_days` and `hottest` ran without a change in all of them, and each printed `1934 52.3 hot days`.

- `multiprocessing`, `pool.map(hot_days, paths)`, below `if __name__ == "__main__":`, because each process imports your program. https://docs.python.org/3/library/multiprocessing.html
- Dask, `dask.delayed(hot_days)(path)`. https://docs.dask.org/en/stable/delayed.html
- Ray, `ray.remote(hot_days).remote(path)`, and `hottest(ray.get(tables))`. https://docs.ray.io/en/latest/ray-core/tasks.html
- Parsl, `python_app(hot_days)(path)`, and `hottest([table.result() for table in tables])`. It ran here with threads. For Parsl's workers in other processes, put the imports and `HOT` into the function. https://parsl.readthedocs.io/en/stable/userguide/apps/python.html

## A cache on a function

`joblib.Memory` keeps the results of a function in a folder and compares its code and its arguments. A number that stands outside of the function is in neither of them, so write it as an argument there, `def hot_days(path, HOT)`. Vine Graph also compares the constants and the helper functions that a function uses. Both ran on this page's program with joblib 1.6.0.

| Change | Vine Graph | joblib |
|---|---|---|
| `HOT = 300` at the top | 12 tasks run, `1934 74.0 hot days` | 0 calls, `1934 52.3 hot days` |
| `HOT = 300`, with `HOT` as an argument | | 12 calls, `1934 74.0 hot days` |
| `len(hot) >= 5` | 1 task runs | 1 call |
| A comment in `hot_days` | 0 tasks run | 11 calls |

https://joblib.readthedocs.io/en/stable/user_guide/memory.html

## Credit

Weather data from the National Centers for Environmental Information of NOAA, Global Historical Climatology Network daily, public domain. A frost here is a day on which the highest temperature stayed below 0 degrees Celsius.
