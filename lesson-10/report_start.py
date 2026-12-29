import ndcctools.vine_graph as vg

script, counts = vg.File("old_report.py"), vg.File("counts.txt")
report_task = vg.Command("python3 {script} {counts}",
                         script=script, counts=counts)

with vg.Executor(port=9123) as ex:
    print(ex.run(report_task).result())
