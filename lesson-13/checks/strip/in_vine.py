import sys
import ndcctools.vine_graph as vg
from steps import clean, fit, noted, report, tiles

cleaned = [vg.Function(noted, clean, tile) for tile in tiles()]
fits = [vg.Function(noted, fit, light) for light in cleaned]
params = {"task-priority-mode": sys.argv[1]} if sys.argv[1:] else {}
with vg.Executor(port=9123, library_files={"steps.py": "steps.py"}, library_modules=["steps"], params=params) as ex:
    print(ex.run(vg.Function(report, fits)).result())
