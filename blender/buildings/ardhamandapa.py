"""The inner hall, its pillars, the inferred stair to the upper passage, and the side entrance stairs."""
from lib.geom import Solid
from lib.shapes import GUARD, balustrades, flight

# Ruling: the two southern pillars are absorbed into the stair walls and each flight stays >= 0.75 m.
# That cannot fit the inferred 1.8 m footprint, so the stair is widened eastward and tagged approximate.
FLIGHT = 0.75
OUTER_WALL = 0.15
UPPER_WALL_TOP = 15.4


def stair_x(D):
    """(flight 2 x0, x1), (dividing wall x0, x1), (flight 1 x0, x1), outer wall x1."""
    a = D.v("ardhamandapa.interior_x_min")
    pillar = D.v("ardhamandapa.pillar_side")
    b = a + FLIGHT
    c = b + pillar
    d = c + FLIGHT
    return (a, b), (b, c), (c, d), d + OUTER_WALL


def build(ctx):
    walls(ctx)
    pillars(ctx)
    stair(ctx)
    side_stairs(ctx)


def walls(ctx):
    D = ctx.D
    a = "ardhamandapa"
    x0 = D.v("vimana_walls.outer_width") / 2
    x1, half = D.v(f"{a}.x_max"), D.v(f"{a}.exterior_half_width")
    floor, ceiling, upper, roof = (D.v(f"{a}.{k}") for k in ("floor_z", "ceiling_z", "upper_floor_z", "roof_z"))
    ix0, ix1, iy0, iy1 = (D.v(f"{a}.interior_{k}") for k in ("x_min", "x_max", "y_min", "y_max"))
    p = ctx.part("ardhamandapa-walls", "ardhamandapa", "chola", "approximate")
    s = Solid()
    s.add(x0, x1, -half, half, floor, roof, "granite")
    s.add(x0, x1, -half - 0.4, half + 0.4, ceiling, ceiling + 0.5, "granite")  # mid cornice
    s.add(x0, x1, -half - 0.4, half + 0.4, roof - 0.6, roof, "granite")
    for x in (x0 + 1.2, x0 + 5.6):  # pilasters outside
        s.add(x, x + 0.5, -half - 0.15, half + 0.15, floor, roof - 0.6, "granite")
    s.cut(ix0, ix1, iy0, iy1, floor, ceiling)
    s.cut(ix0, ix1, iy0, iy1, upper, roof - 0.5)
    # east door through to the great hall
    w, h = D.v(f"{a}.east_door_width") / 2, D.v(f"{a}.east_door_height")
    s.cut(ix1, x1 + 0.01, -w, w, floor, floor + h)
    # doorway west to the sanctum (the thin part of this wall)
    w, h = D.v("sanctum.entry_width") / 2, D.v("sanctum.door_height")
    s.cut(x0 - 0.01, ix0, -w, w, floor, floor + h)
    # side doors
    cx, dw = D.v("side_stairs.door_x_centre"), D.v("side_stairs.door_clear_width") / 2
    land, dh = D.v("side_stairs.top_landing_z"), D.v("side_stairs.door_height")
    for lo, hi in ((-half - 0.5, iy0), (iy1, half + 0.5)):
        s.cut(cx - dw, cx + dw, lo, hi, floor, land + dh)
    # door west into the upper passage, and the stair well through ceiling and upper floor
    q = "stair_between_ambulatories"
    y, w, h = (D.v(f"{q}.door_to_passage_{k}") for k in ("y_centre", "width", "height"))
    s.cut(x0 - 0.01, ix0, y - w / 2, y + w / 2, upper, upper + h)
    f2 = stair_x(D)[0]
    top = D.v(f"{q}.flight_2.y_top")
    turn = D.v(f"{q}.turn_landing_y")[1]
    s.cut(f2[0], f2[1], turn, top, ceiling, upper)
    p.solid(s)


def pillars(ctx):
    D = ctx.D
    p = ctx.part("ardhamandapa-pillars", "ardhamandapa", "chola", "derived")
    side = D.v("ardhamandapa.pillar_side") / 2
    floor, ceiling = D.v("ardhamandapa.floor_z"), D.v("ardhamandapa.ceiling_z")
    s = Solid()
    for x, y in D.v("ardhamandapa.pillar_centres_xy"):
        if y < 0:  # inside the stair walls
            continue
        s.add(x - side, x + side, y - side, y + side, floor, ceiling, "granite")
        s.add(x - side * 1.4, x + side * 1.4, y - side * 1.4, y + side * 1.4, ceiling - 0.5, ceiling, "granite")
    p.solid(s)


def stair(ctx):
    D = ctx.D
    q = "stair_between_ambulatories"
    (a0, a1), (w0, w1), (b0, b1), outer = stair_x(D)
    floor = D.v(f"{q}.flight_1.z_bottom")
    mid = D.v(f"{q}.flight_1.z_top")
    upper = D.v(f"{q}.flight_2.z_top")
    bottom, turn = D.v(f"{q}.flight_1.y_bottom"), D.v(f"{q}.flight_1.y_top")
    back = D.v(f"{q}.turn_landing_y")[0]
    ceiling = D.v("ardhamandapa.ceiling_z")
    door_y, door_w = D.v(f"{q}.door_to_passage_y_centre"), D.v(f"{q}.door_to_passage_width")
    north = door_y + door_w / 2 + 0.2
    n = D.v(f"{q}.risers_total") // 2
    py = [c[1] for c in D.v("ardhamandapa.pillar_centres_xy") if c[1] < 0]
    wall_north = max(py) + D.v("ardhamandapa.pillar_side") / 2

    p = ctx.part("ambulatory-stair", "ambulatory-stair", "unknown", "approximate")
    flight(p, b0, b1, turn, bottom, "y", mid, floor, n, mat="granite", base=floor)
    flight(p, a0, a1, turn, bottom, "y", mid, upper, n, mat="granite", base=floor)
    s = Solid()
    s.add(a0, outer, back, turn, floor, mid, "granite")                    # turning landing, solid below
    s.add(w0, w1, turn, wall_north, floor, ceiling, "granite")             # dividing wall with the two pillars
    s.add(b1, outer, back, bottom, floor, ceiling, "granite")              # outer wall
    s.add(w0, w1, turn, north, upper, UPPER_WALL_TOP, "granite")           # enclosure of the stair head
    s.add(a0, w1, door_y + door_w / 2 + 0.02, north, upper, UPPER_WALL_TOP, "granite")
    p.solid(s)


def side_stairs(ctx):
    D = ctx.D
    ss = "side_stairs"
    cx = D.v(f"{ss}.door_x_centre")
    land, uz = D.v(f"{ss}.top_landing_z"), D.v(f"{ss}.upper_flight.z_bottom")
    wall = -D.v(f"{ss}.door_wall_y")
    top0, top1 = -D.v(f"{ss}.top_landing_y")[1], -D.v(f"{ss}.top_landing_y")[0]
    u0, u1 = -D.v(f"{ss}.upper_flight.y_top"), -D.v(f"{ss}.upper_flight.y_bottom")
    m0, m1 = -D.v(f"{ss}.mid_landing_y")[1], -D.v(f"{ss}.mid_landing_y")[0]
    l0, l1 = -D.v(f"{ss}.lower_flight.y_top"), -D.v(f"{ss}.lower_flight.y_bottom")
    uw, lw = D.v(f"{ss}.upper_flight.width") / 2, D.v(f"{ss}.lower_flight.width") / 2
    nu, nl = D.v(f"{ss}.upper_flight.risers"), D.v(f"{ss}.lower_flight.risers")
    half_up = D.v("main_base.mandapa_upapitha_half_width")

    for side, name in ((-1, "south"), (1, "north")):
        p = ctx.part(f"side-stair-{name}", "side-stair", "chola", "approximate")

        def span(a, b):
            return tuple(sorted((side * a, side * b)))

        def stair(x0, x1, a, b, za, zb, n, base):
            """za at distance a from the axis, zb at distance b (a < b)."""
            lo, hi = span(a, b)
            zl, zh = (za, zb) if side > 0 else (zb, za)
            flight(p, x0, x1, lo, hi, "y", zl, zh, n, base=base)
            balustrades(p, x0, x1, lo, hi, "y", zl, zh, base=base)

        p.box(cx - uw, cx + uw, *span(wall, top1), uz, land, "granite")
        stair(cx - uw, cx + uw, u0, u1, land, uz, nu, uz)
        p.box(cx - lw, cx + lw, *span(half_up, m1), 0, uz, "granite")
        stair(cx - lw, cx + lw, l0, l1, uz, 0, nl, 0.0)
        for x in (cx - uw - GUARD, cx + uw):  # landing guards
            p.box(x, x + GUARD, *span(wall, top1), land, land + 0.7, "granite", col=False)
            p.rail(x, x + GUARD, *span(wall, top1), land)
        for x in (cx - lw - GUARD, cx + lw):
            p.box(x, x + GUARD, *span(m0, m1), uz, uz + 0.7, "granite", col=False)
            p.rail(x, x + GUARD, *span(m0, m1), uz)
        for x0, x1 in ((cx - lw, cx - uw - GUARD), (cx + uw + GUARD, cx + lw)):
            p.box(x0, x1, *span(m0 - GUARD, m0), uz, uz + 0.7, "granite", col=False)
            p.rail(x0, x1, *span(m0 - GUARD, m0), uz)
