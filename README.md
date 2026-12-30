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

Each part is a short video with a notebook and a page. The notebook has the programs with the output of our runs, so you can read it here without an installation. The page has the tables, the errors,
and the answers that you look up later. The first three are enough for a loop over files.

| Start | Afterwards you can | |
|---|---|---|
| Run a Python Loop in Parallel | Run your own function on your own files, and the second time from the store | [Notebook](lesson-01/lesson-01.ipynb), [page](lesson-01) |
| One Broken File out of 800 | Keep the good results and repair one file | [Notebook](lesson-02/lesson-02.ipynb), [page](lesson-02) |
| Change One Line, Run One Task | Say what runs again after a change | [Notebook](lesson-03/lesson-03.ipynb), [page](lesson-03) |
| Run a Command on Every File | Use tools that are not Python | [Notebook](lesson-04/lesson-04.ipynb), [page](lesson-04) |
| Crashed, Stuck, or Wrong | Find the first place to look | [Notebook](lesson-06/lesson-06.ipynb), [page](lesson-06) |

| On a cluster | Afterwards you can | |
|---|---|---|
| Many Machines | Start workers, and find out why none comes | [Notebook](lesson-07/lesson-07.ipynb), [page](lesson-07) |
| What a Worker Lacks | Take your modules, files, and random numbers to the workers | [Notebook](lesson-08/lesson-08.ipynb), [page](lesson-08) |
| Memory, Cores, and GPUs | Say what a task needs | [Notebook](lesson-09/lesson-09.ipynb), [page](lesson-09) |
| The Time Limit Is Up | Go on where a stopped program was | [Notebook](lesson-10/lesson-10.ipynb), [page](lesson-10) |
| When a Worker Disappears | Say which tasks run again | [Notebook](lesson-11/lesson-11.ipynb), [page](lesson-11) |

| You know another way | Afterwards you can | |
|---|---|---|
| Why a Graph? | Draw your work as a graph, and say what that gives you | [Notebook](lesson-12/lesson-12.ipynb), [page](lesson-12) |
| Coming from a Job Array | Turn an array into one program | [Notebook](lesson-13/lesson-13.ipynb), [page](lesson-13) |
| Coming from Dask | Move a Dask program, with one line or call by call | [Notebook](lesson-14/lesson-14.ipynb), [page](lesson-14) |
| Coming from Snakemake or Nextflow | Move your rules one after the other | [Notebook](lesson-15/lesson-15.ipynb), [page](lesson-15) |
| Coming from Parsl or Ray | Find your calls in a table | [Notebook](lesson-16/lesson-16.ipynb), [page](lesson-16) |

| Later | Afterwards you can | |
|---|---|---|
| From a Script to Functions | Cut a script into functions that become tasks | [Notebook](lesson-17/lesson-17.ipynb), [page](lesson-17) |
| Tasks That Make Tasks | Make one task for each item that another task finds | [Notebook](lesson-18/lesson-18.ipynb), [page](lesson-18) |
| Why Is It Slow? | Draw a run, and choose how much goes into one task | [Notebook](lesson-19/lesson-19.ipynb), [page](lesson-19) |
| Data and Disk | Send less, and fill less disk | [Notebook](lesson-20/lesson-20.ipynb), [page](lesson-20) |
| Share It with Your Group | Give somebody a folder that runs with one command | [Notebook](lesson-21/lesson-21.ipynb), [page](lesson-21) |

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
| `task Task(4, ...) failed` or `did not run because task ... failed` | [One Broken File out of 800](lesson-02) |
| Everything runs again, or an old answer comes back | [Change One Line, Run One Task](lesson-03) |
| `a placeholder of a command line is a name in braces` | [Run a Command on Every File](lesson-04) |
| The bar stops before the end, or a result is wrong and there is no message | [Crashed, Stuck, or Wrong](lesson-06) |
| No worker connects, or `environment does not match the Manager's` | [Many Machines](lesson-07) |
| `No module named` on a worker, or every task has the same random numbers | [What a Worker Lacks](lesson-08) |
| `killed by signal 9`, or `the largest connected Worker has` | [Memory, Cores, and GPUs](lesson-09) |
| `its builder returned` | [Tasks That Make Tasks](lesson-18) |
| It works, and it is slow | [Why Is It Slow?](lesson-19) |
| `No space left on device` or `Disk quota exceeded` | [Data and Disk](lesson-20) |

The [manual](https://github.com/JinZhou5042/cctools/blob/vine-graph/doc/manuals/taskvine/vine-graph.md) has every call and every setting.

## Picture and license

The Hubble Ultra Deep Field in `shared` is by NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0.

The programs, the notebooks, and the pages are under the [MIT license](LICENSE), so copy them into your own work. Vine Graph itself is a part of CCTools, which is under the GNU General Public License,
version 2.
