"""How much memory one fit of the large tile needs, with Python, numpy, and scipy. Run it in the folder of one_graph.py."""
import resource

source = open("one_graph.py").read()
exec(source[: source.index("clean_tasks =")])
peak = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1000
light = tiles[0]  # the fit reads as many bytes from the clean tile
before = peak()
fit_part(light - ndimage.uniform_filter(light, 25), 0)
print(f"before the fit {before:.0f} MB, after it {peak():.0f} MB, picture and all tiles included")
