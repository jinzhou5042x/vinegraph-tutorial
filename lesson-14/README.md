# Share It with Your Group

After this lesson you can give somebody a folder that runs with one command and starts from the results that are there.

```python
def clean(path): ...                        # 1. the work, which runs in the tasks

def count_all(folder, limit=8, cache=False):  # 2. the graph, which another program can import
    ...
    return vg.Function(sum, tasks)

if __name__ == "__main__":                  # 3. the command line, for a person
    ...
    with vg.Executor(port=args.port, store=args.store) as ex:
        print(ex.run(count_all(args.tiles, args.limit, bool(args.store))).result())
```

This lesson has no video. **Notebook.** [lesson-14.ipynb](lesson-14.ipynb) has the whole program, the check, the shared results, and an exercise. Before it, [Why Is It Slow?](../lesson-09). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## The folder that you send

| File | What is in it |
|---|---|
| `galaxies.py` | The functions, one function that makes the graph, and the command line |
| `check.py`, `small/` | A run with two small files, and the answer that you know |
| `README.md` | Five short answers, as below |

```text
# Galaxies in a folder of tiles
galaxies.py counts the galaxies in each tile and adds them up.

## What you need
Linux, and an environment with Vine Graph, numpy, and scipy.

## Try it
    python3 check.py                       # OK, after a few seconds

## Run it with your tiles
    python3 galaxies.py tiles              # 5015 galaxies, for our sixteen tiles
    python3 galaxies.py --help             # a limit, workers, a folder for results

## Start from our results
    python3 galaxies.py /shared/tiles --store /shared/results
```

A path, a port, a name of a machine, and a number that others may want to change become arguments. Send the function that makes the tasks. A task itself can't be saved in a file, and `pickle` says `Task(...) cannot be serialized`.

## One folder of results for several people

| Has to be the same | May differ |
|---|---|
| The code of the function, and of the functions that it calls | The folder and the name of the program |
| Its arguments | The person who runs it |
| Path, size, and time of each input file | One computer or a cluster |
| The environment, with Python and the packages that the functions import | The options that a task doesn't see, such as the port |

- **The files stay in one place.** A copy of the tiles has another path, so everything runs again. Send the path of the folder.
- **One environment.** A package such as numpy counts with its path and time. So make one environment on the shared disk, and let everybody activate it.
- **Permissions.** Make an empty folder once with `mkdir -p results && chgrp GROUP results && chmod 2770 results`. Then each person types `umask 002` before a run, because the folders inside of the store take their permissions from it.
- **Trust.** Loading a result can run code, because it's Python's `pickle`. Share the folder with people whose programs you would run, too.
- **A program that imports your file.** Functions of a module count with the path of the module. So `more.py` doesn't find what `python3 galaxies.py` has stored. It computes once, and finds its own results from then on.

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| `Permission denied: '/data/ana/results'` | A path of the other person is in the program | Make it an argument |
| `ModuleNotFoundError: No module named 'galaxies'` | The worker doesn't have the file that you import | `library_files={"galaxies.py": "galaxies.py"}` and `library_modules=["galaxies"]` ([When Something Goes Wrong](../lesson-03)) |
| `has cache=True, which needs a store` | A task wants to be kept, and the Executor has no folder for it | `vg.Executor(store="results")`, or `cache=False` as in `count_all` |
| `0 hits` for the second person | A copy of the files, another environment, or another version of the function | The table above, from top to bottom |
| `the store could not keep the result of Task(...): Permission denied` | You may read the folder of the store and not write to it | `umask 002` for everybody, and `chmod -R g+w results` once by its owner |
