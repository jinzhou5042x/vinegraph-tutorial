import matplotlib.pyplot as plt
import pandas as pd

path = "vine-run-info/most-recent/vine-logs/performance"
names = open(path).readline().split()[1:]
log = pd.read_csv(path, sep=r"\s+", names=names, skiprows=1)

print(log.inuse_cache.max(), "MB at most")
plt.step((log.timestamp - log.timestamp[0]) / 1e6, log.inuse_cache)
plt.xlabel("seconds")
plt.ylabel("MB on the workers")
plt.savefig("disk.png")
