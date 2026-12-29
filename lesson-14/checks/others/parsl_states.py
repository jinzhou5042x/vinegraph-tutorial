"""The times of one fit from the database that Parsl's monitoring left. python3 parsl_states.py runinfo/monitoring.db"""
import sqlite3
import sys

base = sqlite3.connect(sys.argv[1])
(number,) = base.execute("select task_id from task where task_func_name = 'fit' limit 1 offset 20").fetchone()
for row in base.execute("select timestamp, task_status_name from status where task_id = ? order by timestamp", (number,)):
    print(*row)
