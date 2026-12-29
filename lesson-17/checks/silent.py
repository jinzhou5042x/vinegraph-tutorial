"""When does the program notice a worker that says nothing more? One of two workers is stopped with SIGSTOP, as a machine without power would be.

python3 silent.py [INTERVAL TIMEOUT], in seconds, and without them it is what Vine Graph has. PORT chooses the port."""

import os
import signal
import subprocess
import sys
import time

import ndcctools.vine_graph as vg

PORT = int(os.environ.get("PORT", "9177"))


def wait(number):
    import time
    time.sleep(8)
    return number


params = {"keepalive-interval": int(sys.argv[1]), "keepalive-timeout": int(sys.argv[2])} if len(sys.argv) > 2 else {}
command = ["vine_worker", "localhost", str(PORT), "--cores", "1", "--memory", "500", "--timeout", "3600", "-s"]
with vg.Executor(port=PORT, params=params) as ex:
    workers = [subprocess.Popen(command + [f"{os.getcwd()}/s{k}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True) for k in range(2)]
    tasks = [vg.Function(wait, k) for k in range(4)]
    ex.submit(tasks)
    time.sleep(12)
    os.kill(workers[0].pid, signal.SIGSTOP)
    stopped = time.time()
    print("stopped one worker", flush=True)
    results = [task.result() for task in tasks]
    print(results, f"after {time.time() - stopped:.0f} seconds", flush=True)
for worker in workers:
    os.killpg(worker.pid, signal.SIGKILL)
    worker.wait()
