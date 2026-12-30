"""Bytes that some processes sent to other processes over TCP, read from the sockets with ss twice a second."""
import re
import subprocess
import threading


class Sent:
    def __init__(self, pids):
        """pids is a function that gives the processes to watch, since some of them start late."""
        self.pids, self.most, self.end = pids, {}, threading.Event()
        self.thread = threading.Thread(target=self.watch, daemon=True)
        self.thread.start()

    def look(self):
        rows = []
        for line in subprocess.run(["ss", "-tinpOH"], capture_output=True, text=True).stdout.splitlines():
            pid, sent = re.search(r"pid=(\d+)", line), re.search(r"bytes_sent:(\d+)", line)
            if pid:
                here, there = line.split()[3:5]
                rows.append((here, there, int(pid[1]), int(sent[1]) if sent else 0))
        owner, mine = {here: pid for here, _, pid, _ in rows}, set(self.pids())
        for here, there, pid, sent in rows:
            if pid in mine and owner.get(there) not in mine:
                self.most[here, there] = max(sent, self.most.get((here, there), 0))

    def watch(self):
        while not self.end.wait(0.5):
            self.look()

    def million(self):
        self.end.set()
        self.thread.join()
        self.look()
        return f"{sum(self.most.values()) / 1e6:.1f} million bytes sent from the program"
