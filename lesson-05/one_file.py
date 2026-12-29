import ndcctools.vine_graph as vg

find_task = vg.Command("python3 {script} {tile}",
                       script=vg.File("find.py"),
                       tile=vg.File("tiles/00.npy"))
with vg.Executor(local=True) as ex:
    print(ex.run(find_task).result())
