"""A task that rolls a dice, and a store that keeps the first number. python3 dice.py"""
import random

import ndcctools.vine_graph as vg


def roll():
    return random.randint(1, 6)


roll_task = vg.Function(roll).set(cache=True)

with vg.Executor(local=True, store="store") as ex:
    print("rolled", ex.run(roll_task).result())
