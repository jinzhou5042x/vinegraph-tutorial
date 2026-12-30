# Vine Graph tutorial

You have a Python loop over many files, and it takes all night. Vine Graph runs the same function on all of your cores, keeps every result, and goes on when a file is broken.

```python
import ndcctools.vine_graph as vg

tasks = [vg.Function(count, vg.File(path)).set(cache=True) for path in paths]
with vg.Executor(store="results") as ex:
    ex.run(tasks)
    print([task.result() for task in tasks])
```

![The loop took 34 seconds, the first start with Vine Graph 6.2 seconds, and the second start 0.6 seconds](three-runs.svg)

These are sixteen files on eight cores, each run once on the same computer. The second start takes everything from the folder `results`. When you repair one file, one task runs.

The same program runs on one laptop and on a hundred machines of a cluster. A task is a Python function or any command, such as an R script. Tasks can read the results of other tasks, and Vine
Graph finds the order.

## Installation

You need Linux and conda. The Python that you have stays as it is.

```sh
git clone https://github.com/jinzhou5042x/vinegraph-tutorial.git
cd vinegraph-tutorial
bash install.sh
conda activate vinegraph
```

The script makes a new conda environment with the name `vinegraph` and builds Vine Graph in it, which takes a few minutes. `bash install.sh 16` builds with sixteen cores. At the end it runs a small graph, and
says `1 + 4 = 5` and `Everything is there.` Type `conda activate vinegraph` in each new terminal. The page of [the first video](lesson-01#questions) says what to do on a Mac or on Windows.
To remove all of it, type `conda env remove -n vinegraph` and delete this folder.

## Your own loop, now

```sh
cp templates/my_loop.py ~/my_project
```

Open the file, put in the folder with your files and your function, and start it with `python3 my_loop.py`. When your function imports a package that isn't there yet, install it in the environment `vinegraph`, for example with
`pip install astropy`. For a command take `my_commands.py`, and for many settings `my_sweep.py`. The page of
[templates](templates) has more shapes, such as several steps for each file, one large file, and rounds.

## The class

Quick Start is four videos, each with a notebook and a page. The notebook has the programs with the output of our runs, so you can read it here without an installation. The page has the tables, the errors,
and the answers that you look up later. The first one is enough for a loop over files.

| Quick Start | Afterwards you can | |
|---|---|---|
| Run a Python Loop in Parallel | Run your own function on your own files, and the second time from the store | [Notebook](lesson-01/lesson-01.ipynb), [page](lesson-01) |
| Your Program on More Machines | Let other computers work on your files | [Notebook](lesson-02/lesson-02.ipynb), [page](lesson-02) |
| When Something Goes Wrong | Find the first place to look when a program stops, waits, or gives a wrong number | [Notebook](lesson-03/lesson-03.ipynb), [page](lesson-03) |
| Why Vine Graph? | Say what a graph does for you, and when Dask, Ray, Parsl, or Snakemake is the better choice | [Notebook](lesson-04/lesson-04.ipynb), [page](lesson-04) |

Going Deeper has one video for each question that comes up later, in any order.

| Going Deeper | Afterwards you can | |
|---|---|---|
| Change One Line, Run One Task | Say before a run which tasks a change brings back, and go on after a stop | [Notebook](lesson-05/lesson-05.ipynb), [page](lesson-05) |
| Run a Command on Every File | Run a tool from the shell on every file, and give what it writes to a Python function | [Notebook](lesson-06/lesson-06.ipynb), [page](lesson-06) |
| What a Task Needs | Say how much memory, how many cores, and which card a task needs | [Notebook](lesson-07/lesson-07.ipynb), [page](lesson-07) |
| When a Worker Disappears | Say what runs again when a machine is gone, and make it less | [Notebook](lesson-08/lesson-08.ipynb), [page](lesson-08) |
| Why Is It Slow? | Read the picture of a run, and choose the right size of a task | [Notebook](lesson-09/lesson-09.ipynb), [page](lesson-09) |
| Coming from Another System | Move a program from Dask, Snakemake, a job array, Parsl, or Ray | [Notebook](lesson-10/lesson-10.ipynb), [page](lesson-10) |

Four more lessons have no video. They are a notebook and a page each.

| To read and run | Afterwards you can | |
|---|---|---|
| Why a Graph? | Draw the graph of your own work, and say what it is good for | [Notebook](lesson-11/lesson-11.ipynb), [page](lesson-11) |
| From a Script to Functions | Cut a long script into functions that become tasks | [Notebook](lesson-12/lesson-12.ipynb), [page](lesson-12) |
| Tasks That Make Tasks | Make one task for each item that another task finds | [Notebook](lesson-13/lesson-13.ipynb), [page](lesson-13) |
| Share It with Your Group | Give somebody a folder that runs with one command and starts from your results | [Notebook](lesson-14/lesson-14.ipynb), [page](lesson-14) |

## The notebooks

```sh
conda activate vinegraph
jupyter lab
```

Open one, for example `lesson-01/lesson-01.ipynb`, and run its cells from top to bottom with Shift and Enter.

- The first cell makes a folder `work` beside the notebook, and everything runs in there. Run the cell again to start over, or delete the folder.
- A cell that begins with `%%writefile count.py` writes the rest of it into the file `count.py`. So the programs are plain files, as in the video.
- `!` in front of a line gives it to the shell. In a terminal you type the same line without it, in the folder `work`.

When Jupyter runs on another machine, start it there with `jupyter lab --no-browser --port 8888`. Then type `ssh -L 8888:localhost:8888 you@that-machine` on your own computer, and open the address that
Jupyter printed.

## Something broke

| You see | Go to |
|---|---|
| `No such file or directory` for a file that is there | [Run a Python Loop in Parallel](lesson-01#mistakes) |
| `a Function takes a function and its arguments` | [Run a Python Loop in Parallel](lesson-01#mistakes) |
| No worker connects, or `environment does not match the Manager's` | [Your Program on More Machines](lesson-02) |
| `task Task(4, ...) failed` or `did not run because task ... failed` | [When Something Goes Wrong](lesson-03) |
| A worker is gone, and tasks run again | [When a Worker Disappears](lesson-08) |
| All cores are taken and it is still slow | [Why Is It Slow?](lesson-09) |
| The bar stops before the end, or a result is wrong and there is no message | [When Something Goes Wrong](lesson-03) |
| `No module named` on a worker, or every task has the same random numbers | [When Something Goes Wrong](lesson-03) |

The [manual](https://github.com/JinZhou5042/cctools/blob/vine-graph/doc/manuals/taskvine/vine-graph.md) has every call and every setting.

## Picture and license

The Hubble Ultra Deep Field in `shared` is by NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0.

The programs, the notebooks, and the pages are under the [MIT license](LICENSE), so copy them into your own work. Vine Graph itself is a part of CCTools, which is under the GNU General Public License,
version 2.
