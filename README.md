# Vine Graph tutorial

Vine Graph is a Python library that runs your functions and shell commands on many machines. If you have a loop over files, samples, or parameters, and it takes too long,
you are in the right place.

Each lesson is a video, and it has a notebook and a page here. The notebook has the programs of the video, their runs, and an exercise with its answer. The page has what you
look up later, such as tables, errors, and links.

## Installation

You need Linux and conda. These lines get the tutorial, build Vine Graph, and put it into a new conda environment with the name `vinegraph`. The Python that you have stays as
it is.

```sh
git clone https://github.com/jinzhou5042x/vinegraph-tutorial.git
cd vinegraph-tutorial
bash install.sh
conda activate vinegraph
```

The build uses four cores, and `bash install.sh 16` uses sixteen. With four cores it took us three minutes, downloads included. At the end the script runs a small graph, and it says `1 + 4 = 5` and `Everything is there.`
`bash check.sh` repeats this check at any time. Type `conda activate vinegraph` in each new terminal.

The page of [lesson 3](lesson-03/README.md#questions) says what to do on a Mac or on Windows. To remove all of it, type `conda env remove -n vinegraph` and delete this folder.

## The notebooks

```sh
conda activate vinegraph
jupyter lab
```

Open the notebook of a lesson, for example `lesson-03/lesson-03.ipynb`, and run its cells from top to bottom with Shift and Enter. You can read them here without an installation too, because
they have the output of our runs.

- The first cell makes a folder `work` beside the notebook with the data of the lesson. Everything runs in there. Run the cell again to start over, or delete the folder.
- A cell that begins with `%%writefile count.py` writes the rest of it into the file `count.py`. So the programs are plain files, as in the video.
- `!` in front of a line gives it to the shell. In a terminal you type the same line without it, in the folder `work`.
- A cell that begins with `%%bash --bg` starts something in the background, mostly a worker. In the video it has a terminal of its own.
- When you are done, choose Kernel and then Shut Down Kernel, which stops the worker too. Do this before you open the next notebook, because they all use port 9123.

When Jupyter runs on another machine, start it there with `jupyter lab --no-browser --port 8888`. Then type `ssh -L 8888:localhost:8888 you@that-machine` on your own computer, and open the address that Jupyter printed.

## Start here

| You have | Take these lessons |
|---|---|
| A laptop and a folder of files | [1](lesson-01), [3](lesson-03), [5](lesson-05), [6](lesson-06), [12](lesson-12) |
| An account on a cluster | [1](lesson-01), [3](lesson-03), [5](lesson-05), [9](lesson-09), [11](lesson-11) |
| A program in Dask | [4](lesson-04), [3](lesson-03), [9](lesson-09), [11](lesson-11) |

## Lessons

| Lesson | After it you can | Open |
|---|---|---|
| 1. The Big Picture | Say what a batch system does, what Vine Graph does, and what is left for you | [Notebook](lesson-01/lesson-01.ipynb), [page](lesson-01) |
| 2. Why a Graph? | Draw the graph of your own work and say what has to run again after a change | [Notebook](lesson-02/lesson-02.ipynb), [page](lesson-02) |
| 3. Your First Graph | Turn a loop into a graph and run it on all cores of your machine | [Notebook](lesson-03/lesson-03.ipynb), [page](lesson-03) |
| 4. Vine Graph as a One Stop Solution | Pick the line of Vine Graph for a need that you know from Dask, Ray, Parsl, Snakemake, or Nextflow | [Notebook](lesson-04/lesson-04.ipynb), [page](lesson-04) |
| 5. Many Tasks, Files, and Commands | Turn a shell loop over a folder of files into a program, with your own tools and files | [Notebook](lesson-05/lesson-05.ipynb), [page](lesson-05) |
| 6. When a Task Fails | Find the file behind a failed task, finish all the others, and repair the rest | [Notebook](lesson-06/lesson-06.ipynb), [page](lesson-06) |
| 7. From a Script to Functions | Cut a script or a notebook into functions that become tasks | [Notebook](lesson-07/lesson-07.ipynb), [page](lesson-07) |
| 8. Graphs That Grow | Make one task for each item of a list that another task finds | [Notebook](lesson-08/lesson-08.ipynb), [page](lesson-08) |
| 9. The Same Program on Workers | Take your program to a worker and give the worker what it lacks | [Notebook](lesson-09/lesson-09.ipynb), [page](lesson-09) |
| 10. What a Task Needs | Say how many cores, how much memory, and which software a task needs | [Notebook](lesson-10/lesson-10.ipynb), [page](lesson-10) |
| 11. On a Cluster | Start workers through Slurm, HTCondor, or SGE, and find out why one does not come | [Notebook](lesson-11/lesson-11.ipynb), [page](lesson-11) |
| 12. Compute It Once | Start a stopped program again so that only the rest runs | [Notebook](lesson-12/lesson-12.ipynb), [page](lesson-12) |
| 13. Plot a Run | Draw a run with one command and say what to look for | [Notebook](lesson-13/lesson-13.ipynb), [page](lesson-13) |
| 14. The Life of a Task | Take a hole in the plot and say from the log what the idle cores waited for | [Notebook](lesson-14/lesson-14.ipynb), [page](lesson-14) |
| 15. Where the Data Is | Say how many megabytes a run sends, and change the program so that less of it travels | [Notebook](lesson-15/lesson-15.ipynb), [page](lesson-15) |
| 16. When a Result Can Go | Read how much disk a run needs at most, and bring it down | [Notebook](lesson-16/lesson-16.ipynb), [page](lesson-16) |
| 17. When a Worker Disappears | Say which tasks run again when a worker is gone, and make a loss cost less | [Notebook](lesson-17/lesson-17.ipynb), [page](lesson-17) |
| 18. Where the Time Goes | Choose how much work goes into one task, and see in the log whether the choice was good | [Notebook](lesson-18/lesson-18.ipynb), [page](lesson-18) |
| 19. Debug a Graph | Go from "it crashed", "it's stuck", or "the number looks wrong" to the first place to look | [Notebook](lesson-19/lesson-19.ipynb), [page](lesson-19) |
| 20. Share Your Graph | Give somebody a folder that runs with one command and starts from the results that you have | [Notebook](lesson-20/lesson-20.ipynb), [page](lesson-20) |
| 21. The Whole Program | Plan a graph on paper, write it, and begin with a loop of your own | [Notebook](lesson-21/lesson-21.ipynb), [page](lesson-21) |

## Something broke

| You see | Go to |
|---|---|
| `a Function takes a function and its arguments` | [Lesson 3](lesson-03/README.md#mistakes) |
| `has not been submitted` or `was never submitted` | [Lesson 3](lesson-03/README.md#mistakes) |
| `No such file or directory` for a file that is there | [Lesson 5](lesson-05) |
| `task Task(4, ...) failed` or `did not run because task ... failed` | [Lesson 6](lesson-06) |
| `could not be fetched: HTTP Error 404` | [Lesson 6](lesson-06) |
| `object is not iterable` or `its builder returned int` | [Lesson 8](lesson-08) |
| `No module named` on a worker | [Lesson 9](lesson-09) |
| `print()` shows nothing, or every task has the same random numbers | [Lesson 9](lesson-09) |
| `requests 64 cores; the largest connected Worker has 4` | [Lesson 10](lesson-10) |
| `oom_kill`, or a task that runs again and again while its workers go away | [Lesson 10](lesson-10) |
| `command not found` on a worker for a tool that you have | [Lesson 10](lesson-10) |
| No worker connects, or `environment does not match the Manager's` | [Lesson 11](lesson-11) |
| `Disk quota exceeded` | [Lesson 11](lesson-11) |
| The bar stops before the end, or a result is wrong and there is no message | [Lesson 19](lesson-19) |
| `DUE TO TIME LIMIT`, or the second run computes everything again | [Lesson 12](lesson-12) |
| Idle cores in the middle of a run | [Lesson 14](lesson-14) |
| A result that was there takes seconds to read | [Lesson 16](lesson-16) |
| It works, and it is slow | [Lesson 18](lesson-18) |

The [manual](https://github.com/JinZhou5042/cctools/blob/vine-graph/doc/manuals/taskvine/vine-graph.md) has every call and every setting.

## What else is here

| Folder or file | What it is |
|---|---|
| `shared` | The picture, the weather stations, and the programs that several lessons use. The notebooks copy them |
| [`other-systems`](other-systems) | The programs in Dask, Ray, Parsl, and Snakemake behind the comparisons of the pages |
| `install.sh`, `requirements.txt` | The installation, and the Python packages of the lessons |
| `check.sh` | Says whether this terminal has everything |

## Pictures and data

The Hubble Ultra Deep Field is by NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0. The weather data is from the
Global Historical Climatology Network of NOAA, https://www.ncei.noaa.gov/pub/data/ghcn/daily/, public domain.

## License

The programs, the notebooks, and the pages are under the [MIT license](LICENSE), so copy them into your own work. The picture and the weather data keep the terms above. Vine Graph itself is a part of
CCTools, which is under the GNU General Public License, version 2.
