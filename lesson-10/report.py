import ndcctools.vine_graph as vg

script, counts = vg.File("old_report.py"), vg.File("counts.txt")
image = vg.File("python27.sif")
report_task = vg.Command(
    "apptainer exec {image} python2.7 {script} {counts}",
    image=image, script=script, counts=counts)

with vg.Executor(port=9123) as ex:
    print(ex.run(report_task).result())
