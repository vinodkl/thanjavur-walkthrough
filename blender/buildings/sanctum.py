"""Lingam and pedestal, as plain forms at the stated sizes."""
from lib.geom import Mesh


def build(ctx):
    D = ctx.D
    floor = D.v("sanctum.floor_z")
    r = D.v("sanctum.pedestal_diameter") / 2
    h = D.v("sanctum.pedestal_height")
    p = ctx.part("lingam-pedestal", "lingam", "chola", D.conf("sanctum.pedestal_diameter", "sanctum.pedestal_height"))
    m = Mesh()
    m.revolve(0, 0, [(floor, r), (floor + h * 0.2, r), (floor + h * 0.3, r * 0.9), (floor + h * 0.6, r * 0.84),
                     (floor + h * 0.75, r * 0.97), (floor + h, r * 0.97)], "granite-dark", n=32)
    p.add(m)
    p.col.cylinder(0, 0, r, floor, floor + h, "granite", n=32)

    lr = D.v("sanctum.linga_diameter") / 2
    top = floor + D.v("sanctum.linga_height")
    q = ctx.part("lingam", "lingam", "chola", D.conf("sanctum.linga_height", "sanctum.linga_diameter", "sanctum.pedestal_height"))
    m = Mesh()
    m.revolve(0, 0, [(floor + h, lr), (top - lr * 0.7, lr), (top - lr * 0.3, lr * 0.82), (top - lr * 0.08, lr * 0.5),
                     (top, 0.05)], "granite-dark", n=24)
    q.add(m, col=True)
