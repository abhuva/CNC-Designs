"""Sample the unmodified PNG masters as Z data in millimetres."""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

FOLDER = Path(__file__).resolve().parents[1] / "Heightmaps"
WIDTH = 360.0  # Square centred at the tile origin. Image top faces +Y.
# Peak relief, fine filter sigma, broad filter sigma, fraction of fine detail.
# All lengths are in mm. Each component comes from the same source image.
MAPS = {
    "Rock": (40, .48, 3.2, .28),
    "Pebbles": (18, .75, 1.8, .53),
    "Sand": (3, .26, .65, .76),
}
STEP = .48
PREVIEW = 1.25


@lru_cache(maxsize=len(MAPS))
def field(name):
    rise, fine, broad, amount = MAPS[name]
    with Image.open(FOLDER / (name + ".png")) as source:
        values = np.asarray(source.convert("L"), dtype=float)
    n, m = values.shape
    if n != m or n < 1024:
        raise ValueError(f"{name} requires a square heightmap of at least 1024 pixels")
    px = (n - 1) / WIDTH
    # Keep grain while limiting the contribution of very narrow dark cracks.
    z = (amount * gaussian_filter(values, fine * px)
         + (1 - amount) * gaussian_filter(values, broad * px))
    return (z - z.min()) * (rise / np.ptp(z))


def elevation(name, points):
    z = field(name)
    x, y = points.T / WIDTH
    ij = np.array([.5 - y, .5 + x]) * (len(z) - 1)
    return map_coordinates(z, ij, order=1, mode="nearest")
