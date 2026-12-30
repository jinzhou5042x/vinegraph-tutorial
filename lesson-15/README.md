# Coming from Snakemake or Nextflow

After this video you can turn one rule, or one process, into a task of Vine Graph. The shell line stays.

```python
tasks = [vg.Command("python3 {script} {tile} > count.txt",
                    script=vg.File("count_one.py"), tile=vg.File(path)).set(cache=True)
         for path in sorted(Path("tiles").glob("*.npy"))]
```

**Notebook.** [lesson-15.ipynb](lesson-15.ipynb) has the rules, the same rules as tasks, and a graph with a command and a function. Before it, [Run a Command on Every File](../lesson-04). The installation is in
[Run a Python Loop in Parallel](../lesson-01).

## From Snakemake

| In Snakemake | In Vine Graph | Good to know |
|---|---|---|
| `shell: "tool {input} > {output}"` | `vg.Command("tool {x} > y.txt", x=...)` | You choose the names in braces |
| `input: "tiles/{tile}.npy"` | `tile=vg.File(path)` | A script that the command starts is an input too |
| `output: "counts/{tile}.txt"` | `task.file("count.txt")` | Each task has a folder of its own, so all of them can use one name |
| The wildcard `{tile}` | A loop over the files | |
| `expand(...)` as an input | A list of `task.file(name)` | The list is written into the command with spaces between |
| `rule all` | `ex.run(task)`, or a list of tasks | It runs what these tasks need |
| The files in your folder | `task.file(name).save(path)` | Without it, a file stays on the workers |
| `script:`, `run:` | `vg.Function(f, ...)` | It can read files, and results of other functions |
| `threads: 4`, `resources: mem_mb=8000` | `.set(cores=4, memory=8000)` | |
| `retries: 3` | `.set(retries=3)` | |
| `checkpoint` | `vg.Expand(builder, task)` | See [Tasks That Make Tasks](../lesson-18) |
| It runs what is out of date | `.set(cache=True)` and `store="results"` | Both look at the inputs, the arguments, and the code |
| `temp("x.txt")` | Nothing to write | A file that no task needs any more is deleted |
| `--cores 8` | `vg.Executor()` | At most 8 cores of this computer |
| `--executor ...` | `vine_factory` | See [Many Machines](../lesson-07) |

## From Nextflow

| In Nextflow | In Vine Graph | Good to know |
|---|---|---|
| `process COUNT { ... }` | A function of yours that returns a `vg.Command` | |
| `channel.fromPath("tiles/*")` | `Path("tiles").glob("*")` | A channel is a list here |
| `input: path tile` | `tile=vg.File(path)`, or `tile=other.file("x.txt")` | |
| `input: val limit` | `limit=8` | The value is written into the command |
| `output: path "count.txt"` | `task.file("count.txt")` | |
| `stdout` | `task.result()` | |
| `publishDir` | `task.file(name).save(path)` | |
| `collect()` | A list as one argument | |
| `cpus 4`, `memory "8 GB"` | `.set(cores=4, memory=8000)` | |
| `errorStrategy "retry"`, `maxRetries 3` | `.set(retries=3)` | |
| `-resume` | `.set(cache=True)` and `store="results"` | Both know a file by its path, size, and time |
| `executor "sge"` | `vine_factory -T uge` | Nextflow submits a job for each task. A worker of Vine Graph takes many tasks |

## What is at home there

- Snakemake has the dry run, an environment for each rule, and reports.
- Nextflow has a container for each process, and nf-core has many finished pipelines.

You can run such a pipeline as one command of a graph, and a command can start a container that your cluster has.

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| `can't open file 'count_one.py'` | The script is in the command by its name | `{script}` with `script=vg.File("count_one.py")` |
| `a placeholder of a command line is a name in braces` | The braces belong to `awk` | Double them, `awk '{{print $1}}'` |
| The files aren't in your folder | Nobody saved them | `task.file(name).save(path)` inside the `with` block |

## The numbers

Both ran once on 2026-12-29 with the same script. Snakemake 9.27.2 ran 17 jobs, and 2 after `touch tiles/07.npy`. Vine Graph ran 17 tasks, and 2 after it. Nextflow didn't run here, and its table follows the documentation.

## Sources

- Snakemake, [rules](https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html), [the command line](https://snakemake.readthedocs.io/en/stable/executing/cli.html)
- Nextflow, [processes](https://docs.seqera.io/nextflow/process), [caching](https://docs.seqera.io/nextflow/cache-and-resume), [SGE](https://docs.seqera.io/nextflow/reference/executor/sge)
