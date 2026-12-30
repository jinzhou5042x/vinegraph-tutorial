# Lesson 20. Share your graph

After this lesson you can give somebody a folder that runs with one command and starts from the results that you have.

Before it, [Debug a Graph](../lesson-19). Next, [The Whole Program](../lesson-21). Vine Graph itself is installed in [Your First Graph](../lesson-03).

**Notebook.** [lesson-20.ipynb](lesson-20.ipynb) has the folder, the program in it, the shared store, and the exercise. The [first page](../README.md#the-notebooks) says how to open it.

## The folder that you send

| File | What is in it |
|---|---|
| `README.md` | What it is, what one needs, whether it works here, how one runs it, and whose data these are |
| `hot_days.py` | The functions, one function that makes the graph, and the command line |
| `check.py`, `small/` | A run with three small files, and the answer that you know |

## The program in three parts

```python
def hot_days(path, hot):                    # 1. the work, which runs in the tasks
    ...

def hottest_year(folder, hot=32):           # 2. the graph, which another program can import
    ...
    return vg.Function(hottest, station_tasks)

if __name__ == "__main__":                  # 3. the command line, for a person
    parser = argparse.ArgumentParser()
    parser.add_argument("stations")
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    with vg.Executor(port=args.port, local=not args.port) as ex:
        print(ex.run(hottest_year(args.stations)).result())
```

A path, a port, a name of a machine, and a number that others may want to change become arguments. A task cannot be saved in a file, `pickle` ends with `Task(...) cannot be serialized`. So send the function that makes the tasks.

## The graph in another program

`more.py` lies next to `hot_days.py`, so Python finds it. With workers, its Executor has to send them this file.

```python
with vg.Executor(port=9123, library_files={"hot_days.py": "hot_days.py"}, library_modules=["hot_days"]) as ex:
```

## One store for several people

The notebook plays two people with one store. This is what has to be the same for them.

| Has to be the same | May differ |
|---|---|
| The code of the function, and of the functions that it calls | The folder and the name of the program |
| Its arguments | The person who runs it |
| Path, size, and time of each input file | Local or on workers |
| The installation, with Python, Vine Graph, and the packages that the functions import | The options that a task does not see, such as the port |
| The constants of the program that the function reads | The other functions of the program |

- **The data stay in one place.** A copy of the stations has another path, so nothing is found and everything runs again. Send the path of the folder.
- **One installation.** A package such as numpy counts with its path and time, and Python with its whole version text. Two people with an environment of their own can miss each other's results, so use one environment on the shared disk.
- **Functions in a file of their own.** A task whose function comes from a module that the program imports counts this module with its path, size, and time. Two people with two copies of the module share nothing. And a program that imports `hot_days.py` does not find what `python3 hot_days.py` has stored. It computes once, and finds its own results from then on. When several people import a module, let all of them import it from one shared folder.
- **Permissions.** Everybody who reads needs to be allowed to read the folder of the store, and everybody who adds results needs to be allowed to write there. For a group, make an empty folder once with `mkdir -p results && chgrp GROUP results && chmod 2770 results`, and let each person type `umask 002` in the terminal before a run, because the folders inside of the store take their permissions from it. A store that you have already needs `chmod -R g+w results`, too. We looked at the permissions that come out of this, and we ran it with one user and two folders. A store that may only be read still gives its results, and a local run says for each new one that it could not be kept.
- **Trust.** Reading a result runs Python's `pickle`, which can run code. Share a store with people whose programs you would run, too.

[Compute It Once](../lesson-12) has more on the store.

## The same in other systems

- [Nextflow](https://docs.seqera.io/nextflow/sharing) runs a pipeline from GitHub with `nextflow run acme/hello`. With [storeDir](https://docs.seqera.io/nextflow/reference/process/directives/store-dir) the files of a process stay in one folder, and a task whose files are there is skipped. Its page says that this directive is deprecated in version 26.10.
- [Snakemake](https://snakemake.readthedocs.io/en/stable/snakefiles/modularization.html) runs a Snakefile from GitHub with `snakemake -s gh:acme/hello@v1`, and it uses the rules of another one with `module` and `use rule`. Its [cache between projects](https://snakemake.readthedocs.io/en/stable/executing/caching.html) is a folder in `SNAKEMAKE_OUTPUT_CACHE`. One starts Snakemake with `--cache`, and it takes the rules named there or marked with `cache: True`. Its page calls it experimental.
- [Snakemake](https://snakemake.readthedocs.io/en/stable/snakefiles/deployment.html) also packs a project into one file with `snakemake --archive my-workflow.tar.gz`.

The data come from [GHCN-Daily](https://www.ncei.noaa.gov/pub/data/ghcn/daily/) of NOAA.
