"""Count one tile with the script of the Snakemake example as a shell command. It reads count_one.py and tiles/3.npy in this directory."""

import ndcctools.vine_graph as vg

count_task = vg.Command("python3 {script} {tile}", tile=vg.File("tiles/3.npy"),
                        script=vg.File("count_one.py"))
with vg.Executor(local=True) as ex:
    print(ex.run(count_task).result(), end="")
