# Run a Python Loop in Parallel

After this video you can run a loop over files on up to 8 cores of your computer, and the second time from the store.

```python
import ndcctools.vine_graph as vg

tasks = [vg.Function(count, vg.File(path)).set(cache=True) for path in paths]
with vg.Executor(store="results") as ex:
    ex.run(tasks)
    for path, task in zip(paths, tasks):
        print(path.name, task.result())
```

The loop took 34 seconds, the first start with Vine Graph 7 seconds, and the second start 0.8 seconds, each run once on the same machine with 8 cores.

**The answer to the exercise.** All sixteen tasks run, because all of them use the function that you have changed.

**Notebook.** [lesson-01.ipynb](lesson-01.ipynb) has every program of the video with its output. Next, [Your Program on More Machines](../lesson-02).

## Installation

You need Linux and conda.

```sh
git clone https://github.com/jinzhou5042x/vinegraph-tutorial.git
cd vinegraph-tutorial
bash install.sh
conda activate vinegraph
jupyter lab lesson-01/lesson-01.ipynb
```

`install.sh` takes about two minutes, or four when it builds Vine Graph from its source. The packages of your own functions go into the same environment, for example with `pip install astropy` after `conda activate vinegraph`.

`No module named 'ndcctools'` or `jupyter: command not found` means that the terminal has no environment yet. Type `conda activate vinegraph`, and start again.

## Your own loop

Copy [my_loop.py](../templates/my_loop.py) into your folder. It has two places for you.

1. The line with `paths` gets your folder, for example `Path("samples").glob("*.csv")`. With `[:3]` at its end it takes three files.
2. The function `work` gets the path of one file and returns a value. A list or a tuple fills several columns of the table. An array or a table of pandas is a result too, and then you write your own lines at the end of the program, because `my_table.csv` has one row for each file.

Run it with three files first. Then take `[:3]` out and run it again. The results are in `my_table.csv`, and what was computed once stays in the folder `my_results`.

## What each call does

| You write | What it does |
|---|---|
| `vg.Function(count, vg.File(path))` | Makes a task, which is a call that runs later. The function comes first, then its arguments |
| `vg.File(path)` | Takes the file to the task. The function gets a path that it can open |
| `vg.Executor()` | Starts one worker on this computer, with one core for each core that you have, at most 8. It ends with the `with` |
| `ex.run(tasks)` | Runs them and waits for all |
| `task.result()` | What the function returned |
| `.set(cache=True)` and `store="results"` | Keep the results in the folder `results`, for the next start. You need both |

## Mistakes

| You wrote | You see | Write this |
|---|---|---|
| `vg.Function(count, path)` | `FileNotFoundError: [Errno 2] No such file or directory: 'tiles/00.npy'`, and the file is there | `vg.Function(count, vg.File(path))`, because a task runs in a folder of its own |
| `vg.Function(count(path))` | `TypeError: a Function takes a function and its arguments, such as vg.Function(train, data_task, lr=0.1)` | `vg.Function(count, vg.File(path))`, with a comma |
| `task.result()` after the `with` | `RuntimeError: The Executor that ran Task(1, count) is closed, so its result is gone.` | Indent the line, so that it belongs to the `with` |
| `ex.run(tasks).result()` with a list | `AttributeError: 'list' object has no attribute 'result'` | `[task.result() for task in tasks]` after `ex.run(tasks)` |
| `path.stem` in the function | `AttributeError: 'str' object has no attribute 'stem'` | `path = Path(path)` in the first line of the function, because it gets the path as a text. The name of the file is the same |
| `results.append(x)` in the function | The list stays empty | `return x` in the function, and `task.result()` after the run |
| `savefig("plot.png")` in the function | No error, and no picture in your folder | `plot_file = task.file("plot.png")` before the run, and `plot_file.save("plot.png")` after it, inside the `with` |
| `from model import simulate`, a file of your own | `ModuleNotFoundError: No module named 'model'` | `vg.Executor(library_files={"model.py": "model.py"})` |
| `store="results"` without `cache=True` | No error, and every start computes everything | `.set(cache=True)` on the tasks |

## Questions

- **The bar shows another number than the voice.** While `run()` waits, a bar counts the tasks that are not done when the waiting begins. A result from the store may already be there by then. The line with `hits` and `stored` has the right numbers.
- **Can I use a Mac or Windows?** The commands are for Linux. On Windows, install WSL, which gives you a Linux terminal, and type the same commands there. On a Mac, use a virtual machine with Linux, or log in to a Linux machine. We tested them on Linux only.
- **When does a task run again?** When the function, one of its arguments, or the file has changed. A file counts as changed when its path, its size, or its time of change is new. The video [Change One Line, Run One Task](../lesson-03) is about this.
- **How do I throw the results away?** Delete the folder `results`.
- **My files are very large.** `vg.File` copies each one into the folder of the worker. With `vg.Function(count, str(path.resolve()))` the function reads the file where it is. Then the store sees only the text of the path, and it misses a file that has changed.
- **Where is the text that my function prints?** It stays with the worker. Return what you want to see.
- **I need more than 8 cores.** Then you start the workers yourself, on this computer or on many. The video [Your Program on More Machines](../lesson-02) is about this.
- **How long should one task take?** A second or more. For calls of a few milliseconds, give each task a list of files.
