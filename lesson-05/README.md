# Lesson 5. Many tasks, files, and commands

After this lesson you can turn a shell loop over a folder of files into a Vine Graph program, with your own tools and your own files.

Before it, [Vine Graph as a One Stop Solution](../lesson-04). Next, [When a Task Fails](../lesson-06).

**Files.** This folder has everything of this page. The programs ran on 2026-12-29 with Python 3.14.

## The files

| File | What it is |
|---|---|
| `hubble.jpg` | The picture, 1 MB |
| `cut.py` | Cuts the picture into 16 tiles, one file for each |
| `find.py` | Prints one row for each object in a tile, with the tile, x, y, and the light |
| `loop.sh`, `background.sh` | The loop, one tile after another and all at once |
| `first_try.py`, `one_file.py` | The first command, without its files and with them |
| `catalog.py` | The whole program |
| `exercise/` | The loop of the exercise, a file to start from, and our version |

Put them into a new folder. They need `numpy`, `scipy`, and `pillow` besides Vine Graph, as in lesson 3.

```sh
python3 cut.py hubble.jpg
sh loop.sh
python3 catalog.py
```

The loop prints the three brightest objects.

```
14,455,351,100037
01,288,336,60217
12,95,143,57647
```

`catalog.py` leaves two files in the folder `kept`, the table `catalog.csv` with 5015 rows and the picture `brightest.png`. It runs one task after another, and
that takes about 40 seconds.

## With workers

Write `port=9123` in place of `local=True` in `catalog.py`, and start a worker in a second terminal.

```sh
vine_worker localhost 9123 --cores 8
```

A file that a task wrote stays on its worker. When a task on another worker reads it, it goes there directly, and files up to 64 KiB come from the copies in the
memory of your program. `workers.py` counts this for the tables of the lesson, repeated until each has about 9 MB. With workers, Vine Graph deletes a file once no task needs it anymore. So save the catalog right after the first `ex.run()`, as the program does.

## Ways to connect

| You have | You write |
|---|---|
| A file on your disk | `tile=vg.File("tiles/00.npy")` for `{tile}` in the command |
| A file that a task writes | `find_task.file("objects.csv")` |
| The files of many tasks | A list of them, and the command gets all paths |
| Printed text, up to 1 MiB | The task itself, `sort_task`, as an argument of the next one. The rest is cut off without a message, so send more than that into a file |
| Braces that belong to the command | Write them twice, `awk '{{print $2}}'` |
| A file to keep | `catalog_file = catalog_task.file("catalog.csv")` before the run, and `catalog_file.save("kept/catalog.csv")` after it |
| A file to keep from each task | Run these tasks, `save()` each file, then run the task that reads them, as below |
| Two lists that belong together, such as the forward and the backward reads | `for name, forward, backward in zip(names, forwards, backwards)` in the list of tasks |
| A Python function that writes a table | `table.to_csv("animals.csv")` in the function, and `animal_task.file("animals.csv")` |
| A Python function that reads a folder | `vg.Function(read_animal, vg.File("animals/A17"))`. The function gets the path of the folder. It writes its own files beside it, never into it |
| A folder that belongs together, such as a genome with its index | The folder, `bwa mem {genome}/hg38.fa {reads}` with `genome=vg.File("genome")` |
| A next tool that reads the sample from the file name | `samtools sort -o {out} {sample}` with `out=f"{path.stem}.bam"`, then `.file(f"{path.stem}.bam")` |
| A tool with four threads and 6 GB of memory | `.set(cores=4, memory=6000)` behind the command |
| A name that you know in the bar and the errors | `.set(name=path.stem)` |
| Papers as text | `pdftotext {paper} paper.txt` for each, then `cat {parts} > all.txt` |

Save the files of each task before the task that reads them runs. With workers they are deleted afterwards, and `save()` then runs their tasks once more.

```python
parts = [sort_task.file("one.bam") for sort_task in sort_tasks]
with vg.Executor(local=True) as ex:
    ex.run(sort_tasks)
    for path, part in zip(paths, parts):
        part.save(f"kept/{path.stem}.bam")
    ex.run(merge_task)
```

## When some files are broken

Give `ex.run()` the list of all find tasks. It waits until each of them has finished or failed, and then it raises a `vg.TaskError`. So you can go on with the good ones. [Lesson 6](../lesson-06) explains these lines.

```python
with vg.Executor(local=True) as ex:
    try:
        ex.run(find_tasks)
    except vg.TaskError as error:
        print(error)
    good_tasks = [task for task in find_tasks if not task.failed()]
    parts = [task.file("objects.csv") for task in good_tasks]
    catalog_task = vg.Command("cat {files} > catalog.csv", files=parts)
    catalog_file = catalog_task.file("catalog.csv")
    ex.run(catalog_task)
    catalog_file.save("kept/catalog.csv")
```

Write `.set(outputs=["objects.csv"])` behind each of the `find_tasks`, because here their files are asked for after the run.

## The errors in the video

| You wrote | You see | Write this |
|---|---|---|
| `vg.Command("python3 find.py tiles/00.npy")` | `python3: can't open file '.../find.py': [Errno 2] No such file or directory` | `{script}` and `{tile}` in the command, with a `vg.File` for each |
| Nothing wrong, and `tiles/07.npy` is empty | `task Task(8, python3) failed:` and, as the last line, `EOFError: No data left in file` | Make the file again with `cut.py`, and start the program again. Task 8 is tile 7, because tasks count from one |
| `sort -k3nr stations/airport.txt \| head -n 1 > top.txt` in a command | An empty line and no error. In a pipe the shell reports the last program, and `head` ended well | `{days}` in the command and `days=vg.File(path)` |
| `.file()` for the first time after `ex.run()` | `ValueError: the file 'all.txt' of Task(5, cat) was asked for after the task was submitted, so it was not kept` | Ask for the file where you make the task, and call `save()` on it later |
| `tops=top_tasks` in the last command | An empty line and no error, because the twelve tasks print nothing | `tops=top_files` |
| `vg.Command("tool {in}", in=vg.File(path))` | `SyntaxError: invalid syntax`, because `in` is a word of Python | Another word, such as `{sample}` |
| `--out clean/a.csv` in a command | `No such file or directory`, because the directory of the task has no folder `clean` | `--out a.csv` and `.file("a.csv")` |
| `{find.py}` in a command | `ValueError: a placeholder of a command line is a name in braces such as {name}, not {find.py}` | One plain word, such as `{script}` |

## Exercise

`exercise/loop.sh` goes through twelve weather stations and prints the warmest day of all. `make_stations.py` writes the stations, and their numbers are made
up. Turn the loop into a graph. `start.py` has three gaps.

```sh
cd exercise
python3 make_stations.py
sh loop.sh
```

<details><summary>Hint 1</summary>

The command in the loop reads one file. That is the place for a name in braces, and `vg.File` fills it.

</details>

<details><summary>Hint 2</summary>

All twelve tasks can write a file with the same name. `top_task.file("top.txt")` asks one of them for it. The list of these files fills a single gap of the last command, as with `cat` in the video.

</details>

<details><summary>Answer</summary>

It is in `solution.py`, and it prints `campus 2025-07-26 36.1`, the same line as the loop.

</details>

## The same step in other systems

- Snakemake joins rules by the names of their files, and `{k}` stands for a part of the name.
  https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html
- A Parsl app gets `outputs=[File(path)]`, and the next one gets `outputs[0]`. https://parsl.readthedocs.io/en/stable/1-parsl-introduction.html
- In Dask a function can run a program with `subprocess`. https://examples.dask.org/applications/embarrassingly-parallel.html
- Ray keeps what a remote function returns in the object store, the memory of the machine. https://docs.ray.io/en/latest/ray-core/objects.html

## Credit

Picture NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0. The credit stays visible in the video and in
its description.
