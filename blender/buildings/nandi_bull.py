"""The seated Nandi, facing west. The sculpture is baked by blender/sculpt/nandi.py."""
from pathlib import Path

import numpy as np

from lib.geom import Mesh

PLINTH_BULL = 0.3  # the bull's own slab above the pavilion floor
ASSET = Path(__file__).resolve().parent.parent / "assets" / "nandi.npz"

# Blockers in the sculpture's frame: (x0, x1 from the nose, y0, y1, height).
BLOCKS = [
    (0.0, 2.4, -0.58, 0.58, (2.3, 3.66)),     # head
    (0.3, 2.6, -0.98, 0.98, (0.0, 2.45)),     # chest and neck
    (2.6, 5.94, -1.25, 1.25, (0.0, 2.15)),    # body and hindquarters
]


def build(ctx):
    D = ctx.D
    p = ctx.part("nandi", "nandi", "nayaka", "approximate")
    bx, by = D.v("nandi.centre_x"), D.v("nandi.centre_y")
    length, width = D.v("nandi.length"), D.v("nandi.width")
    z = D.v("nandi.plinth_z")
    top = z + PLINTH_BULL
    west = bx - length / 2

    slab = Mesh()
    slab.box(west - 0.15, bx + length / 2 + 0.15, by - width / 2 - 0.15, by + width / 2 + 0.15, z, top, "granite")
    p.add(slab, col=True)

    data = np.load(ASSET)
    bull = Mesh()
    bull.indexed(data["verts"] + np.array([west, by, top]), data["tris"].tolist(), "nandi-stone")
    p.add(bull)

    col = Mesh()
    for x0, x1, y0, y1, (z0, z1) in BLOCKS:
        col.box(west + x0, west + x1, by + y0, by + y1, top + z0, top + z1, "nandi-stone")
    p.add(col, vis=False, col=True)
