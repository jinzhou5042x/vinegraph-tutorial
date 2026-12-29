"""One line for each call that steps.py noted, with its row, its name, its start, and its end, and then the sums. python3 lanes.py CALLS"""
import sys

calls = sorted((float(start), float(end), name) for name, _, start, end in (line.split() for line in open(sys.argv[1])))
zero, last, rows = calls[0][0], max(call[1] for call in calls), []
for start, end, name in calls:
    row = next((k for k, until in enumerate(rows) if until <= start + 0.02), len(rows))
    rows[row:row + 1] = [end]
    print("call", row + 1, name, round(start - zero, 2), round(end - zero, 2))
print(f"end at {last - zero:.1f} s, rows end " + ", ".join(f"{until - zero:.1f}" for until in rows))
print(f"idle at the end {sum(last - until for until in rows):.1f} s")
