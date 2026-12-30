"""One task of ten seconds, and a worker that dies one second after each of its starts, five times. For the page about machines that come and go."""

import os
import threading
import time
from pathlib import Path

CALLS = Path(os.environ["CALLS"])


def long_task(calls):
    with open(calls, "a") as file:
        file.write("start\n")
    time.sleep(10)
    return "done"


def starts():
    return len(CALLS.read_text().splitlines())


def kill_five_times(kill, start_another=lambda: None):
    """Call kill() one second after each of the first five starts, and start_another() after each of them."""

    def watch():
        for loss in range(1, 6):
            while starts() < loss:
                time.sleep(0.1)
            time.sleep(1)
            kill()
            start_another()

    threading.Thread(target=watch, daemon=True).start()


def show(system, get):
    try:
        print(system, get(), "after", starts(), "starts", flush=True)
    except Exception as error:
        print(system, "failed after", starts(), "starts with", type(error).__name__, flush=True)
