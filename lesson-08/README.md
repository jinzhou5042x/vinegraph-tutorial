# What a Worker Lacks

After this video you can bring modules, files, and seeds to a worker, and get back what your function found.

```python
with vg.Executor(library_files={"sky.py": "sky.py"},
                 library_modules=["sky"]) as ex:
    ex.run(tasks)
```

**Notebook.** [lesson-08.ipynb](lesson-08.ipynb) has every program of the video with its output. Before it, [Many Machines](../lesson-07). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## What your function uses

Each task has a folder of its own, also on your own computer. A function of the main program travels with its task.

| It uses | On the worker | You write |
|---|---|---|
| A module of yours, `sky.py` | Missing | `library_files={"sky.py": "sky.py"}` and `library_modules=["sky"]` |
| Several modules in a folder, `tools/` | Missing | `library_files={"tools": "tools"}` and `library_modules=["tools"]` |
| A package, such as scipy | There, from the environment in which the worker started | Nothing |
| A file, by its name | Missing | `vg.File(path)` as an argument. The function gets a path |
| `print()`, or a list that it fills | They stay there | `return` what you want to see |
| A random generator of your program, `rng` | A copy for each task, and all of them start at the same place | A seed as an argument, `vg.Function(count_again, vg.File(path), k)` |
| `np.random.normal()` or `random.random()` | Other numbers in each task and in each run | A seed as an argument, when you want the same numbers tomorrow |
| A number or a small list of your program | A copy for each task | Nothing |
| A large object that all tasks read, such as a model | A copy for each task | `vg.Executor(shared={"model": model})`, and `vg.Shared("model")` as the argument. Each worker loads it once |

**`library_files` or `library_modules`?** The first one sends the file, and with it alone the program runs. The second one lets the worker import the module once, before the first task. Without it each task imports the module again, with everything that the module imports. An installed package works there too, `library_modules=["scipy.ndimage"]`.

**The store.** When you change `sky.py`, the tasks that use it run again. A task with a `vg.Shared` object is never stored.

**Notebooks.** A function in a cell travels with its task. For a module beside the notebook you need the two settings as in a program.

## Mistakes

| You see | The worker lacks | You do this |
|---|---|---|
| `No module named 'sky'`, then `The module 'sky' is a local file of this program` | A module of yours | Copy the two settings from the message |
| `No module named 'scipy'` | A package | Install it in the environment where the worker runs, and start the worker again |
| `No such file or directory: 'limit.txt'` for a file that you have | The file | `vg.File("limit.txt")` as an argument |
| Nothing, and a list stays empty | The way back | `return` it |
| Nothing, and all tasks have the same random numbers | A generator of its own for each task | Make it in the function, from a seed that is an argument |
| `vine_worker: command not found` | The environment | `conda activate vinegraph` in that terminal |
| `environment does not match the Manager's: python 3.12 on this Worker but 3.14 on the Manager` | The same version of Python | The same environment on both machines |

## How the same mistake looks elsewhere

With one generator of the program in eight tasks, `multiprocessing.Pool` with two processes gave four different counts, Dask gave one, Ray gave four, and Vine Graph gave one. With a seed for each task each count is a measurement of its own in all of them. Each program ran once here.
