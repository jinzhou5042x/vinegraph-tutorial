"""A task that leaves a line in a file, and two helpers. The programs beside it ask when a task starts and what a list of futures becomes."""

import os
import time
from pathlib import Path

NOTE = Path(os.environ["NOTE"])


def count(k):
    import os
    from pathlib import Path

    with Path(os.environ["NOTE"]).open("a") as note:
        note.write(f"{k}\n")
    return k * 10


def ran():
    """How many counts have started."""
    return len(NOTE.read_text().splitlines()) if NOTE.exists() else 0


def attempt(name, call):
    try:
        print(name, "gives", call())
    except Exception as error:
        print(name, "raises", f"{type(error).__name__}: {error}".strip().splitlines()[-1][:300])
