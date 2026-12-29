"""The catalog with tiles from a server. Start server.py in a second terminal first."""
import ndcctools.vine_graph as vg

SITE = "http://localhost:8123/tiles/"
names = [f"{k:02}" for k in range(16)]

fetch_tasks = [vg.Command("curl -sSfO {url}",
                          url=SITE + name + ".npy")
               .set(name="fetch-" + name, outputs=[name + ".npy"],
                    retries=2, time_limit=5)
               for name in names]
tiles = [task.file(name + ".npy")
         for task, name in zip(fetch_tasks, names)]

find_tasks = [vg.Command("python3 {script} {tile} > objects.csv",
                         script=vg.File("find.py"),
                         tile=tile)
              .set(name=name, outputs=["objects.csv"])
              for name, tile in zip(names, tiles)]

with vg.Executor(local=True) as ex:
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
