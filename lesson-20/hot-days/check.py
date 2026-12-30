"""Run the graph with three stations and compare the answer. python3 check.py"""

from pathlib import Path

import ndcctools.vine_graph as vg

from hot_days import hottest_year

SMALL = Path(__file__).with_name("small")

with vg.Executor(local=True) as ex:
    answer = ex.run(hottest_year(SMALL)).result()

print("OK" if answer == "2025 with 16.7 hot days" else f"wrong, {answer}")
