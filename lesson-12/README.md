# From a Script to Functions

After this lesson you can cut a script or a notebook of your own into functions that become tasks.

This lesson has no video. **Notebook.** [lesson-12.ipynb](lesson-12.ipynb) has the script and each step of the cutting. Before it, [Run a Python Loop in Parallel](../lesson-01), where the installation is too.

## The steps

1. **Start at the end.** What do the last lines need? That's what your function returns.
2. **Take one round of the loop.** Does it need anything from another round? If it doesn't, it can be a task.
3. **Find the names from outside.** They are the arguments.
4. **Call the function by hand** for one file, above the old loop, and compare.
5. **Make the list of tasks.** The last lines of the script stay as they are.
6. **Look at the clock.** Cut once more between a slow part and a part that you change often, and keep the results with `.set(cache=True)` and `store=`.

## Names from outside

| In the script | In the function |
|---|---|
| The name of the loop, `path` | An argument, given as `vg.File(path)` |
| A setting at the top, `LIMIT` | An argument |
| A list that collects, `rows.append(x)` | `return x` |
| A big table that every round reads | An argument with `vg.File`, or [a shared object](../lesson-09) |
| Your own helper functions | They travel with the function. Helpers in a file of their own are in [When Something Goes Wrong](../lesson-03) |
| A file that the round writes | `vg.Function(...).file("name.png")`, and `save()` in your program |
| A plot at the end | It stays in your program |

## Loops that need the round before

Steps in time, or a sum that decides when to stop, need the round before. Keep such a chain inside of one function, and make one task for each start value or each file. When the chain is long and each step is long too, give the task of a step to the next one as an argument.

## In a notebook

`ex = vg.Executor()` in a cell at the top, the functions in cells of their own, `ex.run(tasks)` as often as you like, and `ex.close()` in the last cell. When you restart the kernel, the Executor and its worker end too.

## How long should a task be?

A second or more is good. Here, the second function takes a hundredth of a second for a tile. That's fine for sixteen of them, and for thousands of files [Why Is It Slow?](../lesson-09) shows how to put several into one task.

## Mistakes

| You see | What happened | You do this |
|---|---|---|
| `ValueError: max() iterable argument is empty`, or 0 results | The function appends to a list from outside, and each worker has its own copy | `return` |
| `NameError: name 'limit' is not defined` | A name from outside is missing | Make it an argument |
| A path such as `/tmp/worker-1000/func.7/06.npy` in your results | On a worker the file is in another folder | Return the numbers, and keep the names in your program |
| Another answer than that of the script | Often a table that the loop changes from round to round | Call the function by hand for two files, in both orders |

## The numbers

One run each on 2026-12-29. The script took 34 seconds on one core. With one function and eight cores it was 7 seconds, and with another limit and the clean tiles from the store 2 seconds. The programs of this lesson take the sky away before they smooth, so they find 4,981 galaxies, where those of
the first lesson find 5,015.
