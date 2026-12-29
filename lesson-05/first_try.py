import ndcctools.vine_graph as vg

find_task = vg.Command("python3 find.py tiles/00.npy")
with vg.Executor(local=True) as ex:
    print(ex.run(find_task).result())
