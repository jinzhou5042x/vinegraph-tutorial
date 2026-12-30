#!/bin/bash
# Checks the environment of this terminal. The last line has to say that everything is there.
cd "$(dirname "$0")"

if ! python3 -c "import ndcctools.vine_graph" 2> /dev/null || ! command -v vine_worker > /dev/null; then
    echo "Vine Graph is not in this environment. Type conda activate vinegraph, and run bash install.sh when that fails."
    exit 1
fi
if ! python3 -c "import numpy, scipy, PIL, matplotlib, pandas, dask.array, jupyterlab"; then
    echo "A package of the lessons is missing. Type python3 -m pip install -r requirements.txt"
    exit 1
fi

# One graph on this machine with a worker, as in lesson 3.
python3 check.py && echo "Everything is there."
