# Vine Graph tutorial

Vine Graph is a Python library that runs your functions and shell commands on many machines. If you have a loop over files, samples, or parameters, and it takes too long,
you are in the right place.

Each lesson is a video, and it has a folder here with the programs, the data, and an exercise with its answer. The page of the folder has the commands in their order,
what they print, and the errors that people run into.

## Installation

You need Linux and conda. These lines get the tutorial, build Vine Graph, and put it into a new conda environment with the name `vinegraph`. The Python that you have stays as
it is.

```sh
git clone https://github.com/jinzhou5042x/vinegraph-tutorial.git
cd vinegraph-tutorial
bash install.sh
conda activate vinegraph
```

The build uses four cores, and `bash install.sh 16` uses sixteen. With four cores it took us three minutes, downloads included. At the end the script runs a small graph, and its last lines say `1 + 4 = 5` and `Everything is there.`
`bash check.sh` repeats this check at any time. Type `conda activate vinegraph` in each new terminal.

The page of [lesson 3](lesson-03/README.md#questions) says what to do on a Mac or on Windows, and how to work in a notebook.

| File | What it does |
|---|---|
| `install.sh` | Gets the source of Vine Graph into `cctools`, makes the environment, builds, and checks |
| `check.sh` | Says whether this terminal has everything |
| `requirements.txt` | The Python packages of the lessons, `numpy`, `scipy`, `pillow`, `matplotlib`, `pandas`, and Dask for lesson 4 |
| `requirements-others.txt` | Dask, Ray, Parsl, and Snakemake in the versions of the comparisons. Put them into an environment of their own |

To remove all of it, type `conda env remove -n vinegraph` and delete this folder.

## Start here

| You have | Take these lessons |
|---|---|
| A laptop and a folder of files | [1](lesson-01), [3](lesson-03), [5](lesson-05), [6](lesson-06), [12](lesson-12) |
| An account on a cluster | [1](lesson-01), [3](lesson-03), [5](lesson-05), [9](lesson-09), [11](lesson-11) |
| A program in Dask | [4](lesson-04), [3](lesson-03), [9](lesson-09), [11](lesson-11) |

## Lessons

| Lesson | After it you can |
|---|---|
| [1. The Big Picture](lesson-01) | Say what a batch system does, what Vine Graph does, and what is left for you |
| [2. Why a Graph?](lesson-02) | Draw the graph of your own work and say what has to run again after a change |
| [3. Your First Graph](lesson-03) | Turn a loop into a graph and run it on all cores of your machine |
| [4. Vine Graph as a One Stop Solution](lesson-04) | Pick the line of Vine Graph for a need that you know from Dask, Ray, Parsl, Snakemake, or Nextflow |
| [5. Many Tasks, Files, and Commands](lesson-05) | Turn a shell loop over a folder of files into a program, with your own tools and files |
| [6. When a Task Fails](lesson-06) | Find the file behind a failed task, finish all the others, and repair the rest |
| [7. From a Script to Functions](lesson-07) | Cut a script or a notebook into functions that become tasks |
| [8. Graphs That Grow](lesson-08) | Make one task for each item of a list that another task finds |
| [9. The Same Program on Workers](lesson-09) | Take your program to a worker and give the worker what it lacks |
| [10. What a Task Needs](lesson-10) | Say how many cores, how much memory, and which software a task needs |
| [11. On a Cluster](lesson-11) | Start workers through Slurm, HTCondor, or SGE, and find out why one does not come |
| [12. Compute It Once](lesson-12) | Start a stopped program again so that only the rest runs |
| [13. Plot a Run](lesson-13) | Draw a run with one command and say what to look for |
| [14. The Life of a Task](lesson-14) | Take a hole in the plot and say from the log what the idle cores waited for |
| [15. Where the Data Is](lesson-15) | Say how many megabytes a run sends, and change the program so that less of it travels |
| [16. When a Result Can Go](lesson-16) | Read how much disk a run needs at most, and bring it down |
| [17. When a Worker Disappears](lesson-17) | Say which tasks run again when a worker is gone, and make a loss cost less |
| [18. Where the Time Goes](lesson-18) | Choose how much work goes into one task, and see in the log whether the choice was good |
| [19. Debug a Graph](lesson-19) | Go from "it crashed", "it's stuck", or "the number looks wrong" to the first place to look |
| [20. Share Your Graph](lesson-20) | Give somebody a folder that runs with one command and starts from the results that you have |
| [21. The Whole Program](lesson-21) | Plan a graph on paper, write it, and begin with a loop of your own |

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

The [manual](https://github.com/JinZhou5042/cctools/blob/vine-graph/doc/manuals/taskvine/vine-graph.md) has every call and every setting.

## Pictures and data

The Hubble Ultra Deep Field is by NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0. The weather data is from the
Global Historical Climatology Network of NOAA, https://www.ncei.noaa.gov/pub/data/ghcn/daily/, public domain.

## License

The programs and the pages are under the [MIT license](LICENSE), so copy them into your own work. The picture and the weather data keep the terms above. Vine Graph itself is a part of
CCTools, which is under the GNU General Public License, version 2.
