# Lesson 21. The whole program

After this lesson you can plan a graph on paper and write it.

Before it, [Share Your Graph](../lesson-20). This is the last lesson. Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has everything of this page. `town.py` is the program of the lesson, `your_loop.py` is the start for a loop of your own, and `stations.txt` is the list of the 40,932 stations of GHCN-Daily that measure the highest temperature of the day, each with its place and its first and last year.

## The plan

Start at the end, and ask at each circle what it needs.

```
bars.png <- draw <- average <- hot_days, one for each station <- its file <- curl <- nearby <- stations.txt and the town
```

| Part | Reads | Gives | Times | Note |
|---|---|---|---|---|
| `nearby` | the list and the town | names of stations | 1 | |
| `curl` | an address | a file | one for each station | may fail, so `retries` and `time_limit`. Worth keeping, so `cache=True` |
| `hot_days` | a file | the hot days of each year | one for each station | worth keeping |
| `average` | all tables | the mean of each year | 1 | |
| `draw` | the means | `bars.png` | 1 | |

Cut where the work is the same for each file, and cut between two steps when one of them is worth keeping without the other.

## Run it

```sh
python3 town.py 41.71 -86.32                                     # South Bend, 22 stored, 1934 with 52.3 hot days
python3 town.py 41.71 -86.32                                     # 22 hits, and the same answer
python3 town.py 39.74 -104.99                                    # Denver, 2020 with 42.1 hot days
```

Each run writes `bars.png`. The numbers of your own town are in every map program, north and east are positive, south and west are negative. `ValueError: 1 old stations near here, need 3` means that the list has too few stations around the place with data from 1925 until now. NOAA adds to its files, and this year has no bar before it has 330 days. The folder `results` keeps the files as they were on the day of the first run. For the files of today, give a new folder, for example `--store results_2027`.

**Towns that work.** The list has three or more old stations around most towns in the United States, for example Atlanta, Boston, Chicago, Dallas, New York, Phoenix, and Seattle, and around some in Europe, for example Berlin, Munich, Stockholm, and Zurich. Most places in other parts of the world have fewer, and so do Vienna, Prague, and Madrid. A later year in `nearby` finds more. With 1950 in place of 1925, Prague has five stations and Madrid has four, and Vienna still has only two.

With workers, and with the files of this folder in place of the web.

```sh
python3 town.py 41.71 -86.32 --port 9123 --source file://$PWD/stations/ --store try_1

vine_worker localhost 9123 --cores 1                             # in a second terminal
```

To see what a lost worker does, start the program with a new store, for example `--store try_2`, and give it a worker that is killed after three seconds, and then another one.

```sh
timeout -s KILL 3 vine_worker localhost 9123 --cores 1           # in the second terminal, and it says "Killed"
vine_worker localhost 9123 --cores 1                             # the next one, which ends the run
```

In our run 17 tasks were done when the first worker was killed, and one count was started again. The picture is the one in `expected.png`. `cmp bars.png expected.png` says nothing when it is the same to the last byte, and another version of Pillow may draw it with other bytes. When no worker was killed in time, use two seconds in place of three. The worker waits 15 minutes for more work, and Control C ends it.

**On a cluster.** Change the Executor in `town.py` to `vg.Executor(port=(9000, 9100), name="hot-days-ana", store=args.store)`, with your own name in place of `ana`. Then start `vine_factory -T slurm -M hot-days-ana` with the numbers for your cluster, as in [lesson 11](../lesson-11), with Pillow in the environment of the workers. We ran the program on one machine, and these lines are those of lesson 11. The downloads run on the workers. When these machines cannot reach the web, put the files on the shared disk and give the folder with `--source file:///shared/stations/`. The slash at the end belongs to it.

## Your project

Take a loop of your own work that runs longer than ten minutes. When it goes over the files of a folder, begin with `your_loop.py`. Put what is inside of your loop into `one_file`, and give it your folder.

```sh
python3 your_loop.py stations                                    # the size of each file, with a worker as above
```

800 files with 3.5 minutes each are 47 hours in a loop, and about 6 hours on eight cores. The numbers are arithmetic, and [lesson 18](../lesson-18) has what comes on top.

| Step | Done when | Lesson |
|---|---|---|
| 1. Draw the graph, from the end to the start | Every arrow is a result that the next task needs | [2](../lesson-02) |
| 2. Cut the loop into functions | One function, called by hand, gives what the loop gave | [7](../lesson-07) |
| 3. Run a small part with `local=True` | The result is that of the loop | [3](../lesson-03) |
| 4. Break one input on purpose | The error names the right task, and the other results are there | [6](../lesson-06) |
| 5. Run it on one worker with all your cores, `vine_worker localhost 9123` | It is faster than the loop | [9](../lesson-09) |
| 6. Run it on the cluster | It ends sooner than with one worker | [11](../lesson-11) |
| 7. Give the Executor a `store=` and each long task `cache=True`, stop the program, and start it again | The last line has a hit for each finished task | [12](../lesson-12) |
| 8. Plot the run | You can say what the longest gap is | [13](../lesson-13) |
| 9. Give the folder to somebody | It runs there with one command | [20](../lesson-20) |

When step 5 is slower than the loop, the tasks are too short, and [lesson 18](../lesson-18) has the reason and the repair.

## Exercise

`exercise/two_towns.py` has the places of two towns. Import `town` from `town.py`, make one task for each place, and run both in one program. You are done when it prints two years and there are two pictures. Put in towns that you know.

```sh
python3 exercise/two_towns.py                                    # from the folder lesson-21
```

It runs with `local=True`. With workers it also needs `library_files={"town.py": "town.py"}` and `library_modules=["town"]` in the Executor, because the functions come from an imported file, as in [lesson 20](../lesson-20).

<details><summary>First hint</summary>

`town(41.71, -86.32)` makes a whole graph and returns its last task. `ex.run()` takes a list of tasks.

</details>

<details><summary>Second hint</summary>

Each task has a `bars.png` of its own. `task.file("bars.png").save("denver.png")` writes it into your folder, inside of the `with` block.

</details>

One answer is `exercise/solution.py`.

## The calls of this class, each with its lesson

| Call | What it does | Lesson |
|---|---|---|
| `vg.Function(func, ...)`, `ex.run(tasks)`, `task.result()` | A task from a function, the run, and the value | [3](../lesson-03) |
| `vg.Executor(local=True)` | Runs here, one task after the other | [3](../lesson-03) |
| `vg.Command("...", name=value)`, `set(outputs=[...])` | A task from a command, and the files that it writes | [5](../lesson-05) |
| `vg.File(path)`, `task.file(name)`, `.save(path)` | A file of yours, a file of a task, and a copy of it for you | [5](../lesson-05) |
| `set(name=, retries=, retry_on=, time_limit=)`, `vg.TaskError`, `task.failed()` | What a failure does | [6](../lesson-06) |
| `vg.Expand(builder, ...)` | Tasks that come from a result | [8](../lesson-08) |
| `ex.submit()`, `ex.as_completed()`, `task.cancel()`, `task[item]` | Results as they come, and a part of a result | [8](../lesson-08) |
| `vg.URL(address)` | A file from the web | [8](../lesson-08) |
| `vg.Executor(port=)`, `vine_worker` | Workers | [9](../lesson-09) |
| `library_files=`, `library_modules=` | Your own modules on the workers | [9](../lesson-09) |
| `set(cores=, memory=, gpus=)` | What a task needs | [10](../lesson-10) |
| `vg.Executor(name=)`, `vine_factory` | A cluster | [11](../lesson-11) |
| `store=`, `cache=True`, `resume=` | Results that stay | [12](../lesson-12) |
| `run_info_path=`, `vine_plot_run` | The logs and the plots | [13](../lesson-13) |
| `vg.Shared(name)`, `shared=` | One large object for many tasks | [15](../lesson-15) |
| `params=` | Settings of the scheduler and the release | [16](../lesson-16) |
| `vg.Each(*tasks)` | Results one by one | [18](../lesson-18) |
| `ex.progress()`, `ex.capacity()`, `task.done()` | What is running now, and on how many cores | [19](../lesson-19) |
| `adaptors.from_dask(graph)` | A graph from Dask | [4](../lesson-04) |

The [manual](https://github.com/JinZhou5042/cctools/blob/vine-graph/doc/manuals/taskvine/vine-graph.md) has these calls with their arguments, and some that the class left out, for example `task.attr(name)`, `output_dir=`, and `ssl=`.

The data come from [GHCN-Daily](https://www.ncei.noaa.gov/pub/data/ghcn/daily/) of NOAA.
