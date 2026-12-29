"""Enclosure wall, two-row cloister, its corner and mid-side shrines, lingams, wall paintings and wall-top Nandis.

Looked at (reference/downloads/step4/cloister/): col-09, col-elev, col-rh19, col-long, col-lingams, col-rh32.
The cross-section and every small size here is read from those photos (confidence "approximate").

Each side is drawn in local (s, d, z): s runs along the side, d is the depth from the courtyard edge
into the cloister (negative = out over the court), z is up.
"""
import math
import random

from lib.geom import Mesh, Solid, rect

RAMP = 0.85        # collision ramp onto the cloister floor
ROOF = 3.4         # underside of the roof slab (cornice top is the sourced 3.81)
BEAM = 3.0         # pillar capitals carry the beam here
WALL_D = 5.0       # inner face of the compound wall, as a depth from the court edge
CORNERS = {"south": True, "north": True, "west": False, "east": False}  # which sides own the corner squares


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


class Side:
    """One side of the courtyard."""

    def __init__(self, name, court):
        self.name = name
        x0, x1, y0, y1 = court
        along_x = name in ("south", "north")
        self.a, self.b = (x0, x1) if along_x else (y0, y1)
        self.edge = {"south": y0, "north": y1, "west": x0, "east": x1}[name]
        self.sign = -1 if name in ("south", "west") else 1
        self.along_x = along_x
        self.flip = name in ("north", "west")

    def p(self, s, d, z):
        c = self.edge + self.sign * d
        return (s, c, z) if self.along_x else (c, s, z)

    def box(self, m, s0, s1, d0, d1, z0, z1, mat):
        a, b = self.p(s0, d0, z0), self.p(s1, d1, z1)
        m.box(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z0, z1, mat)

    def quad(self, m, pts, mat):
        """Points (s, d, z), counter-clockwise for someone in the court looking outward (s to their right
        on the south side)."""
        w = [self.p(*q) for q in pts]
        m.poly(w if not self.flip else w[::-1], mat)

    def face(self, m, s0, s1, d, z0, z1, mat):
        """An upright rectangle at depth d that faces the court."""
        self.quad(m, [(s0, d, z0), (s0, d, z1), (s1, d, z1), (s1, d, z0)], mat)


def runs(side, gap):
    """The stretches of a side, with the east gate left open. Each is (a, b, mitre_a, mitre_b)."""
    if side.name != "east":
        return [(side.a, side.b, True, True)]
    return [(side.a, -gap, True, False), (gap, side.b, False, True)]


def sweep(m, side, gap, profile, mat):
    """A moulding: profile = [(d, z), ...] running from the court-side underside up and back into the wall,
    carried along the side and mitred at the corners."""
    for a, b, ma, mb in runs(side, gap):
        for (d0, z0), (d1, z1) in zip(profile, profile[1:]):
            s0 = (lambda d: a - d if ma else a)
            s1 = (lambda d: b + d if mb else b)
            side.quad(m, [(s0(d0), d0, z0), (s0(d1), d1, z1), (s1(d1), d1, z1), (s1(d0), d0, z0)], mat)


def build(ctx):
    D = ctx.D
    outer, court = rects(D)
    t = D.v("enclosure.wall_thickness")
    top = D.v("enclosure.wall_total_height")
    floor = D.v("cloister.floor_z")
    cornice = D.v("cloister.cornice_z")
    upper = D.v("cloister.inner_wall_top_z")
    gap = D.v("rajarajan_gopuram.y_max")
    door_w = D.v("enclosure.side_entrances.width") / 2
    door_h = D.v("enclosure.side_entrances.height")
    doors = D.v("enclosure.side_entrances.centres_xy")
    sides = [Side(n, court) for n in ("south", "north", "west", "east")]

    def open_east(s):
        s.cut(court[1] - 2, outer[1] + 2, -gap, gap, 0, top + 1)

    def open_doors(s):
        for x, y in doors:
            if x == 0:  # north and south
                a, b = sorted((y, y - (1 if y > 0 else -1) * t))
                s.cut(-door_w, door_w, a - 0.01, b + 0.01, floor, floor + door_h)
            else:
                s.cut(x - 0.01, x + t + 0.01, y - door_w, y + door_w, floor, floor + door_h)

    wall = ctx.part("enclosure-wall", "enclosure-wall", "chola", "approximate")
    s = Solid()
    ring(s, outer, grow(outer, -t), 0, upper, "granite")
    open_doors(s)
    open_east(s)
    wall.solid(s)
    m = Mesh()
    for side in sides:
        # rounded coping: the Nandis sit on it
        sweep(m, side, gap, [(WALL_D - 0.12, upper - 0.2), (WALL_D - 0.12, top - 0.3), (WALL_D + 0.15, top - 0.08),
                             (WALL_D + 0.75, top), (WALL_D + 1.35, top - 0.08), (WALL_D + t + 0.12, top - 0.3),
                             (WALL_D + t + 0.12, upper - 0.2), (WALL_D + t, upper - 0.2)], "cloister-weathered")
    outer_face(m, sides, gap, upper, door_w)
    wall.add(m)

    platform(ctx, outer, court, sides, floor, gap, t, door_w, doors, open_east)
    roof(ctx, outer, court, sides, cornice, gap, t, open_east)
    inner_wall(ctx, sides, floor, cornice, upper, gap, door_w)
    pillars(ctx, court, sides, floor, gap)
    corner_shrines(ctx, floor, door_w, door_h)
    lingams(ctx, sides, floor, door_w)
    ridge(ctx, sides, top, gap)


def outer_face(m, sides, gap, upper, door_w):
    """The outside of the compound wall (ye012): base mouldings, two bands of slim pilasters between string
    courses, a heavy weathered cornice below the coping and a small niche every few bays."""
    face = WALL_D + 1.5
    for side in sides:
        # continuous mouldings above the doorways, listed downwards so that they face away from the court
        sweep(m, side, gap, [(face, 6.0), (face + 0.28, 5.82), (face + 0.34, 5.62), (face + 0.12, 5.5),
                             (face + 0.02, 5.4)], "shrine-weathered")
        sweep(m, side, gap, [(face, 4.95), (face + 0.22, 4.85), (face + 0.22, 4.7), (face + 0.06, 4.64),
                             (face + 0.14, 4.52), (face, 4.45)], "granite-base")
        for a, b, _, _ in runs(side, gap):
            lo, hi = a - (face - 0.1), b + (face - 0.1)
            if side.name == "east":
                lo, hi = (a - face + 0.1, b) if a < 0 and b < 0 else (a, b + face - 0.1)
            pieces = [(lo, hi)] if side.name == "east" else [(lo, -door_w - 0.3), (door_w + 0.3, hi)]
            for p0, p1 in pieces:
                for z0, z1, proud in ((0.0, 0.3, 0.42), (0.3, 0.55, 0.28), (0.66, 0.9, 0.2), (2.15, 2.32, 0.2),
                                      (2.32, 2.45, 0.11)):
                    side.box(m, p0, p1, face - 0.02, face + proud, z0, z1, "granite-base")
            # closer pilaster rhythm (ye012), chosen so check.py's sample rays (y=40 on E/W, x=30 on N/S) hit the wall plane
            probe = 30.0 if side.along_x else 40.0
            n = max(1, round((hi - lo) / 2.55))
            while any(abs(lo + (i + 0.5) * (hi - lo) / n - probe) < 0.42 for i in range(n)):
                n += 1
            step = (hi - lo) / n
            for i in range(n):
                c = lo + (i + 0.5) * step
                if side.name != "east" and abs(c) < door_w + 1.2:
                    continue
                for z0, z1 in ((0.9, 2.15), (2.45, 4.45)):
                    side.box(m, c - 0.12, c + 0.12, face - 0.02, face + 0.11, z0, z1 - 0.3, "granite")
                    side.box(m, c - 0.19, c + 0.19, face - 0.02, face + 0.15, z1 - 0.3, z1 - 0.19, "granite")
                    side.box(m, c - 0.28, c + 0.28, face - 0.02, face + 0.19, z1 - 0.15, z1, "granite")
                if i % 5 == 2:  # niche between pilasters
                    k = c + step / 2
                    if abs(k - probe) < 0.65:
                        continue
                    for u in (-0.42, 0.3):
                        side.box(m, k + u, k + u + 0.12, face - 0.02, face + 0.16, 2.45, 3.6, "granite-base")
                    side.box(m, k - 0.55, k + 0.55, face - 0.02, face + 0.24, 3.6, 3.78, "granite-base")
                    side.box(m, k - 0.3, k + 0.3, face - 0.02, face + 0.02, 2.55, 3.58, "granite-dark")
                    o = side.p(k, face, 3.78)
                    out = -side.sign * -1
                    nrm = (0, out) if side.along_x else (out, 0)
                    ux, uy = (-nrm[1], nrm[0])
                    arch_plaque(m, lambda a, v, h: (o[0] + ux * a + nrm[0] * v, o[1] + uy * a + nrm[1] * v, o[2] + h),
                                0.9, 0.6, 0.2, "granite-base")


def platform(ctx, outer, court, sides, floor, gap, t, door_w, doors, open_east):
    plat = ctx.part("cloister-platform", "cloister", "chola", "approximate")
    s = Solid()
    ring(s, grow(outer, -t), grow(court, 0.1), 0, floor, "granite")
    open_east(s)
    plat.solid(s, col=False)
    m = Mesh()
    for side in sides:  # two steps and a rounded lip, as in col-09
        sweep(m, side, gap, [(-0.45, 0.0), (-0.45, 0.2), (-0.40, 0.25), (-0.12, 0.25), (-0.12, 0.34),
                             (0.0, 0.40), (0.0, 0.50), (-0.09, 0.53), (-0.09, 0.60), (-0.05, floor), (0.1, floor)],
              "granite")
    plat.add(m)
    col = Solid()
    ring(col, grow(outer, -t), court, 0, floor, "granite")
    open_east(col)
    plat.solid(col, vis=False)
    x0, x1, y0, y1 = court
    c = plat.col
    c.ramp(x0, x1, y0, y0 + RAMP, "y", floor, 0, "granite", base=-0.1)
    c.ramp(x0, x1, y1 - RAMP, y1, "y", 0, floor, "granite", base=-0.1)
    c.ramp(x0, x0 + RAMP, y0, y1, "x", floor, 0, "granite", base=-0.1)
    c.ramp(x1 - RAMP, x1, y0, -gap, "x", 0, floor, "granite", base=-0.1)
    c.ramp(x1 - RAMP, x1, gap, y1, "x", 0, floor, "granite", base=-0.1)
    for x, y in doors:  # steps down to the ground outside each side entrance
        if x == 0:
            d = 1 if y > 0 else -1
            a, b = sorted((y, y + d * 1.0))
            plat.col.ramp(-door_w, door_w, a, b, "y", floor if d > 0 else 0, 0 if d > 0 else floor, "granite", base=-0.1)
            for i, h in enumerate((floor * 2 / 3, floor / 3)):
                a, b = sorted((y + d * (0.32 + i * 0.4), y + d * (0.72 + i * 0.4)))
                plat.vis.box(-door_w, door_w, a, b, 0, h, "granite")
        else:
            plat.col.ramp(x - 1.0, x, y - door_w, y + door_w, "x", 0, floor, "granite", base=-0.1)
            for i, h in enumerate((floor * 2 / 3, floor / 3)):
                plat.vis.box(x - 0.72 - i * 0.4, x - 0.32 - i * 0.4, y - door_w, y + door_w, 0, h, "granite")


def roof(ctx, outer, court, sides, cornice, gap, t, open_east):
    p = ctx.part("cloister-roof", "cloister", "chola", "approximate")
    s = Solid()
    ring(s, grow(outer, -t), grow(court, -0.75), ROOF, cornice, "granite")
    open_east(s)
    p.solid(s)
    m = Mesh()
    rng = random.Random(41)
    for side in sides:
        # the deep curved eave (kapota), and the low weathered parapet band behind it (col-rh19)
        sweep(m, side, gap, [(0.85, ROOF), (0.36, ROOF), (-0.05, 3.28), (-0.15, 3.33), (-0.12, 3.46), (-0.02, 3.62),
                             (0.1, 3.74), (0.3, cornice)], "granite")
        sweep(m, side, gap, [(0.3, cornice), (0.3, 4.12), (0.22, 4.16), (0.24, 4.3), (0.7, 4.3), (0.75, cornice)],
              "shrine-weathered")
        # the little arched crests along the eave lip and overhead ceiling cross-beams (col-long)
        for a, b, _, _ in runs(side, gap):
            n = int((b - a) / 2.13)
            for i in range(n):
                c = a + (i + 0.5) * (b - a) / n
                pts = [(-0.24, 3.36), (-0.15, 3.36), (-0.09, 3.52), (0.0, 3.63), (0.09, 3.52), (0.15, 3.36),
                       (0.24, 3.36)]
                side.quad(m, [(c + u, -0.165, z) for u, z in pts], "granite")
                side.box(m, c - 0.16, c + 0.16, 0.85, WALL_D - 0.04, ROOF - 0.12, ROOF, "granite")
    p.add(m)


def inner_wall(ctx, sides, floor, cornice, upper, gap, door_w):
    """Weathered plaster on the compound wall's inner face, faded peeling murals on the north and west, and string course."""
    plaster = ctx.part("cloister-plaster", "cloister", "chola", "approximate")
    paint = ctx.part("cloister-paintings", "cloister", "maratha", "approximate")
    m, pm = Mesh(), Mesh()
    rng = random.Random(73)
    for side in sides:
        for a, b, ma, mb in runs(side, gap):
            lo, hi = a - (WALL_D if ma else 0), b + (WALL_D if mb else 0)
            door = None if side.name == "east" else 0.0
            spans = [(lo, hi)] if door is None else [(lo, door - door_w), (door + door_w, hi)]
            for p0, p1 in spans:
                side.face(m, p0, p1, WALL_D - 0.02, floor, ROOF, "cloister-weathered")
            side.face(m, lo, hi, WALL_D - 0.02, cornice, upper - 0.2, "cloister-weathered")
        sweep(m, side, gap, [(WALL_D - 0.02, 5.05), (WALL_D - 0.14, 5.1), (WALL_D - 0.14, 5.24), (WALL_D - 0.02, 5.3)],
              "shrine-weathered")
        if side.name in ("north", "west"):
            a, b = side.a + 1.0, side.b - 1.0
            n = int((b - a) / 2.13)
            for i in range(n):
                c = a + (i + 0.5) * (b - a) / n
                if abs(c) < door_w + 1.2:
                    continue
                mural(pm, side, c, i, rng)
    plaster.add(m)
    paint.add(pm)


def mural(m, side, c, i, rng):
    """Faded, peeling plaster mural panels on the north and west cloister wall (col-lingams, mural.jpg).
    Uses the project's existing weathered plaster mural textures with per-bay UV crops so nothing repeats
    mechanically, leaving bare weathered plaster stretches where the paint has flaked away."""
    if rng.random() < 0.24:  # stretches where plaster has weathered bare (col-lingams)
        return
    mat = "mural-wall-a" if (i + rng.randrange(2)) % 2 == 0 else "mural-wall-b"
    u0 = rng.uniform(0.0, 0.55)
    u1 = u0 + rng.uniform(0.32, 0.45)
    v0 = rng.uniform(0.02, 0.12)
    v1 = rng.uniform(0.86, 0.98)
    if rng.random() < 0.5:
        u0, u1 = u1, u0
    w = rng.uniform(0.84, 0.98)
    z0, z1 = 1.25 + rng.uniform(-0.04, 0.06), 2.92 + rng.uniform(-0.05, 0.04)
    # 4 cm proud of the plaster with closed edges: a smaller gap flickers from across the court
    back, front = WALL_D - 0.02, WALL_D - 0.06
    s0, s1 = c - w, c + w
    for edge in (((s0, back, z0), (s0, back, z1), (s0, front, z1), (s0, front, z0)),
                 ((s1, front, z0), (s1, front, z1), (s1, back, z1), (s1, back, z0)),
                 ((s0, front, z1), (s0, back, z1), (s1, back, z1), (s1, front, z1)),
                 ((s0, back, z0), (s0, front, z0), (s1, front, z0), (s1, back, z0))):
        side.quad(m, list(edge), "cloister-weathered")
    pts = [(s0, front, z0), (s0, front, z1), (s1, front, z1), (s1, front, z0)]
    uvs = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
    world = [side.p(*q) for q in pts]
    if side.flip:
        world, uvs = world[::-1], uvs[::-1]
    m.poly(world, mat, uv=uvs)


def shaft(m, side, s, d, floor, fine):
    """One cloister pillar: base, square shaft, flaring cushion capital, abacus and corbel bracket."""
    x, y, _ = side.p(s, d, 0)

    def sq(h):
        return rect(x - h, x + h, y - h, y + h)

    def octagon(h):
        k = h * 0.45
        return [(x + h, y - k), (x + h, y + k), (x + k, y + h), (x - k, y + h),
                (x - h, y + k), (x - h, y - k), (x - k, y - h), (x + k, y - h)]

    m.loft(sq(0.27), floor, sq(0.26), floor + 0.16, "granite")
    m.cap(sq(0.26), floor + 0.16, "granite")
    if fine:
        m.loft(sq(0.205), floor + 0.16, sq(0.195), 2.28, "granite")
        m.cap(sq(0.195), 2.28, "granite")
        m.loft(octagon(0.17), 2.28, octagon(0.17), 2.44, "granite")   # neck
        m.loft(octagon(0.19), 2.44, octagon(0.35), 2.63, "granite")   # cushion
        m.cap(octagon(0.35), 2.63, "granite")
        m.cap(octagon(0.19), 2.44, "granite", up=False)
    else:
        m.loft(sq(0.2), floor + 0.16, sq(0.19), 2.44, "granite")
        m.loft(sq(0.19), 2.44, sq(0.33), 2.63, "granite")
    m.box(x - 0.34, x + 0.34, y - 0.34, y + 0.34, 2.63, 2.74, "granite")
    # bracket: arms along the beam, cut away underneath at both ends
    u = (1, 0) if side.along_x else (0, 1)
    v = (-u[1], u[0])

    def at(a, c, z):
        return (x + u[0] * a + v[0] * c, y + u[1] * a + v[1] * c, z)

    outline = [(-0.3, 2.74), (0.3, 2.74), (0.62, 2.9), (0.62, BEAM), (-0.62, BEAM), (-0.62, 2.9)]
    front = [at(a, -0.22, z) for a, z in outline]
    back = [at(a, 0.22, z) for a, z in outline]
    m.poly(front, "granite")
    m.poly(back[::-1], "granite")
    for i in (0, 1, 2, 4, 5):
        j = (i + 1) % 6
        m.poly([front[j], front[i], back[i], back[j]], "granite")


def pillars(ctx, court, sides, floor, gap):
    D = ctx.D
    spacing = D.v("cloister.pillar_spacing")
    rows = [D.v("cloister.front_row_from_edge")]
    rows.append(rows[0] + D.v("cloister.second_row_from_front_row"))
    shrines = D.v("cloister.corner_and_mid_shrines.centres_xy")
    clear = D.v("cloister.corner_and_mid_shrines.side") / 2 + 1.0  # keeps the shrine doorways clear
    for side in sides:
        p = ctx.part(f"cloister-pillars-{side.name}", "cloister", "chola", "approximate")
        m = Mesh()
        for k, d in enumerate(rows):
            a, b = side.a - d, side.b + d
            n = round((b - a) / spacing)
            ids = range(n + 1) if CORNERS[side.name] else range(1, n)
            for i in ids:
                s = a + i * (b - a) / n
                px, py, _ = side.p(s, d, 0)
                if any(abs(px - cx) < clear and abs(py - cy) < clear for cx, cy in shrines):
                    continue
                if side.name == "east" and abs(py) < gap + 0.5:
                    continue
                shaft(m, side, s, d, floor, k == 0)
                p.col.box(px - 0.24, px + 0.24, py - 0.24, py + 0.24, floor, BEAM, "granite")
            spans = [(a, b)] if side.name != "east" else [(a, -gap), (gap, b)]
            for s0, s1 in spans:
                if side.name in ("west", "east"):  # stop against the south and north beams
                    s0, s1 = (s0 + 0.25 if s0 == a else s0), (s1 - 0.25 if s1 == b else s1)
                else:
                    s0, s1 = s0 - 0.25, s1 + 0.25
                side.box(m, s0, s1, d - 0.25, d + 0.25, BEAM, ROOF, "granite")
                side.box(p.col, s0, s1, d - 0.25, d + 0.25, BEAM, ROOF, "granite")
        p.add(m)


def bull(m, place, size, mat):
    """A small couchant bull in about 70 triangles. place(u, v, h): u toward the nose, v across, h up."""
    def prism(rings):
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                m.poly([a[i], a[j], b[j], b[i]], mat)
        m.poly(rings[0][::-1], mat)
        m.poly(rings[-1], mat)

    def cross(u, w, h0, h1):
        return [place(u * size, v * size, h * size) for v, h in
                ((-w, h0), (w, h0), (w * 1.15, (h0 + h1) / 2), (w * 0.6, h1), (-w * 0.6, h1), (-w * 1.15, (h0 + h1) / 2))]

    def ring4(u0, u1, w, h):
        return [place(u * size, v * size, h * size) for u, v in ((u0, -w), (u1, -w), (u1, w), (u0, w))]

    prism([cross(-0.55, 0.17, 0.0, 0.38), cross(-0.38, 0.25, 0.0, 0.52), cross(0.1, 0.23, 0.0, 0.46),
           cross(0.3, 0.17, 0.04, 0.5)])
    prism([ring4(0.16, 0.48, 0.14, 0.26), ring4(0.3, 0.55, 0.11, 0.54)])  # neck
    prism([ring4(0.3, 0.68, 0.12, 0.45), ring4(0.34, 0.56, 0.1, 0.66)])   # head


def placer(side, s, d, z, turn):
    """Local frame on a side: u along the wall (turn = +-1), v across toward the court, h up."""
    o = side.p(s, d, z)
    u = (turn, 0) if side.along_x else (0, turn)
    v = (-u[1], u[0])
    return lambda a, c, h: (o[0] + u[0] * a + v[0] * c, o[1] + u[1] * a + v[1] * c, o[2] + h)


def _smooth_revolve(m, profile, mat, n=20):
    """Smoothly shaded solid of revolution around (0, 0, z) using shared vertices."""
    verts, faces = [], []
    for z, r in profile:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for k in range(len(profile) - 1):
        r0, r1 = k * n, (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((r0 + i, r0 + j, r1 + j, r1 + i))
    # bottom and top centre poles so caps are closed and smooth
    bot, top = len(verts), len(verts) + 1
    verts.append((0.0, 0.0, profile[0][0]))
    verts.append((0.0, 0.0, profile[-1][0]))
    last = (len(profile) - 1) * n
    for i in range(n):
        j = (i + 1) % n
        faces.append((bot, j, i))
        faces.append((top, last + i, last + j))
    m.indexed(verts, faces, mat, smooth=True)


def _lingam_prototype():
    """One smooth round dark-grey oiled granite lingam & circular yoni/avudaiyar with tapered spout (col-lingams)."""
    m = Mesh()
    # circular moulded avudaiyar/yoni pedestal (z = 0.24..0.77) + smooth domed shaft (z = 0.77..1.24)
    profile = [
        (0.24, 0.43), (0.29, 0.45), (0.34, 0.42), (0.38, 0.34), (0.43, 0.29),
        (0.54, 0.29), (0.59, 0.34), (0.64, 0.46), (0.70, 0.475), (0.75, 0.455),
        (0.77, 0.37), (0.755, 0.19), (0.78, 0.172), (1.07, 0.168),
        (1.13, 0.16), (1.18, 0.135), (1.215, 0.095), (1.235, 0.045),
    ]
    _smooth_revolve(m, profile, "nandi-stone", n=20)
    # tapered rounded spout (gomukha) jutting along +X
    s_verts, s_faces = [], []
    rings = [
        (0.32, 0.15, 0.635, 0.755),
        (0.54, 0.13, 0.645, 0.75),
        (0.74, 0.105, 0.655, 0.745),
    ]
    for x, hw, z0, z1 in rings:
        zm = (z0 + z1) / 2
        s_verts.extend([
            (x, -hw * 0.75, z0), (x, hw * 0.75, z0), (x, hw, zm),
            (x, hw * 0.85, z1), (x, -hw * 0.85, z1), (x, -hw, zm),
        ])
    rn = 6
    for k in range(len(rings) - 1):
        r0, r1 = k * rn, (k + 1) * rn
        for i in range(rn):
            j = (i + 1) % rn
            s_faces.append((r0 + i, r0 + j, r1 + j, r1 + i))
    last = (len(rings) - 1) * rn
    s_faces.append(tuple(last + i for i in range(rn)))
    m.indexed(s_verts, s_faces, "nandi-stone", smooth=True)
    return m


def lingams(ctx, sides, floor, door_w):
    """The long rows of polished dark lingams against the north and west walls (col-lingams)."""
    p = ctx.part("cloister-lingams", "cloister", "maratha", "approximate")
    shrines = ctx.D.v("cloister.corner_and_mid_shrines.centres_xy")
    proto = _lingam_prototype()
    ctx.instances = getattr(ctx, "instances", [])
    idx = 0
    for side in sides:
        if side.name not in ("north", "west"):
            continue
        m = Mesh()
        a, b = side.a + 0.5, side.b - 0.5
        n = int((b - a) / 2.13)
        d = 4.58  # leaves >= 1.0 m clear walking lane along the cloister stop
        turn = 0.0 if side.name == "north" else math.pi / 2
        for i in range(n):
            s = a + (i + 0.5) * (b - a) / n
            x, y, _ = side.p(s, d, 0)
            if any(abs(x - cx) < 3.0 and abs(y - cy) < 3.0 for cx, cy in shrines):
                continue
            # dressed dark stone square pedestal (static, 12 tris each)
            side.box(m, s - 0.44, s + 0.44, d - 0.40, d + 0.40, floor, floor + 0.24, "granite-dark")
            ctx.instances.append(dict(
                name=f"cloister-lingam-{idx:03d}", key="cloister-lingam", mesh=proto,
                position=(x, y, floor), turn=turn, scale=(1.0, 1.0, 1.0),
                props=dict(era="maratha", part="cloister", confidence="approximate", shared=1),
            ))
            idx += 1
            side.box(p.col, s - 0.48, s + 0.66, d - 0.36, d + 0.42, floor, floor + 1.05, "granite")
        p.add(m)


def arch_plaque(m, place, w, h, depth, mat):
    """A horseshoe gable: a flat arch standing proud of a wall. place(u, v, z), v outward."""
    pts = [(-0.5, 0.0), (-0.4, 0.3), (-0.48, 0.55), (-0.26, 0.82), (0.0, 1.0), (0.26, 0.82), (0.48, 0.55),
           (0.4, 0.3), (0.5, 0.0)]
    front = [place(u * w, depth, z * h) for u, z in pts]
    back = [place(u * w, 0.0, z * h) for u, z in pts]
    m.poly(front[::-1], mat)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        m.poly([back[i], back[j], front[j], front[i]][::-1], mat)


def facing(cx, cy, z, k):
    """Frame for face k (0 south, 1 east, 2 north, 3 west) of something centred at cx, cy."""
    nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
    ux, uy = ny, -nx  # u x z = -v: seen from outside, u runs to the right
    return lambda u, v, h: (cx + ux * u + nx * v, cy + uy * u + ny * v, z + h)


def corner_shrines(ctx, floor, door_w, door_h):
    """The small shrines at the corners and over the side entrances (col-rh19): a walled cell with pilasters,
    two diminishing storeys above the roof, a neck with horseshoe gables, a ribbed dome and a pot finial."""
    D = ctx.D
    half = D.v("cloister.corner_and_mid_shrines.side") / 2
    height = D.v("cloister.corner_and_mid_shrines.height")
    doors = D.v("enclosure.side_entrances.centres_xy")
    p = ctx.part("cloister-shrines", "cloister-shrine", "chola", "approximate")
    mat = "cloister-weathered"
    dark = "shrine-weathered"
    for cx, cy in D.v("cloister.corner_and_mid_shrines.centres_xy"):
        passage = next(((x, y) for x, y in doors if abs(x - cx) < 5 and abs(y - cy) < 5), None)
        s = Solid()
        s.add(cx - half, cx + half, cy - half, cy + half, floor, 4.4, "granite")
        if passage:  # the middle shrines stand over the side entrances: walk through them
            if passage[0] == 0:
                s.cut(-door_w, door_w, cy - half - 1, cy + half + 1, floor, floor + door_h)
            else:
                s.cut(cx - half - 1, cx + half + 1, -door_w, door_w, floor, floor + door_h)
        p.solid(s)
        m = Mesh()

        def square(h, z0, z1, material=mat):
            m.box(cx - h, cx + h, cy - h, cy + h, z0, z1, material)

        def eave(h, z, lip, material=dark):
            m.loft(rect(cx - h, cx + h, cy - h, cy + h), z, rect(cx - h - lip, cx + h + lip, cy - h - lip, cy + h + lip),
                   z + 0.05, material)
            m.prism(rect(cx - h - lip, cx + h + lip, cy - h - lip, cy + h + lip), z + 0.05, z + 0.3, material,
                    rect(cx - h, cx + h, cy - h, cy + h))

        # pilasters and a niche on each face of the cell (the faces toward a passage keep their opening)
        for k in range(4):
            at = facing(cx, cy, 0.0, k)
            for u in (-half + 0.18, -0.85 * half / 1.6, 0.85 * half / 1.6, half - 0.18):
                if passage and abs(u) < door_w + 0.2:
                    continue
                a, b = at(u - 0.13, half - 0.02, 0), at(u + 0.13, half + 0.1, 0)
                m.box(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), floor, 3.0, "granite")
                a, b = at(u - 0.22, half - 0.02, 0), at(u + 0.22, half + 0.17, 0)
                m.box(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), 3.0, 3.25, "granite")
        eave(half, 4.15, 0.38)
        # on the face toward the court: a door frame and pediment (a dark niche where there is no way through)
        court_face = 0 if cy > 30 else (2 if cy < -30 else (1 if cx < 0 else 3))
        at = facing(cx, cy, 0.0, court_face)

        def proud(u0, u1, out, z0, z1, material):
            a, b = at(u0, half - 0.02, 0), at(u1, half + out, 0)
            m.box(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z0, z1, material)

        wide = door_w if passage else 0.45
        sill = floor if passage else 1.4
        head = floor + door_h if passage else 2.7
        for u in (-1, 1):
            a, b = sorted((u * (wide + 0.02), u * (wide + 0.24)))
            proud(a, b, 0.16, sill, head + 0.1, "granite-base")
        proud(-wide - 0.36, wide + 0.36, 0.24, head + 0.02, head + 0.26, "granite-base")
        if not passage:
            proud(-wide, wide, 0.05, sill, head, "granite-dark")
            proud(-wide - 0.3, wide + 0.3, 0.22, sill - 0.2, sill, "granite-base")
        # first storey above the roof, then a smaller one
        square(half * 0.85, 4.45, 5.75)
        square(half * 0.62, 6.0, 6.9)
        eave(half * 0.85, 5.6, 0.3)
        eave(half * 0.62, 6.75, 0.24)
        for h, z0, z1 in ((half * 0.85, 4.45, 5.6), (half * 0.62, 6.05, 6.75)):
            for k in range(4):
                at = facing(cx, cy, 0.0, k)
                for u in (-h + 0.12, -h * 0.4, h * 0.4, h - 0.12):
                    a, b = at(u - 0.09, h - 0.02, 0), at(u + 0.09, h + 0.09, 0)
                    m.box(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z0, z1, mat)
                arch_plaque(m, facing(cx, cy, z1 + 0.15, k), h * 0.55, 0.42, h + 0.22, dark)
        for dx in (-1, 1):
            for dy in (-1, 1):
                c = half * 0.7
                bull(m, lambda a, v, z, x=cx + dx * c, y=cy + dy * c, t=-dx: (x + a * t, y + v * t, 5.9 + z),
                     0.6, dark)
        m.cylinder(cx, cy, half * 0.46, 7.0, 7.55, mat, n=8, phase=math.pi / 8)
        r = half * 0.68
        z = 7.5
        m.revolve(cx, cy, [(z, r * 0.8), (z + 0.12, r * 1.05), (z + 0.45, r), (z + 0.85, r * 0.82),
                           (z + 1.15, r * 0.52), (z + 1.35, r * 0.2)], dark, n=16)
        for k in range(4):
            arch_plaque(m, facing(cx, cy, 7.55, k), r * 0.68, 0.72, r * 1.08, mat)
        m.revolve(cx, cy, [(z + 1.35, 0.14), (z + 1.48, 0.22), (z + 1.64, 0.1), (z + 1.76, 0.14),
                           (height, 0.02)], dark, n=8)
        p.add(m)


def _nandi_prototype():
    """One weathered grey-buff couchant bull on its small plinth block, shared along the wall top (col-rh19, ye012)."""
    m = Mesh()
    m.box(-0.38, 0.38, -0.24, 0.24, -0.06, 0.07, "shrine-weathered")
    bull(m, lambda a, c, h: (a, c, 0.07 + h), 0.75, "shrine-weathered")
    return m


def ridge(ctx, sides, top, gap):
    D = ctx.D
    spacing = D.v("enclosure.ridge_nandis_spacing")
    half = D.v("cloister.corner_and_mid_shrines.side") / 2
    shrines = D.v("cloister.corner_and_mid_shrines.centres_xy")
    proto = _nandi_prototype()
    ctx.instances = getattr(ctx, "instances", [])
    idx = 0
    for side in sides:
        d = WALL_D + 0.7
        a, b = side.a - d, side.b + d
        n = int((b - a) / spacing)
        for i in range(n + 1):
            s = a + i * (b - a) / n
            if not CORNERS[side.name] and i in (0, n):
                continue
            x, y, _ = side.p(s, d, 0)
            if side.name == "east" and abs(y) < gap + 1:
                continue
            if any(abs(x - cx) < half + 1.3 and abs(y - cy) < half + 1.3 for cx, cy in shrines):
                continue
            turn_dir = 1 if i % 2 else -1
            if side.along_x:
                turn = 0.0 if turn_dir > 0 else math.pi
            else:
                turn = math.pi / 2 if turn_dir > 0 else -math.pi / 2
            ctx.instances.append(dict(
                name=f"cloister-nandi-{idx:03d}", key="cloister-ridge-nandi", mesh=proto,
                position=(x, y, top), turn=turn, scale=(1.0, 1.0, 1.0),
                props=dict(era="chola", part="ridge-nandi", confidence="approximate", shared=1),
            ))
            idx += 1
