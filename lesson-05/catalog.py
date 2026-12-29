from pathlib import Path

from PIL import Image

import ndcctools.vine_graph as vg


def cut_out(lines, path):
    picture = Image.open(path)
    stamps = Image.new("RGB", (1200, 400))
    for k, line in enumerate(lines.splitlines()):
        tile, x, y, light = map(int, line.split(","))
        x, y = x + tile % 4 * 512, y + tile // 4 * 512
        stamp = picture.crop((x - 40, y - 40, x + 40, y + 40))
        stamps.paste(stamp.resize((400, 400)), (k * 400, 0))
    stamps.save("brightest.png")


paths = sorted(Path("tiles").glob("*.npy"))
find_tasks = [vg.Command("python3 {script} {tile} > objects.csv",
                         script=vg.File("find.py"),
                         tile=vg.File(path)) for path in paths]

parts = [find_task.file("objects.csv") for find_task in find_tasks]

catalog_task = vg.Command("cat {files} > catalog.csv", files=parts)
catalog_file = catalog_task.file("catalog.csv")

top_task = vg.Command("sort -t, -k4,4nr {table} | head -n 3",
                      table=catalog_file)

stamps_task = vg.Function(cut_out, top_task, vg.File("hubble.jpg"))
picture_file = stamps_task.file("brightest.png")

with vg.Executor(local=True) as ex:
    ex.run(catalog_task)
    catalog_file.save("kept/catalog.csv")
    ex.run(stamps_task)
    picture_file.save("kept/brightest.png")
