# Lesson 10. What a task needs

After this lesson you can say how many cores, how much memory, and which software a task needs, and find the task that takes too much.

Before it, [The Same Program on Workers](../lesson-09). Next, [On a Cluster](../lesson-11). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Files.** This folder has the programs and the data of this lesson.

## Start a worker

Stop a worker that still runs, with control C. Then start this one in the second terminal, where the same environment is active, and leave it running for the programs below.

```sh
vine_worker localhost 9123 --cores 8 --memory 8000
```

It offers 8 cores and 8,000 MB, also on a machine that has fewer cores or more memory. Without the two options it offers all cores and all the memory of the machine, and on a machine with NVIDIA GPUs all of those too.

## The programs

They need `numpy`, `scipy`, and `pillow`. In the video you type into `my_nights.py`, a copy of the starter file, `cp nights_start.py my_nights.py`. `nights.py` is what you have at the end.

```sh
python3 peak.py            # about 1700 MB for one night
python3 nights.py          # 4015 objects, after about 30 seconds
python3 pack.py            # packed in 2.3 s with 8 cores, and nights.xz is in your folder
```

`nights_start.py` has no settings. It needs a machine with more than 16 GB, because eight nights take 13.3 GB and your system needs some too. On ours with 8 GB it stopped with `its function was killed by signal 9 (Killed)`. A machine with swap may become very slow before that, so on a laptop go straight to `nights.py`. The progress bar shows that the setting works, because it goes to 4, waits, and goes to 8. With 8 GB in the whole machine, start the worker with `--memory 6000`. Then three nights run at the same time, and your system keeps the rest. `nights_2.py` says `memory=2` and ends in the same way. `nights_memory.py` has only the memory and takes about a minute, and `nights_pool.py` is the same graph by hand with a `Pool` of eight processes, for a machine with 16 GB.

The program with the GPUs needs another worker. Stop the first one with control C.

```sh
vine_worker localhost 9123 --cores 4 --gpus 2     # in the second terminal, also without a GPU
python3 gpus.py                                   # GPU 0 and GPU 1, twice each
```

`report_start.py` fails on purpose with a script of Python 2, and `report.py` runs that script in a container. It needs Linux with Apptainer, and any worker.

```sh
apptainer pull python27.sif docker://python:2.7-slim
python3 report.py          # 4015 objects
```

`counts.txt` has the sixteen counts of `nights.py`.

**A small machine on a large one.** We gave the worker 8 GB of a shared server with this command, so the kernel ended a process just as on a machine with 8 GB. It works on Linux with systemd.

```sh
systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p OOMPolicy=continue vine_worker localhost 9123 --cores 8 --memory 8000
```

## What you can ask for

| You want | You write | What it does |
|---|---|---|
| Memory | `.set(memory=1800)` | The task waits until a worker has 1,800 MB that no other task has booked. It is a request, and nobody measures the task while it runs |
| Cores | `.set(cores=8)` | The task waits for eight free cores. numpy and OpenMP get eight threads. A loop in plain Python stays on one core |
| A GPU | `.set(gpus=1)` | The task waits for a free GPU and finds its number in `CUDA_VISIBLE_DEVICES`. PyTorch then sees one GPU, `cuda:0` |
| The same for many tasks | `big = dict(cores=4, memory=6000)`, then `.set(**big)` | |
| The numbers in a command | `$CORES`, `$MEMORY`, `$GPUS` | For example `xz -T $CORES` or `bwa mem -t $CORES` |
| The numbers in a function | `os.environ["CORES"]`, and `MEMORY` when you asked for it | |

- A function without `memory=` books nothing. When some tasks have the number and others do not, the others still take memory, so give it to each step that is large.
- A command without `memory=` books a share of the worker that fits its cores, so with one core of eight it books an eighth of the memory. The same holds for a function with `gpus=`.
- A task without `cores=` gets one core.
- With `local=True` one task runs at a time, and the settings change nothing.

**numpy gets the threads when the worker has loaded it.** `library_modules=["telescope"]` does that here, because `telescope.py` imports numpy. When a function imports numpy by itself and no module of `library_modules` does, numpy takes all cores of the worker, whatever `cores=` says. Then add `library_modules=["numpy"]`.

**The memory of a command.** On Linux, `/usr/bin/time -v` in front of a command prints `Maximum resident set size (kbytes)` at the end. Divide by 1,024 for `memory=`. On a Mac it is `/usr/bin/time -l`, which prints bytes. For example

```sh
/usr/bin/time -v xz -k -c exercise/daily/USW00014848.csv.gz > /dev/null    # about 38,000 kbytes, so 38 MB
```

**How long does a step take?** Write `time` in front of the command, and compare the line `real` of two runs.

**How much is a good number?** Measure the largest input, and add five to ten percent. A number that is too large leaves room empty, and one that is too small starts too many tasks.

## Software

| Your software is in | You do this |
|---|---|
| A module of the cluster | `module load R` in the terminal, then `vine_worker` in the same one |
| A conda environment | `conda activate vinegraph`, then `vine_worker` |
| A container | `vg.Command("apptainer exec {image} ...", image=vg.File("tool.sif"), ...)`, so each worker gets a copy of the image |
| R | `vg.Command("Rscript {script} {data}", script=vg.File("total.R"), data=...)` |

On a Mac, `docker run` takes the place of `apptainer exec`. We tried Apptainer only.

## Errors

| You see | What happened | You do this |
|---|---|---|
| Nothing, and `cores=8` is as slow as one core | The function has no part that uses threads, or its numbers are too small for them | Take the setting out again |
| `its function was killed by signal 9 (Killed)` | The machine had no memory left, and Linux ended the task. Either it has no `memory=`, or the number is too small, such as `memory=2` for two gigabytes | Measure the task with `peak.py`, and write that number in MB |
| `it used more than it requested (memory 500 MB): its command exited with status 137` | The same for a command | The same, with `/usr/bin/time -v` in front of the command, `Maximum resident set size` |
| `memory is in MB and must be a positive integer` | `memory=1.8` or `memory="1800MB"` | `memory=1800` |
| `requests 9000 MB of memory; the largest connected Worker has 8000; it waits for a larger Worker` | No worker offers that much. The program goes on with everything else and waits | Start a larger worker, or ask for less |
| `requests 1 GPUs; the largest connected Worker has 0` | The worker offers no GPU | Start one on a machine with a GPU |
| `Rscript: command not found` | The worker was started without the module | Stop it, `module load R`, and start it again |

A killed task is an error, so the program stops there. When you want the other nights in spite of that, [When a Task Fails](../lesson-06) has the loop for it.

## Exercise

`exercise/start.py` has two kinds of tasks and no settings. `spread` draws 1,500 samples of all days of a weather station, to see how sure its average is. `pack_task` packs all files into one. The worker offers 4,000 MB this time.

```sh
# first stop the old worker with control C, because it offers more
vine_worker localhost 9123 --cores 8 --memory 4000    # in the second terminal
cd exercise
python3 peak.py USW00014848
python3 start.py           # ends with "6 stations at the same time"
```

Write the settings for both steps. You are done when the last line says `3 stations at the same time`, and when packing takes less time than before.

<details><summary>Hint 1, which station</summary>

The task keeps 1,500 numbers for each day of the record. The largest file in `daily` has the longest record.

</details>

<details><summary>Hint 2, the memory</summary>

Divide 4,000 by what you measured. The number behind `memory=` is a little larger than that.

</details>

<details><summary>Hint 3, the threads of xz</summary>

The option is `-T`. Write `$CORES` behind it, and `cores=4` into the `set()` that is there already.

</details>

<details><summary>Answer</summary>

It is in `solution.py`. The longest record needs about 1,100 MB, so `memory=1200` lets three stations run at the same time. The shortest one needs about 800 MB. With `memory=800` five ran at the same time, and five of these stations take more than 4,000 MB. The packed file is `all.csv.xz` in your folder.

</details>

## The same step in other systems

Each row ran on 8 cores and 8 GB, with eight nights and one picture to sharpen. In all five, four nights ran at the same time. Then we asked for four cores and looked how many threads numpy had.

| System | Memory | Cores | Threads of numpy | What gave it four |
|---|---|---|---|---|
| Dask | `resources={"MEMORY": 1800}`, and `--resources "MEMORY=8000 CORES=8"` for the worker | `resources={"CORES": 4}` | 1 | `threadpool_limits(4)` in the function |
| Ray | `.options(memory=1800 * 1024**2)` | `.options(num_cpus=4)` | 1 in a process that was used before, 4 in a new one | `threadpool_limits(4)` in the function, for both |
| Parsl | `mem_per_worker=1.8` of an executor | `cores_per_worker=4` of another executor | 8 | `cpu_affinity="block"` of the executor |
| Snakemake | `resources: mem_mb=1800`, and `--resources mem_mb=8000` | `threads: 4` | 4 | nothing more |
| Vine Graph | `.set(memory=1800)` | `.set(cores=4)` | 4 | `library_modules`, which loads numpy before the task. Without it, 8 |

Ray sets `OMP_NUM_THREADS` for each task. numpy reads it when it is loaded, and here the process had loaded numpy for a night with one core before. Parsl's Work Queue and TaskVine executors, which come from our lab, take the resources of each call.

You may know the numbers from a job script.

| | Slurm | HTCondor | Vine Graph |
|---|---|---|---|
| Cores | `--cpus-per-task=8` | `request_cpus = 8` | `cores=8` |
| Memory in MB | `--mem=1800` | `request_memory = 1800` | `memory=1800` |
| GPUs | `--gres=gpu:1` | `request_gpus = 1` | `gpus=1` |

- Dask, https://distributed.dask.org/en/latest/resources.html
- Ray, https://docs.ray.io/en/latest/ray-core/scheduling/memory-management.html and https://docs.ray.io/en/latest/ray-core/scheduling/resources.html
- Parsl, https://parsl.readthedocs.io/en/latest/stubs/parsl.executors.HighThroughputExecutor.html
- Snakemake, https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html
- Slurm, https://slurm.schedmd.com/sbatch.html
- HTCondor, https://htcondor.readthedocs.io/en/latest/man-pages/htcondor-jdl.html
- NVIDIA, https://docs.nvidia.com/deploy/topics/topic_5_2_1.html
- Apptainer, https://apptainer.org/docs/user/latest/quick_start.html

## The pictures

`blurred.png` is the Hubble picture of lesson 3 with a blur that we made, and the exposures are that picture with random noise, so nobody has to download 200 files. The mirror of the real telescope had the wrong shape until astronauts brought new optics in December 1993, https://science.nasa.gov/mission/hubble/observatory/design/optics/hubbles-mirror-flaw/. `sharpen` is the method of Richardson and Lucy with ten rounds. Of the 5,015 objects in the sharp picture, the blur leaves 2,838, and 4,015 are there after the ten rounds.

## Credit

Picture NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, CC BY 4.0. Weather data from the National Centers for Environmental Information of NOAA, Global Historical Climatology Network daily, public domain.
