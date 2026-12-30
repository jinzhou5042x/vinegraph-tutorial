"""home or chain in Vine Graph, counted at the sockets of the program like the other systems."""
import os
import sys

import ndcctools.vine_graph as vg
from sent import Sent
from steps import clean, fit, report, tiles

if __name__ == "__main__":
    with vg.Executor(port=9123, library_modules=["scipy.ndimage", "scipy.optimize"], library_files={"steps.py": "steps.py"}) as ex:
        watch = Sent(lambda: [os.getpid()])
        cleaned = [vg.Function(clean, tile) for tile in tiles()]
        if sys.argv[1] == "home":
            cleaned = [task.result() for task in ex.submit(cleaned)]
        fits = [vg.Function(fit, light) for light in cleaned]
        print(ex.run(vg.Function(report, fits)).result())
        print(watch.million())
