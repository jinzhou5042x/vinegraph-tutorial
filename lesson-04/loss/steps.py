"""The steps of lesson 2, with a line in the file calls.txt for each call, and the function that kills a worker."""

import os
import signal
import threading
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, optimize



def clean(tile):
    """Take the light of the sky away."""
    note("clean")
    return tile - ndimage.median_filter(tile, size=25)


def fit(light):
    """Fit a round spot to each object, and return the width of each in pixels."""
    note("fit")
    labels, n = ndimage.label(ndimage.gaussian_filter(light, 1.5) > 8)
    widths = []
    for y, x in ndimage.find_objects(labels):
        part = light[max(y.start - 4, 0) : y.stop + 4, max(x.start - 4, 0) : x.stop + 4]
        row, column = np.indices(part.shape)

        def miss(spot):
            height, top, left, width = spot
            return (height * np.exp(-((row - top) ** 2 + (column - left) ** 2) / (2 * width**2)) - part).ravel()

        found = optimize.least_squares(miss, (part.max(), part.shape[0] / 2, part.shape[1] / 2, 2.0))
        widths.append(2.355 * abs(found.x[3]))
    return widths


def report(tables):
    note("report")
    widths = np.concatenate(tables)
    return f"{len(widths)} objects, half of them wider than {np.median(widths):.1f} pixels"


CALLS = Path(os.environ["CALLS"])


def note(name):
    with CALLS.open("a") as calls:
        calls.write(f"{time.time()} {name} {os.getpid()}\n")


def load():
    picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
    return [tile for row in np.array_split(picture, 3) for tile in np.array_split(row, 3, axis=1)]


def kill_in_the_middle(kill):
    """Call kill() one second after the first four fits have started."""

    def wait():
        while not CALLS.exists() or CALLS.read_text().count("fit") < 4:
            time.sleep(0.05)
        time.sleep(1)
        kill()
        print("killed one worker", flush=True)

    if os.environ.get("KILL") == "1":
        threading.Thread(target=wait, daemon=True).start()


def kill_tree(pid):
    """Kill a process and all that it started."""
    children = {}
    for stat in Path("/proc").glob("[0-9]*/stat"):
        try:
            fields = stat.read_text().rsplit(")", 1)[1].split()
        except OSError:
            continue
        children.setdefault(int(fields[1]), []).append(int(stat.parent.name))
    todo, found = [pid], []
    while todo:
        found.append(todo.pop())
        todo += children.get(found[-1], [])
    for each in found:
        try:
            os.kill(each, signal.SIGKILL)
        except ProcessLookupError:
            pass


def summary(started, answer):
    calls = [line.split()[1] for line in CALLS.read_text().splitlines()]
    print(answer)
    print({name: calls.count(name) for name in ("clean", "fit", "report")}, f"{time.time() - started:.1f} seconds")
