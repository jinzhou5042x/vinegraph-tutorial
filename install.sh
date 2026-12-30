#!/bin/bash
# Installs Vine Graph and the Python packages of the lessons into a new conda environment with the name vinegraph.
# bash install.sh        builds with four cores
# bash install.sh 16     builds with sixteen
set -e
cd "$(dirname "$0")"

if [ "$(uname -s)" != Linux ]; then
    echo "The build needs Linux. lesson-03/README.md says what to do on a Mac or on Windows."
    exit 1
fi
if ! command -v conda > /dev/null; then
    echo "There is no conda in this terminal. Install Miniforge first, https://github.com/conda-forge/miniforge#install"
    exit 1
fi

# The source of Vine Graph.
if [ ! -d cctools ]; then
    git clone --depth 1 -b vine-graph https://github.com/JinZhou5042/cctools.git
fi

# An environment of its own, so the Python that you have stays as it is.
eval "$(conda shell.bash hook)"
if ! conda activate vinegraph 2> /dev/null; then
    conda env create -y -n vinegraph -f cctools/environment.yml
    conda activate vinegraph
fi

cd cctools
./configure --prefix "$CONDA_PREFIX" --with-base-dir "$CONDA_PREFIX"
make -j "${1:-4}"
make install
cd ..

# numpy, scipy, pillow, matplotlib, pandas, Dask, and Jupyter, for the notebooks of the lessons.
python3 -m pip install -r requirements.txt

bash check.sh
echo "Type this in each new terminal, also in the one of a worker."
echo "conda activate vinegraph"
echo "Then jupyter lab opens the notebooks."
