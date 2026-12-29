"""The life of one clean tile and of the widths that its fit made, from the logs of one_file.py or deep.py. python3 life.py LOGS [PLACE], with the place in clean_tasks.

The tasks have the numbers 1, 3, 5, and so on for the clean ones, and each fit has the number after its tile. It prints the seconds since the first worker came."""

import re
import sys
import time
from datetime import datetime

logs, node = sys.argv[1], 2 * int((sys.argv + ["5"])[2]) + 1
zero = min(int(line.split()[0]) for line in open(f"{logs}/transactions") if line[0] != "#" and " WORKER " in line and " CONNECTION" in line) / 1e6
debug, at = [], 0
for line in open(f"{logs}/debug", errors="replace"):
    if found := re.match(r"(\d+/\d+/\d+ \d+:\d+:\d+)\.(\d+) \S+: (.*)", line):
        at, line = time.mktime(datetime.strptime(found[1], "%Y/%m/%d %H:%M:%S").timetuple()) + int(found[2]) / 100 - zero, found[3]
    debug.append((at, line.strip()))
files = {int(found[2]): found[1] for _, text in debug if (found := re.match(r"checkpoint queued: (\S+) node (\d+) ", text))}
tile, widths = files[node], files[node + 1]
assert any(f"cache-update {tile} 0 0 524462" in text for _, text in debug), "this is no clean tile"
for words, start, name in (("tile written", "rx .*cache-update", tile), ("tile copied home", "vault stored", tile), ("fit gets the tile", "infile", tile), ("widths written", "rx .*cache-update", widths),
                           ("widths copied home", "vault stored", widths), ("tile deleted", "tx .*unlink", tile)):
    print(words, next((f"{at:.2f}" for at, text in debug if re.match(start, text) and name in text), "never"))
