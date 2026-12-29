"""The pipe with files that the program writes itself, as many people do it today. One job with four processes, all of them are killed at once, and the same job is started again."""

import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import steps


def strip_file(when, strip):
    return Path(f"strips/{when}-{strip}.npy")


def one(when, strip):
    """Make one strip from three files, and skip it when its own file is there."""
    done = strip_file(when, strip)
    if done.exists():
        return
    if when == 0:
        result = steps.begin(strip, steps.SIDE)
    else:
        result = steps.step(*(np.load(strip_file(when - 1, (strip + side) % 8)) for side in (-1, 0, 1)), steps.ROUNDS, when, strip)
    half = done.with_suffix(".half.npy")
    np.save(half, result)
    half.rename(done)  # a job that is killed while it writes leaves no broken file


def job():
    Path("strips").mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        for when in range(61):
            list(pool.map(one, [when] * 8, range(8)))
    Path("answer.txt").write_text(steps.report([np.load(strip_file(60, strip)) for strip in range(8)]))


if __name__ == "__main__":
    if sys.argv[2:] == ["job"]:
        job()
    else:
        command = [sys.executable, "chain_files.py", str(steps.SIDE), "job"]
        started = time.time()
        first = subprocess.Popen(command)
        steps.kill_in_the_middle(lambda: steps.kill_tree(first.pid))
        first.wait()
        while not Path("answer.txt").exists():
            subprocess.run(command, check=True)
        steps.summary(started, Path("answer.txt").read_text())
        files = list(Path("strips").glob("*.npy"))
        print(f"{sum(file.stat().st_size for file in files) / 1e6:.1f} million bytes in {len(files)} files at the end")
