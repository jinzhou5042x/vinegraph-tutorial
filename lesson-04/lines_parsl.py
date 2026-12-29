"""The Parsl lines of lesson 4, run once so that the page shows code that works. Needs parsl."""

import os

import parsl
from parsl import File, bash_app, python_app
from parsl.config import Config
from parsl.executors import ThreadPoolExecutor


@python_app
def total():
    return 5015


@bash_app
def note(n, outputs=()):
    return f"echo {n} objects > {outputs[0]}"


with parsl.load(Config(executors=[ThreadPoolExecutor(max_threads=1)])):
    total_future = total()
    note_future = note(total_future, outputs=[File(os.path.abspath("note.txt"))])
    print(open(note_future.outputs[0].result()).read(), end="")
