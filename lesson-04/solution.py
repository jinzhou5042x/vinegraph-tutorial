"""The solution of the second exercise. It prints 6 words. Put a file d.txt into names.txt and start it again."""

from pathlib import Path

import ndcctools.vine_graph as vg

for name, text in {"names.txt": "a.txt b.txt c.txt", "a.txt": "one two three", "b.txt": "four five", "c.txt": "six"}.items():
    if not Path(name).exists():
        Path(name).write_text(text + "\n")


def read_names(path):
    return Path(path).read_text().split()


def per_text(names):
    return [vg.Command("wc -w < {text}", text=vg.File(name)) for name in names]


def add(words):
    return sum(map(int, words))


names_task = vg.Function(read_names, vg.File("names.txt")).set(cache=True)
words_task = vg.Expand(per_text, names_task).set(cache=True)
total_task = vg.Function(add, words_task)

with vg.Executor(local=True, store="results") as ex:
    print(ex.run(total_task).result(), "words")
