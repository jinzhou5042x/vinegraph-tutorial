"""The hottest year for four limits, with the graph of hot_days.py inside. python3 more.py STATIONS"""

import sys

import ndcctools.vine_graph as vg

from hot_days import hottest_year

DEGREES = (28, 30, 32, 34)


def table(answers):
    return "\n".join(f"{hot} degrees, {answer}"
                     for hot, answer in zip(DEGREES, answers))


year_tasks = [hottest_year(sys.argv[1], hot) for hot in DEGREES]
table_task = vg.Function(table, year_tasks)

with vg.Executor(local=True) as ex:
    print(ex.run(table_task).result())
