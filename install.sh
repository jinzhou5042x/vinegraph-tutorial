#!/bin/bash
# Installs Vine Graph and the Python packages of the notebooks into a new conda environment with the name vinegraph.
# bash install.sh        builds with four cores
# bash install.sh 16     builds with sixteen
set -e
cd "$(dirname "$0")"

# The conda channel that has the package vine-graph. As long as it is empty, this script builds Vine Graph from its source.
CHANNEL="${CHANNEL:-}"

if [ "$(uname -s)" != Linux ]; then
    echo "Vine Graph needs Linux. lesson-01/README.md says what to do on a Mac or on Windows."
    exit 1
fi
if ! command -v conda > /dev/null; then
    echo "There is no conda in this terminal. Install Miniforge first, https://github.com/conda-forge/miniforge#install"
    exit 1
fi

# An environment of its own, so the Python that you have stays as it is.
eval "$(conda shell.bash hook)"
if [ -n "$CHANNEL" ]; then
    if ! conda activate vinegraph 2> /dev/null; then
        conda create -y -n vinegraph --override-channels -c "$CHANNEL" -c conda-forge vine-graph python=3.13
        conda activate vinegraph
    fi
else
    if [ ! -d cctools ]; then
        git clone --depth 1 -b vine-graph https://github.com/JinZhou5042/cctools.git
    fi
    if ! conda activate vinegraph 2> /dev/null; then
        conda env create -y -n vinegraph -f cctools/environment.yml
        conda activate vinegraph
    fi
    cd cctools
    ./configure --prefix "$CONDA_PREFIX" --with-base-dir "$CONDA_PREFIX"
    make -j "${1:-4}"
    make install
    cd ..
fi

# numpy, scipy, pillow, matplotlib, pandas, Dask, and Jupyter, for the notebooks.
python3 -m pip install -r requirements.txt

bash check.sh
echo "Type this in each new terminal."
echo "conda activate vinegraph"
echo "Then jupyter lab opens the notebooks."
