from pathlib import Path

import ndcctools.vine_graph as vg

paths = sorted(Path("tiles").glob("*.npy"))
find_tasks = [vg.Command("python3 {script} {tile} > objects.csv",
                         script=vg.File("find.py"),
                         tile=vg.File(path))
              .set(name=path.stem, outputs=["objects.csv"],
                   cache=True)
              for path in paths]

with vg.Executor(local=True, store="tables") as ex:
    try:
        ex.run(find_tasks)
    except vg.TaskError as error:
        print(error)

    good_tasks = [task for task in find_tasks if not task.failed()]
    print(len(good_tasks), "of", len(find_tasks), "tables")

    parts = [task.file("objects.csv") for task in good_tasks]
    catalog_task = vg.Command("cat {files} > catalog.csv",
                              files=parts)
    catalog_file = catalog_task.file("catalog.csv")
    ex.run(catalog_task)
    catalog_file.save("catalog.csv")
