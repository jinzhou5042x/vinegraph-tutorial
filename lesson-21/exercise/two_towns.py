"""The hot days of two towns, each with a picture of its own. python3 exercise/two_towns.py

Import the function town from town.py, and run its graph for two places in one run. You are done when there are two pictures."""

import sys

import ndcctools.vine_graph as vg

sys.path.insert(0, ".")  # so that Python finds town.py

PLACES = {"south_bend": (41.71, -86.32), "denver": (39.74, -104.99)}

# 1. Import town
# 2. Make one task for each place
# 3. Run them all, and print each result
# 4. Save bars.png of each task as NAME.png
