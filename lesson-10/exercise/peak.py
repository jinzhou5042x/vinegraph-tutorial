import resource
import sys

from steps import spread

spread(f"daily/{sys.argv[1]}.csv.gz")

peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(peak // 1024, "MB")  # on a Mac, peak // 1024 // 1024
