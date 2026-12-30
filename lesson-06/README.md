# Run a Command on Every File

After this video you use tools that are not Python. You run them on every file, get their files back, and give these to a Python function.

```python
tasks = [vg.Command("python3 {tool} {tile} > table.csv", tool=vg.File("find.py"), tile=vg.File(path)).set(cache=True)
         for path in paths]
tables = [task.file("table.csv") for task in tasks]
with vg.Executor(store="results") as ex:
    ex.run(tasks)
    for path, table in zip(paths, tables):
        table.save(f"tables/{path.stem}.csv")
```

The loop in the shell took 41 seconds, the first start with Vine Graph 5.6 seconds, and the second start 0.3 seconds, each run once on the same machine with 8 cores.

**Notebook.** [lesson-06.ipynb](lesson-06.ipynb) has every program of the video with its output. Before it, [Change One Line, Run One Task](../lesson-05). Next, [What a Task Needs](../lesson-07). The installation is in [Run a Python Loop in Parallel](../lesson-01).

## Your own command

Copy [my_commands.py](../templates/my_commands.py) into your folder. It has three places for you, the folder with your files, the command, and what else the command reads, such as a script. The command reads `{file}` and writes `result.txt`. For a script of yours write `{tool}` into the command and `files = {"tool": vg.File("find.py")}`.

| Tool | The command |
|---|---|
| An R script | `Rscript {script} {data} result.csv` |
| [samtools](https://www.htslib.org/doc/samtools-sort.html) with four threads | `samtools sort -@ 4 -o out.bam {sample}` with `.set(cores=4)` |
| [ffmpeg](https://ffmpeg.org/ffmpeg.html) | `ffmpeg -i {movie} small.mp4`, and `task.file("small.mp4")` |
| A program that you compiled | `./{program} {input} > result.txt` with `program=vg.File("simulate")` |
| A shell script | `bash {script} {data}` |

We have not run the commands for R, samtools, and ffmpeg here. They follow the documentation of the tools.

## Ways to connect

| You have | You write |
|---|---|
| A file on your disk | `tile=vg.File(path)` for `{tile}` in the command |
| A file that a task writes | `task.file("table.csv")`, before the run |
| The files of many tasks | A list of them, and the command gets all names |
| A folder that belongs together, such as a genome with its index | The folder, `bwa mem {genome}/hg38.fa {reads}` with `genome=vg.File("genome")` |
| One command for the files of many tasks | `vg.Command("sort {tables} > all.csv", tables=[...])`, and the command gets all names in a row |
| Braces that belong to the command | Write them twice, `awk '{{print $2}}'` |
| A Python function for the next step | `vg.Function(read_table, task.file("table.csv"))`. The function gets a path |
| A tool that is slow or hangs | `.set(time_limit=600)`, in seconds |

## Mistakes

| You wrote | You see | Write this |
|---|---|---|
| `vg.Command("python3 find.py {tile}", ...)` | `can't open file '.../find.py': [Errno 2] No such file or directory` | `{tool}` in the command, and `tool=vg.File("find.py")` |
| `task.file("table.csv")` for the first time after the run | `ValueError: the file 'table.csv' of Task(1, python3) was asked for after the task was submitted, so it was not kept` | Ask for the file where you make the task, and call `save()` on it later |
| `in=vg.File(path)` | `SyntaxError: invalid syntax`, because `in` is a word of Python | Another word, such as `sample` |
| `--out clean/a.csv` in the command | `No such file or directory`, because the folder of the task has no folder `clean` | `--out a.csv` and `.file("a.csv")` |
| `{find.py}` in the command | `ValueError: a placeholder of a command line is a name in braces such as {name}, not {find.py}` | One plain word, such as `{tool}` |
| `sort {data} \| head -n 1`, and `sort` fails | No error, because the shell reports the last program of a pipe | Two tasks, or a file between the two programs |
| The tool was compiled again, and it stands in the command by its path | The old results, and nobody tells you | Give it as a `vg.File`, as in the table above |
