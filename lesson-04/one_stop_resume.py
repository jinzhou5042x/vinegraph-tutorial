"""The program of lesson 4 after step 2, with a directory for a restart. Kill it in the middle and start it again. Each count
leaves a line in the file calls.txt, so the lines after the restart are the counts that ran again.

Start a worker with vine_worker localhost 9123 --cores 2, and then CALLS=$PWD/calls.txt python3 one_stop_resume.py."""

import os

import numpy as np
from PIL import Image
from scipy import ndimage

import ndcctools.vine_graph as vg

CALLS = os.environ["CALLS"]


def read(path):
    return np.asarray(Image.open(path).convert("L"), dtype=float)


def cut(path):
    return [tile for row in np.split(read(path), 4) for tile in np.split(row, 4, axis=1)]


def count_objects(tile):
    sky = ndimage.median_filter(tile, size=25)
    smooth = ndimage.gaussian_filter(tile, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    with open(CALLS, "a") as calls:
        calls.write("count\n")
    return n


tiles_task = vg.Function(cut, vg.File("hubble.jpg"))


def per_tile(tiles):
    return [vg.Function(count_objects, tile) for tile in tiles]


counts_task = vg.Expand(per_tile, tiles_task)
total_task = vg.Function(sum, counts_task)

note_task = vg.Command("echo {n} objects > note.txt", n=total_task)
note_file = note_task.file("note.txt")

with vg.Executor(port=9123, resume="my-run") as ex:
    ex.run(note_task)
    print(note_file.text)
