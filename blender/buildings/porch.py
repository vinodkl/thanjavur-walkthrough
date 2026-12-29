"""Front porch: pillars, roof, the axial stair, the two porch side stairs and the guards."""
from lib.geom import Solid
from lib.shapes import GUARD, balustrades, flight

PILLAR = 0.6
PILLARS = [(x, s * y) for s in (-1, 1) for x, y in ((68.7, 2.7), (68.7, 5.4), (70.2, 2.7), (70.2, 5.4), (73.1, 2.7), (73.1, 4.7))]


def build(ctx):
    D = ctx.D
    floor = D.v("mukhamandapa_porch.floor_z")
    hall = D.v("mahamandapa.floor_z")
    wx0, wx1 = D.v("mukhamandapa_porch.west_part.x_min"), D.v("mukhamandapa_porch.west_part.x_max")
    ex1 = D.v("mukhamandapa_porch.east_part.x_max")
    wy, ey = D.v("mukhamandapa_porch.west_part.y_max"), D.v("mukhamandapa_porch.east_part.y_max")
    ph, roof = D.v("mukhamandapa_porch.pillar_height"), D.v("mukhamandapa_porch.roof_top_z")

    p = ctx.part("porch-pavilion", "porch", "unknown", "approximate")
    s = Solid()
    for x, y in PILLARS:
        h = PILLAR / 2
        s.add(x - h, x + h, y - h, y + h, floor, floor + ph, "granite")
        s.add(x - h * 1.5, x + h * 1.5, y - h * 1.5, y + h * 1.5, floor + ph - 0.35, floor + ph, "granite")
    s.add(wx0, wx1, -wy, wy, floor + ph, roof, "granite")
    s.add(wx1, ex1, -ey, ey, floor + ph, roof, "granite")
    p.solid(s)

    # step up from the porch into the hall
    q = ctx.part("porch-inner-steps", "porch", "unknown", "approximate")
    half = D.v("mahamandapa.east_door_width") / 2 + 0.4
    flight(q, wx0, wx0 + 1.2, -half, half, "x", hall, floor, 3, base=floor)

    st = "mukhamandapa_porch.front_stair"
    top, bottom = D.v(f"{st}.x_top"), D.v(f"{st}.x_bottom")
    w, n = D.v(f"{st}.width") / 2, D.v(f"{st}.risers")
    z0 = D.v(f"{st}.z_bottom")
    f = ctx.part("porch-front-stair", "porch-front-stair", "unknown", "approximate")
    flight(f, top, bottom, -w, w, "x", floor, z0, n, base=0.0)
    balustrades(f, top, bottom, -w, w, "x", floor, z0, base=0.0)

    ss = "mukhamandapa_porch.side_stairs"
    cx, sw = D.v(f"{ss}.x_centre"), D.v(f"{ss}.width") / 2
    y0, y1 = D.v(f"{ss}.y_run")
    n = D.v(f"{ss}.risers")
    g = ctx.part("porch-side-stairs", "porch-side-stair", "unknown", "approximate")
    for side in (-1, 1):
        lo, hi = sorted((side * y0, side * y1))
        za, zb = (0, floor) if side < 0 else (floor, 0)
        flight(g, cx - sw, cx + sw, lo, hi, "y", za, zb, n, base=0.0)
        balustrades(g, cx - sw, cx + sw, lo, hi, "y", za, zb, base=0.0)

    r = ctx.part("porch-guards", "porch", "unknown", "approximate")
    t = GUARD
    for side in (-1, 1):
        # side edges of the wide part, leaving the stair head open
        for a, b in ((wx0, cx - sw), (cx + sw, wx1)):
            lo, hi = sorted((side * (wy - t), side * wy))
            r.box(a, b, lo, hi, floor, floor + 0.8, "granite", col=False)
            r.rail(a, b, lo, hi, floor)
        lo, hi = sorted((side * ey, side * wy))
        r.box(wx1 - t, wx1, lo, hi, floor, floor + 0.8, "granite", col=False)
        r.rail(wx1 - t, wx1, lo, hi, floor)
        lo, hi = sorted((side * (ey - t), side * ey))
        r.box(wx1, ex1, lo, hi, floor, floor + 0.8, "granite", col=False)
        r.rail(wx1, ex1, lo, hi, floor)
        lo, hi = sorted((side * (w + t), side * (ey - t)))
        r.box(ex1 - t, ex1, lo, hi, floor, floor + 0.8, "granite", col=False)
        r.rail(ex1 - t, ex1, lo, hi, floor)
