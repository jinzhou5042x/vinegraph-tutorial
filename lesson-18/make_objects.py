"""Clean the whole Hubble picture and cut out each object. It writes objects.pkl, a list of small arrays."""

import pickle

import numpy as np
from PIL import Image
from scipy import ndimage

picture = np.asarray(Image.open("hubble.jpg").convert("L"), dtype=float)
light = picture - ndimage.median_filter(picture, size=25)
labels, n = ndimage.label(ndimage.gaussian_filter(light, 1.5) > 8)

objects = []
for rows, columns in ndimage.find_objects(labels):
    top, left = max(rows.start - 4, 0), max(columns.start - 4, 0)
    objects.append(light[top : rows.stop + 4, left : columns.stop + 4])

pickle.dump(objects, open("objects.pkl", "wb"))
print(len(objects), "objects")
