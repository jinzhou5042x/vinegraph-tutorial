# Lesson 9. The same program on workers

After this lesson you can take your own program to a worker and give the worker what it lacks.

Before it, [Graphs That Grow](../lesson-08). Next, [What a Task Needs](../lesson-10). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has the programs and the data of this lesson.

## Start a worker

Open a second terminal, activate the same environment there, and leave the worker running for all programs of this page.

```sh
vine_worker localhost 9123              # all cores of this machine
vine_worker localhost 9123 --cores 4    # four of them
```

On another machine, type the name of the first machine in place of `localhost`. The environment there needs the same Python, `numpy`, `scipy`, and Vine Graph. Workers call your program on port 9123 and on a second port that Vine Graph picks, so behind a firewall open two ports and write `port=(9123, 9124)`. The worker needs `curl`. Control C stops it, and it stops by itself after 15 minutes without a program.

Anybody who reaches the port can start a worker for your program. Use a machine that you share with people you trust.

## The programs

They need `numpy`, `scipy`, and `pillow`. In the video you type into `my_count.py`, a copy of the starter file, `cp count_start.py my_count.py`, and into a new file `sky.py`. The folder `solutions` has both as they are at the end, `sky.py` and `count_sky.py`. When you did not type along, or when you changed a number in your `sky.py`, copy them first.

```sh
cp solutions/*.py .
```

Then run them in this order in this folder, with a worker in the second terminal.

```sh
python3 count_start.py     # 5015 objects, the program of lesson 3
python3 count_sky.py       # 5015 objects, with the function in sky.py
python3 count_pool.py      # 5015 objects, a Pool with 8 processes and no worker
python3 tell.py            # 0 in seen, 16 in counts
python3 sure.py            # 330 plus or minus 0.0
python3 sure_seeds.py      # 334 plus or minus 3.1
```

**A worker comes and a worker goes.** First stop the worker that you have, with control C, and activate the environment in a third terminal. Start `count_sky.py`, then `vine_worker localhost 9123 --cores 1` in the second terminal, and after five seconds the same command in the third one. After ten more seconds press control C in the second terminal. The program prints `5015 objects` after about 30 seconds, and the count that was in the middle ran again on the other worker. Control C stops the third terminal afterwards.

## What your function uses

| It uses | On the worker | You write |
|---|---|---|
| A package, such as scipy | There, after you install it in the environment of the worker | Nothing |
| A module of yours, `sky.py` | Missing | `library_files={"sky.py": "sky.py"}` and `library_modules=["sky"]` |
| Several modules in a folder, `tools/` | Missing | `library_files={"tools": "tools"}` and `library_modules=["tools"]` |
| A file, by its name | Missing | `vg.File(path)` as an argument, see [Many Tasks, Files, and Commands](../lesson-05) |
| A large object that all tasks read | One copy on each worker. The worker keeps it in memory from the second task on, up to a 32nd of the machine's memory and at most 1 GB, and a larger one is loaded again by each task | `shared={"model": model}` on the Executor, and `vg.Shared("model")` as the argument, so that the worker loads it once |
| A number or a small list of your program | A copy for each task | Nothing |
| A random generator of your program, `rng` | A copy for each task, and all of them start at the same place | A seed as an argument, `vg.Function(count_again, tile, k)` |
| `np.random.normal()` or `random.random()` | Other numbers in each task and in each run | A seed as an argument, when you want the same numbers tomorrow |
| `print()`, a list that it fills | They stay there | `return` what you want to see |

**`library_files` or `library_modules`?** The first one sends the file, and with it alone the program runs. The second one lets the worker import the module once, before the first task. Otherwise each task imports it again, with everything that the module imports. For the 16 counts it was 48 and 36 seconds on one core. A package works there too, `library_modules=["scipy.ndimage"]`.

**Notebooks.** A function in a cell travels with its task. For a module beside the notebook you need the two settings as in a program.

## Errors

| You see | The worker lacks | You do this |
|---|---|---|
| Nothing at all, and every task has the same random numbers | A generator of its own for each task | Make the generator in the function, from a seed that is an argument |
| Nothing at all, and `print()` shows nothing or a list stays empty | The way back | `return` it |
| `No module named 'sky'`, then `The module 'sky' is a local file of this program` | A module of yours | Copy `library_files` and `library_modules` from the message |
| `No module named 'scipy'` | A package | Install it in the environment where the worker runs, and start the worker again |
| `No such file or directory` for a file that you have | The file | `vg.File(path)` as an argument |
| `vine_worker: command not found` | The environment | `conda activate` in that terminal |
| `library ... failed to start on workers too many times and was removed` | Your Python. The worker found another one first in its `PATH` | Start it from the environment of the program, and look at `which python` there |
| `this Worker's environment does not match the Manager's: python 3.12 on this Worker but 3.14 on the Manager` | The same version of Python | Install the same version on both machines |
| `couldn't connect to 127.0.0.1:9123: Connection refused` in the terminal of the worker | Your program, which has not started or has ended | Nothing, the worker calls again |

## Exercise

`exercise/start.py` asks how sure the 52.3 hot days of 1934 are, the number of lesson 7. It draws six stations out of the six, where one may come twice, takes the average, and does that twenty times. The spread of the averages is the answer. Start a worker, then the program.

```sh
cd exercise
python3 start.py           # stops with "No module named 'weather'"
```

It has three things to repair. Two have a message. After them the program ends, and its answer is too good to be true.

<details><summary>Hint 1, the first message</summary>

Its last lines have both settings for the Executor.

</details>

<details><summary>Hint 2, the second message</summary>

The worker cannot see the folder `daily`. The path is an argument of the task, so make it a `vg.File`.

</details>

<details><summary>Hint 3, plus or minus 0.0</summary>

Twenty draws gave the same average. Each task has a copy of `rng`, and all copies start at the same place. Give `draw` a second argument and make the generator from it.

</details>

<details><summary>Answer</summary>

It is in `solution.py`, and it prints `52.4 hot days, plus or minus 1.2`. With one generator for all tasks it was `51.0 hot days, plus or minus 0.0`. The next hottest year, 1936, had 42.2 hot days in five of the same stations, so 1934 stays the hottest.

</details>

## The same step in other systems

We ran the 16 counts with `count_objects` in `sky.py` on a worker that could not see the folder of the program.

| System | The module gets there by | Without that line |
|---|---|---|
| Dask | `client.upload_file("sky.py")` | `No module named 'sky'`, and a hint that the environments differ |
| Ray | `ray.init(runtime_env={"working_dir": "."})` | `No module named 'sky'`, and the list of folders where Ray looked |
| Parsl | A folder that all machines share and that is in the `PYTHONPATH` of its workers, `worker_init="export PYTHONPATH=/path/to/folder"`, or a module that is installed there | `No module named 'sky'` |
| Snakemake | A folder that all machines share, which is its default | We did not run it without the folder |
| Vine Graph | `library_files={"sky.py": "sky.py"}` | `No module named 'sky'`, and the line to write |

On a cluster with a shared folder, `export PYTHONPATH=/path/to/folder` in the terminal before `vine_worker` also gives a worker of Vine Graph your modules.

One generator of the program in eight tasks gave this, with two processes each. A `Pool` and Ray keep a copy in each process, and in Dask and Vine Graph each task gets its own copy.

| System | Different counts of 8 |
|---|---|
| `multiprocessing.Pool` | 4 |
| Dask | 1 |
| Ray | 4 |
| Vine Graph | 1 |

With a seed for each task, each one measures for itself in all of them. Two of our eight then happened to count the same, 337.

When one of two processes is killed with `kill -9`, a `Pool` waits, and we stopped it after 90 seconds. A `ProcessPoolExecutor` ends with a `BrokenProcessPool` error, and 6 of the 16 counts were done. With one of two workers of Vine Graph killed in the same way, one count ran again. [Vine Graph as a One Stop Solution](../lesson-04) has the lost worker in Dask, Ray, and Parsl.

- Python, https://docs.python.org/3/library/multiprocessing.html
- Dask, https://distributed.dask.org/en/latest/api.html
- Ray, https://docs.ray.io/en/latest/ray-core/handling-dependencies.html
- Parsl, https://parsl.readthedocs.io/en/stable/userguide/apps/python.html
- Snakemake, https://snakemake.readthedocs.io/en/stable/executing/cli.html

## Credit

Picture NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, CC BY 4.0. Weather data from the National Centers for Environmental Information of NOAA, Global Historical Climatology Network daily, public domain.
