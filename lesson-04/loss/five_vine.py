import subprocess

import ndcctools.vine_graph as vg

import five_common as common
import steps

common.CALLS.write_text("")
workers = []


def start_worker():
    workers.append(subprocess.Popen(["vine_worker", "localhost", "9133", "--cores", "1"], stdout=subprocess.DEVNULL, start_new_session=True))


with vg.Executor(port=9133, library_files={"five_common.py": "five_common.py"}) as ex:
    task = ex.submit(vg.Function(common.long_task, str(common.CALLS)))
    start_worker()
    common.kill_five_times(lambda: steps.kill_tree(workers[-1].pid), start_worker)
    common.show("Vine Graph", task.result)
steps.kill_tree(workers[-1].pid)
