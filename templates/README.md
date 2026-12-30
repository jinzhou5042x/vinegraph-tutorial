# Programs to copy

Copy the one that has the shape of your work, and put in your own function and your own files. Each one runs as it is.

| Your work | Take |
|---|---|
| One function, many files | [my_loop.py](my_loop.py) |
| One function, many files, more machines | the folder [more-machines](more-machines), with a port and your function in a file of its own |
| One command, many files | [my_commands.py](my_commands.py) |
| One function, many settings | [my_sweep.py](my_sweep.py) |
| Several steps for each file | [Steps in a row](#steps-in-a-row) |
| One command, many settings | [A command with options](#a-command-with-options) |
| One large file | [A file in parts](#a-file-in-parts) |
| Rounds, where each one needs the round before | [Rounds](#rounds) |

All others start one worker on your computer, with at most 8 cores. More machines are in [Your Program on More Machines](../lesson-02).

## Steps in a row

The second function gets the task of the first one, and the last task gets the whole list. Files run side by side, and each file goes through its steps as soon as it can.

```python
from pathlib import Path

import ndcctools.vine_graph as vg


def clean(path):
    return [line for line in open(path) if line.strip()]


def count(lines):
    return len(lines)


tasks = []
for path in sorted(Path("my_files").glob("*")):
    clean_task = vg.Function(clean, vg.File(path)).set(cache=True)
    tasks.append(vg.Function(count, clean_task).set(cache=True))
total_task = vg.Function(sum, tasks)

with vg.Executor(store="my_results") as ex:
    print(ex.run(total_task).result())
```

## A command with options

A name in braces can be a number or a text too. Each task writes into a folder of its own, so the output has the same name everywhere.

```python
from pathlib import Path

import ndcctools.vine_graph as vg

Path("results").mkdir(exist_ok=True)
numbers = [1, 2, 3]
tasks = [vg.Command("head -n {lines} {data} > out.txt", lines=lines, data=vg.File("data.csv")).set(cache=True) for lines in numbers]
files = [task.file("out.txt") for task in tasks]

with vg.Executor(store="my_results") as ex:
    ex.run(tasks)
    for lines, file in zip(numbers, files):
        file.save(f"results/{lines}.txt")
```

## A file in parts

Each task reads its own part of the file, from the first line that begins there. The file goes to the worker once.

```python
import os

import ndcctools.vine_graph as vg

PARTS = 16


def lines_of(path, part):
    size = os.path.getsize(path)
    start, end = size * part // PARTS, size * (part + 1) // PARTS
    with open(path, "rb") as file:
        if start:
            file.seek(start - 1)
            file.readline()  # this line belongs to the part before
        while file.tell() < end:
            yield file.readline().decode()


def count(path, part):
    return sum(1 for line in lines_of(path, part))


data = vg.File("data.csv")
total_task = vg.Function(sum, [vg.Function(count, data, part) for part in range(PARTS)])

with vg.Executor() as ex:
    print(ex.run(total_task).result(), "lines")
```

## Rounds

A round that needs the one before gets its task as an argument. Different seeds run side by side. When a round takes less than a second, put many of them into one function.

```python
import random

import ndcctools.vine_graph as vg


def start(seed):
    return seed, 0.0


def step(state):
    seed, place = state
    return seed + 1000, place + random.Random(seed).gauss(0, 1)


ends = []
for seed in range(4):
    task = vg.Function(start, seed)
    for _ in range(5):
        task = vg.Function(step, task)
    ends.append(task)

with vg.Executor(resume="unfinished") as ex:
    ex.run(ends)
    for task in ends:
        print(task.result())
```
