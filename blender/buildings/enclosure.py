"""Enclosure wall, two-row cloister, its corner and mid-side shrines, and the ridge Nandis."""
from lib.geom import Mesh, Solid
from lib.shapes import dome, nandi

ENTRANCE_FLOOR = 0.64
RAMP = 0.85       # collision ramp onto the cloister floor
ROOF = 3.4        # underside of the lower roof (cornice top is the sourced 3.81)
UPPER_WALL = 0.4  # the blind upper wall above the front


def rects(D):
    outer = [D.v(f"enclosure.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]
    court = [D.v(f"courtyard.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]
    return outer, court


def ring(s, a, b, z0, z1, mat):
    """Fill rectangle a, then empty rectangle b."""
    s.add(a[0], a[1], a[2], a[3], z0, z1, mat)
    s.cut(b[0], b[1], b[2], b[3], z0, z1)


def grow(r, d):
    return [r[0] - d, r[1] + d, r[2] - d, r[3] + d]


def build(ctx):
    D = ctx.D
    outer, court = rects(D)
    t = D.v("enclosure.wall_thickness")
    wall_h = D.v("enclosure.wall_total_height")
    floor = D.v("cloister.floor_z")
    cornice = D.v("cloister.cornice_z")
    upper = D.v("cloister.inner_wall_top_z")
    gap = D.v("rajarajan_gopuram.y_max")
    door_w = D.v("enclosure.side_entrances.width") / 2
    door_h = D.v("enclosure.side_entrances.height")
    doors = D.v("enclosure.side_entrances.centres_xy")

    def open_east(s):
        s.cut(court[1] - 2, outer[1] + 2, -gap, gap, 0, wall_h + 1)

    def open_doors(s):
        for x, y in doors:
            if x == 0:  # north and south
                a, b = sorted((y, y - (1 if y > 0 else -1) * t))
                s.cut(-door_w, door_w, a - 0.01, b + 0.01, floor, floor + door_h)
            else:
                s.cut(x - 0.01, x + t + 0.01, y - door_w, y + door_w, floor, floor + door_h)

    wall = ctx.part("enclosure-wall", "enclosure-wall", "chola", "approximate")
    s = Solid()
    ring(s, outer, grow(outer, -t), 0, wall_h - 0.4, "granite")
    ring(s, grow(outer, 0.2), grow(outer, -t - 0.1), wall_h - 0.4, wall_h, "granite")
    open_doors(s)
    open_east(s)
    wall.solid(s)

    plat = ctx.part("cloister-platform", "cloister", "chola", "approximate")
    inner = grow(outer, -t)
    s = Solid()
    ring(s, inner, court, 0, floor, "granite")
    ring(s, court, grow(court, -0.4), 0, floor / 2, "granite")
    open_east(s)
    plat.solid(s, col=False)
    col = Solid()
    ring(col, inner, court, 0, floor, "granite")
    open_east(col)
    plat.solid(col, vis=False)
    x0, x1, y0, y1 = court
    m = plat.col
    m.ramp(x0, x1, y0, y0 + RAMP, "y", floor, 0, "granite", base=-0.1)
    m.ramp(x0, x1, y1 - RAMP, y1, "y", 0, floor, "granite", base=-0.1)
    m.ramp(x0, x0 + RAMP, y0, y1, "x", floor, 0, "granite", base=-0.1)
    m.ramp(x1 - RAMP, x1, y0, -gap, "x", 0, floor, "granite", base=-0.1)
    m.ramp(x1 - RAMP, x1, gap, y1, "x", 0, floor, "granite", base=-0.1)
    for x, y in doors:  # steps down to the ground outside each side entrance
        if x == 0:
            d = 1 if y > 0 else -1
            a, b = sorted((y, y + d * 1.0))
            plat.col.ramp(-door_w, door_w, a, b, "y", floor if d > 0 else 0, 0 if d > 0 else floor, "granite", base=-0.1)
            for i, h in enumerate((floor * 2 / 3, floor / 3)):
                a, b = sorted((y + d * (0.2 + i * 0.4), y + d * (0.6 + i * 0.4)))
                plat.vis.box(-door_w, door_w, a, b, 0, h, "granite")
        else:
            plat.col.ramp(x - 1.0, x, y - door_w, y + door_w, "x", 0, floor, "granite", base=-0.1)
            for i, h in enumerate((floor * 2 / 3, floor / 3)):
                plat.vis.box(x - 0.6 - i * 0.4, x - 0.2 - i * 0.4, y - door_w, y + door_w, 0, h, "granite")

    roof = ctx.part("cloister-roof", "cloister", "chola", "approximate")
    s = Solid()
    ring(s, inner, grow(court, -0.35), ROOF, cornice, "granite")
    # blind upper storey everywhere except the single-storeyed north side
    front = grow(court, 0.7)
    north_cut = lambda z0, z1: s.cut(inner[0] + 5.2, inner[1] - 5.2, court[3] - 1, inner[3], z0, z1)
    ring(s, grow(front, UPPER_WALL), front, cornice, upper, "whitewash")
    north_cut(cornice, upper)
    ring(s, inner, front, upper - 0.25, upper, "granite")
    north_cut(upper - 0.25, upper)
    open_east(s)
    roof.solid(s)

    pillars(ctx, court, floor, gap)
    corner_shrines(ctx, floor, door_w, door_h)
    ridge(ctx, outer, wall_h, gap)


def pillars(ctx, court, floor, gap):
    D = ctx.D
    side = D.v("cloister.pillar_side") / 2
    top = D.v("cloister.pillar_top_z")
    spacing = D.v("cloister.pillar_spacing")
    rows = [D.v("cloister.front_row_from_edge")]
    rows.append(rows[0] + D.v("cloister.second_row_from_front_row"))
    shrines = D.v("cloister.corner_and_mid_shrines.centres_xy")
    clear = D.v("cloister.corner_and_mid_shrines.side") / 2 + 1.0  # keeps the shrine doorways clear
    x0, x1, y0, y1 = court
    for name in ("south", "north", "west", "east"):
        p = ctx.part(f"cloister-pillars-{name}", "cloister", "chola", "approximate")
        m = Mesh()
        for d in rows:
            if name in ("south", "north"):
                y = y0 - d if name == "south" else y1 + d
                a, b = x0 - d, x1 + d
                spots = [(a + i * (b - a) / round((b - a) / spacing), y) for i in range(round((b - a) / spacing) + 1)]
                beam = [(a, b, y - 0.25, y + 0.25)]
            else:
                x = x0 - d if name == "west" else x1 + d
                a, b = y0 - d, y1 + d
                n = round((b - a) / spacing)
                spots = [(x, a + i * (b - a) / n) for i in range(1, n)]
                beam = [(x - 0.25, x + 0.25, a, b)]
                if name == "east":
                    spots = [(px, py) for px, py in spots if abs(py) > gap + 0.5]
                    beam = [(x - 0.25, x + 0.25, a, -gap), (x - 0.25, x + 0.25, gap, b)]
            for px, py in spots:
                if any(abs(px - cx) < clear and abs(py - cy) < clear for cx, cy in shrines):
                    continue
                if name == "east" and abs(py) < gap + 0.5:
                    continue
                m.box(px - side * 1.4, px + side * 1.4, py - side * 1.4, py + side * 1.4, floor, floor + 0.3, "granite")
                m.box(px - side, px + side, py - side, py + side, floor + 0.3, top - 0.25, "granite")
                m.box(px - side * 1.6, px + side * 1.6, py - side * 1.6, py + side * 1.6, top - 0.25, top, "granite")
            for bx0, bx1, by0, by1 in beam:
                m.box(bx0, bx1, by0, by1, top, ROOF, "granite")
        p.add(m, col=True)


def corner_shrines(ctx, floor, door_w, door_h):
    D = ctx.D
    half = D.v("cloister.corner_and_mid_shrines.side") / 2
    height = D.v("cloister.corner_and_mid_shrines.height")
    doors = D.v("enclosure.side_entrances.centres_xy")
    p = ctx.part("cloister-shrines", "cloister-shrine", "chola", "approximate")
    for cx, cy in D.v("cloister.corner_and_mid_shrines.centres_xy"):
        s = Solid()
        s.add(cx - half, cx + half, cy - half, cy + half, floor, 5.0, "granite")
        s.add(cx - half - 0.25, cx + half + 0.25, cy - half - 0.25, cy + half + 0.25, 5.0, 5.4, "granite")
        passage = next(((x, y) for x, y in doors if abs(x - cx) < 5 and abs(y - cy) < 5), None)
        if passage:  # the middle shrines stand over the side entrances: walk through them
            if passage[0] == 0:
                s.cut(-door_w, door_w, cy - half - 1, cy + half + 1, floor, floor + door_h)
            else:
                s.cut(cx - half - 1, cx + half + 1, -door_w, door_w, floor, floor + door_h)
        p.solid(s)
        m = Mesh()
        m.box(cx - half * 0.75, cx + half * 0.75, cy - half * 0.75, cy + half * 0.75, 5.4, 6.8, "stucco")
        m.box(cx - half * 0.55, cx + half * 0.55, cy - half * 0.55, cy + half * 0.55, 6.8, 7.4, "stucco")
        dome(m, cx, cy, 7.4, half * 0.6, height - 7.4, "stucco")
        p.add(m)


def ridge(ctx, outer, top, gap):
    D = ctx.D
    spacing = D.v("enclosure.ridge_nandis_spacing")
    t = D.v("enclosure.wall_thickness")
    x0, x1, y0, y1 = outer
    runs = {"south": (x0, x1, y0 + t / 2, "x", "+y"), "north": (x0, x1, y1 - t / 2, "x", "-y"),
            "west": (y0, y1, x0 + t / 2, "y", "+x"), "east": (y0, y1, x1 - t / 2, "y", "-x")}
    for name, (a, b, at, axis, heading) in runs.items():
        p = ctx.part(f"cloister-nandis-{name}", "ridge-nandi", "chola", "approximate")
        m = Mesh()
        c = a + spacing
        while c < b - spacing:
            if not (name == "east" and abs(c) < gap + 1):
                cx, cy = (c, at) if axis == "x" else (at, c)
                nandi(m, cx, cy, top, 1.0, 0.6, 0.65, heading)
            c += spacing
        p.add(m)
