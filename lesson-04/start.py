"""Count the words of the texts that names.txt lists. Fill in the three gaps, and the program prints 6 words."""

from pathlib import Path

import ndcctools.vine_graph as vg

for name, text in {"names.txt": "a.txt b.txt c.txt", "a.txt": "one two three", "b.txt": "four five", "c.txt": "six"}.items():
    if not Path(name).exists():
        Path(name).write_text(text + "\n")


def read_names(path):
    return Path(path).read_text().split()


def per_text(names):
    # Gap 1. Return a list with one shell command for each name. The command is wc -w < and the file.
    return []


def add(words):
    return sum(map(int, words))


names_task = vg.Function(read_names, vg.File("names.txt"))
words_task = None  # Gap 2. Call per_text as soon as names_task is done.
total_task = vg.Function(add, words_task)

# Gap 3. The second run should only add. Two tasks and the executor need one word more.
with vg.Executor(local=True) as ex:
    print(ex.run(total_task).result(), "words")
