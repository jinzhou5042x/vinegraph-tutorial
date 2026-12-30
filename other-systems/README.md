# The same work in other systems

These programs are behind the comparisons in the lessons. You need none of them to follow the class. Each folder belongs to one lesson, and the page of the lesson says what came out.

They need an environment of their own.

```sh
python3 -m venv others
. others/bin/activate
pip install numpy scipy pillow -r requirements.txt
```

Go to the folder of the lesson and copy the picture into it with `cp ../../shared/hubble.jpg .`. Programs with `vine` in their name run in the environment `vinegraph`. Each system ran once for each number, on one computer, on 2026-12-29.

| Folder | What the programs do | How to run one |
|---|---|---|
| [lesson-04](lesson-04) | Count the galaxies in Dask, Ray, Parsl, and Snakemake. `loss` kills a worker in the middle, and `checks` gives a list of tasks to a task | `python3 count_dask.py` |
| [lesson-13](lesson-13) | One long strip among small tiles | `python3 in_pool.py` |
| [lesson-14](lesson-14) | Ask each system for the times of one task | `python3 in_dask.py` |
| [lesson-15](lesson-15) | How many bytes leave the program, and 200 tasks that read one object | `python3 in_dask.py` |
| [lesson-16](lesson-16) | How much room the results take, and when they go | `python3 keep_dask.py` |
| [lesson-17](lesson-17) | A long chain of steps, and a worker that is killed in the middle | `CALLS=$PWD/calls.txt KILL=310 python3 chain_dask.py 256` |
| [lesson-18](lesson-18) | Many short fits with groups of 1 and of 100. It needs `objects.pkl` from the notebook of the lesson | `python3 fits_pool.py 100` |
