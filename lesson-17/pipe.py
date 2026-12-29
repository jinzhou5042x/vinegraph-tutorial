import numpy as np

import ndcctools.vine_graph as vg


def begin(number):
    """One of eight strips around a cold metal pipe, and the first one is hot."""
    return np.full((256, 256), 100.0 if number == 0 else 0.0)


def step(left, mine, right):
    """Let the heat flow for a moment, with the edges of both neighbors."""
    wide = np.hstack([left[:, -1:], mine, right[:, :1]])
    for _ in range(300):
        flow = wide[:, :-2] + wide[:, 2:] - 2 * wide[:, 1:-1]
        wide[:, 1:-1] += 0.2 * flow
    return wide[:, 1:-1]


def report(strips):
    return " ".join(f"{strip.mean():.1f}" for strip in strips) + " degrees"


strips = [vg.Function(begin, number) for number in range(8)]
for _ in range(60):
    strips = [
        vg.Function(step, strips[k - 1], strips[k], strips[(k + 1) % 8])
        for k in range(8)]
report_task = vg.Function(report, strips)

with vg.Executor(port=9123, library_modules=["numpy"]) as ex:
    print(ex.run(report_task).result())
