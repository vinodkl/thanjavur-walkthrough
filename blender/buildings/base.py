"""The stone base under the vimana and halls: upapitha, adhishthana and the porch plinth.

Door steps of the two side entrances are cut into it here.
"""
from lib.geom import Solid

MOULDING = 0.18  # projection of the plain moulding bands


def sizes(D):
    return {
        "up": D.v("main_base.upapitha_width") / 2,
        "adh": D.v("main_base.adhishthana_width") / 2,
        "uz": D.v("main_base.upapitha_height"),
        "floor": D.v("main_base.interior_floor_z"),
    }


def build(ctx):
    D = ctx.D
    z = sizes(D)
    up, adh, uz, floor = z["up"], z["adh"], z["uz"], z["floor"]
    p = ctx.part("main-base", "main-base", "chola", D.conf("main_base.upapitha_width", "main_base.adhishthana_width",
                                                        "main_base.mandapa_upapitha_half_width", "ardhamandapa.exterior_half_width"))
    mhalf = D.v("main_base.mandapa_upapitha_half_width")
    maha0, maha1 = D.v("mahamandapa.x_min"), D.v("mahamandapa.x_max")
    ardha = D.v("ardhamandapa.exterior_half_width")
    s = Solid()
    s.add(-up, up, -up, up, 0, uz, "granite")
    s.add(up, maha1, -mhalf, mhalf, 0, uz, "granite")
    s.add(-adh, adh, -adh, adh, uz, floor, "granite")
    s.add(adh, maha0, -ardha, ardha, uz, floor, "granite")
    s.add(maha0, maha1, -adh, adh, uz, floor, "granite")
    # moulding bands (kumuda) round the upper base
    for h0, h1, proj in ((uz, uz + 0.5, MOULDING * 2), (uz + 1.1, uz + 1.6, MOULDING), (floor - 0.45, floor - 0.15, MOULDING)):
        s.add(-adh - proj, adh, -adh - proj, adh + proj, h0, h1, "granite")
        s.add(maha0, maha1, -adh - proj, adh + proj, h0, h1, "granite")
    # side doorways step down through the wall line
    x = D.v("side_stairs.door_x_centre")
    half = D.v("side_stairs.door_clear_width") / 2
    a, b = D.v("side_stairs.door_steps_y")
    land = D.v("side_stairs.top_landing_z")
    for side in (-1, 1):
        lo, hi = sorted((side * -b, side * ardha))
        s.cut(x - half, x + half, lo, hi, land, floor)
    p.solid(s)
    for side in (-1, 1):  # the ramp and two risers inside each side door
        inner, outer = side * -b, side * -a
        lo, hi = sorted((inner, outer))
        za, zb = (land, floor) if side < 0 else (floor, land)
        p.col.ramp(x - half, x + half, lo, hi, "y", za, zb, "granite", base=land - 0.2)
        for i in range(2):
            top = land + (floor - land) * (i + 1) / 3
            c0 = abs(outer) - (abs(outer) - abs(inner)) * (i + 1) / 3
            lo2, hi2 = sorted((side * c0, inner))
            p.vis.box(x - half, x + half, lo2, hi2, land, top, "granite")

    porch = D.v("mukhamandapa_porch.floor_z")
    q = ctx.part("porch-base", "porch", "chola", "approximate")
    s = Solid()
    for part in ("west_part", "east_part"):
        x0, x1, y0, y1 = [D.v(f"mukhamandapa_porch.{part}.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]
        s.add(x0, x1, y0, y1, 0, porch, "granite")
    q.solid(s)
