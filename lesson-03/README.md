# Lesson 3. Your first graph

After this lesson you can turn a loop into a graph and run it on all cores of your machine.

Before it comes [Why a Graph?](../lesson-02), and after it [Vine Graph as a One Stop Solution](../lesson-04). You can start with this lesson too.

## The files

They are in this folder. In both programs that you change, line 5 is kept free for the import. So the line numbers of the video are the numbers in your editor.

| File | What it is |
|---|---|
| `count_with_a_loop.py` | The program that we change |
| `hubble.jpg` | The picture, 1 MB |
| `start.py` | Another loop, for the exercise |
| `solutions/` | `count_galaxies.py` at the end of step 3, and `solution.py` for the exercise |

## Installation

You need Linux and conda. The script builds with four cores, and `bash install.sh 16` uses sixteen.

```sh
git clone https://github.com/jinzhou5042x/vinegraph-tutorial.git
cd vinegraph-tutorial
bash install.sh
conda activate vinegraph
```

The packages of your own functions go into the same environment, with `pip install` after the last line. The [first page](../README.md) says what each file of the
installation does.

Two checks. The first one has to end with `Everything is there.`, and the second one with `5015 objects`.

```sh
bash check.sh
cd lesson-03
python3 count_with_a_loop.py
```

The second one prints nothing for about half a minute. `No module named 'numpy'` means that this terminal has no environment yet. Type `conda activate vinegraph`.
When the name is a file of your own, the table of mistakes below has the line.

## Run it

With `local=True` the program needs no worker. It runs one task at a time and takes about 35 seconds.

```sh
python3 count_galaxies.py
```

With `port=9123` it waits for a worker. Start one in a second terminal, in the same environment.

```sh
conda activate vinegraph
vine_worker localhost 9123 --cores 8
```

The worker stays when the program is done and waits for the next one. Until then it prints `couldn't connect to 127.0.0.1:9123: Connection refused` again and
again, which only says that no program listens right now. It leaves after fifteen minutes without work, and Control C stops it at once. When port 9123 is taken on your machine, choose another number
between 1024 and 65535 for both.

## All sixteen counts

With a worker, `count_tasks[0].result()` after the run takes 2.9 seconds. The sum had read the count, nothing else needed it, so Vine Graph deleted it and
computes it again. With `local=True` the count is still there. When you want every count, ask for the list in the graph. These lines take the place of
the lines from 20 on.

```python
total_task = vg.Function(sum, count_tasks)
list_task = vg.Function(list, count_tasks)

with vg.Executor(port=9123) as ex:
    ex.run([total_task, list_task])
    print(total_task.result(), "objects")
    print(list_task.result())
```

## Mistakes

| You wrote | You see | Write this |
|---|---|---|
| `vg.Function(count_objects(tile))` | `TypeError: a Function takes a function and its arguments, such as vg.Function(train, data_task, lr=0.1)` | `vg.Function(count_objects, tile)` |
| `total_task.result()` before `ex.run()` | `RuntimeError: Task(...) has not been submitted; give it to Executor.submit() or Executor.run()` | Ask for the result after `ex.run()` |
| `print(total_task.result())` after the `with` | `RuntimeError: The Executor that ran Task(17, sum) is closed, so its result is gone.` | Indent the line, so that it belongs to the `with` |
| `print(total_task)` | `Task(17, sum)` | `print(total_task.result())` |
| `vg.Function(sum(count_tasks))` | `TypeError: unsupported operand type(s) for +: 'int' and 'Function'` | `vg.Function(sum, count_tasks)` |
| `farthest(throw_tasks)` in the exercise | `TypeError: '>' not supported between instances of 'Function' and 'Function'` | `vg.Function(farthest, throw_tasks)`, and then `ex.run()` |
| `from model import simulate` for a function in your own `model.py`, and `port=9123` | `ModuleNotFoundError: No module named 'model'` | `vg.Executor(port=9123, library_files={"model.py": "model.py"})` |
| `vg.Function(sorted, tasks)` to find the best parameters | The results without their parameters | `vg.Function(ten_best, params, tasks)`, with `sorted(zip(results, params))[:10]` in your function `ten_best` |
| No import | `NameError: name 'vg' is not defined` | `import ndcctools.vine_graph as vg` in line 5 |
| `port=9123` and no worker, or two different numbers | The bar stays at 0/17, and a worker with another number prints `couldn't connect` | Start `vine_worker` in a second terminal, in the same environment and with the same number |
| `vg.Function(count, "data/a.csv")` | `FileNotFoundError: [Errno 2] No such file or directory: 'data/a.csv'`, and the file is there | `vg.Function(count, vg.File("data/a.csv"))`, because a task runs in a directory of its own |
| `savefig("plot.png")` or `open("plot.png", "w")` in the function | No error, and no file in your folder | `plot_file = plot_task.file("plot.png")` before the run, and `plot_file.save("plot.png")` after it, inside the `with` |
| `results.append(x)` in the function | With a worker the list stays empty | `return x` in the function, and `[task.result() for task in tasks]` after the run |
| `ex.run(tasks).result()` with a list | `AttributeError: 'list' object has no attribute 'result'` | `[task.result() for task in tasks]` after `ex.run(tasks)` |
| `port=9123`, and another program uses it | `RuntimeError: could not create a Manager on a port from 9123 to 9123` | Another number in the program and for `vine_worker` |
| A program or a worker in a new terminal | `ModuleNotFoundError: No module named 'ndcctools'`, or `vine_worker: command not found` | `conda activate vinegraph` |
| `total_task + 1` | `TypeError: unsupported operand type(s) for +: 'Function' and 'int'` | Add in a function, and make a task from it |

Lines with `was never submitted` can follow the error. They name tasks that did not run, and the message of the table is above them.

## Exercise

`start.py` throws a ball at 16 angles from 30 to 45 degrees, one after the other, and prints the angle that flies farthest. Turn the loop into a graph.

Run `python3 start.py` once before you change it. Your graph is right when it prints the same line.

<details><summary>Hint 1</summary>

Line 5 is free for the import, the same one as in `count_galaxies.py`. Then `throw` needs one angle, so make one task for each angle, as in line 19 there.

</details>

<details><summary>Hint 2</summary>

`farthest` takes the whole list of tasks, as `sum` does in line 20. Copy lines 22 to 24 behind it, and give `ex.run` your last task.

</details>

<details><summary>Answer</summary>

It is in `solutions/solution.py`, and it prints `41 degrees, 97.6 meters`. Air slows the ball down, so the best angle is below 45 degrees.

</details>

## Questions

- **Can I use a Mac or Windows?** The commands above are for Linux, because the build needs the Linux compiler. Three ways lead to a Linux. Log in to a Linux machine, for example the login node of your cluster. On Windows, install WSL, which gives you a Linux terminal, and type the same commands there. On a Mac, use a virtual machine with Linux. We tested the commands on Linux only.
- **Does it work in a notebook?** Yes. Jupyter has to run in the new environment, so type `conda activate vinegraph`, `pip install jupyterlab`, and `jupyter lab`. Make the executor in one cell with `ex = vg.Executor(port=9123)`, use it in later cells, and call `ex.close()` in the last one. The worker runs in a terminal. With `local=True` in place of the port you need no worker.
- **Where is the text that my function prints?** With `local=True` it is in your terminal. With a worker, return what you want to see.
- **How many cores do I give the worker?** `nproc` prints how many your machine has.

## What the count means

ESA speaks of nearly 10,000 galaxies in this picture. The function counts groups of bright pixels in a smaller copy with 2,048 by 2,048 pixels. So it misses
the faintest galaxies, takes a few stars for galaxies, and counts an object twice when a border between two tiles cuts it. Counted in one piece, the picture
gives 4944 objects, and 99 of them lie on such a border.

## A list of tasks in four systems

Four tasks gave 0, 10, 20, and 30, and one more task got the list. Each system ran with its default settings.

- Dask takes a list. https://docs.dask.org/en/stable/delayed.html
- Ray gives a task the values of arguments at the top level, and a reference inside a list stays a reference. https://docs.ray.io/en/latest/ray-core/objects.html
- Parsl waits for the futures in `inputs`. https://parsl.readthedocs.io/en/stable/userguide/apps/python.html
- Parsl can also look into lists with its `DEEP_DEPENDENCY_RESOLVER`. https://parsl.readthedocs.io/en/stable/userguide/advanced/plugins.html

## The measured runs

The 16 counts ran on one host. One after another they took 35.5 seconds, and on one worker with 8 cores they took 6.2 seconds. Each was run once. `runs.json`
has the start and the end of each task.

## Credit

Picture NASA, ESA, and S. Beckwith (STScI) and the HUDF Team, https://esahubble.org/images/heic0611b/, CC BY 4.0. The credit stays visible in the video and in
its description.
