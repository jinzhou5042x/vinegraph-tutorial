"""The four steps from the exposures of eight nights to a count. Each step
needs something else, and the times are from one core of our machine."""
import numpy as np
from scipy import ndimage


def combine(picture, night):
    """The middle value of the 24 exposures of one night, 1.7 GB."""
    rng = np.random.default_rng(night)
    exposures = picture + rng.normal(0, 20, (24, *picture.shape))
    return np.median(exposures, axis=0)


def average(nights):
    """One picture from all nights."""
    return np.mean(nights, axis=0)


def lens(size):
    """How the mirror spreads one point over its neighbors."""
    place = np.arange(size)
    spread = np.exp(-(place - place[:, None]) ** 2 / 8)
    return spread / spread.sum(axis=0)


def sharpen(picture, rounds=10):
    """Take the blur of the mirror out again. This is the method of
    Richardson and Lucy, and numpy uses all cores that it may use."""
    mirror = lens(len(picture))
    picture = np.maximum(picture, 1)
    sharp = picture
    for k in range(rounds):
        seen = mirror @ sharp @ mirror.T
        sharp = sharp * (mirror.T @ (picture / seen) @ mirror)
    return sharp


def count_tile(picture, tile):
    """The objects in one of the 16 tiles, as in lesson 3."""
    row, column = divmod(tile, 4)
    part = picture[512 * row:512 * (row + 1), 512 * column:512 * (column + 1)]
    sky = ndimage.median_filter(part, size=25)
    smooth = ndimage.gaussian_filter(part, 1.5)
    labels, n = ndimage.label(smooth > sky + 8)
    return n
