"""Write stars.npy, a made-up table with the widths of 250,000 stars."""
import numpy as np

np.save("stars.npy", np.random.default_rng(15).normal(2.4, 0.4, 250000))
