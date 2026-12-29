"""Subsidiary shrines from one plain template, plus the Dakshinamurti shrine against the vimana.

Template frame: u runs from the back of the footprint toward the side it faces, v across it.
Plan: stone plinth, cella with a door at the back, pillared hall in front, stair at the front.
"""
from lib.geom import Mesh, Solid
from lib.shapes import GUARD, balustrades, dome, flight

CELLA_WALL = 0.8
CELLA_DOOR_HEIGHT = 2.7


class Frame:
    def __init__(self, rect, faces):
        self.x0, self.x1, self.y0, self.y1 = rect
        self.faces = faces
        along_x = faces in ("east", "west")
        self.L = (self.x1 - self.x0) if along_x else (self.y1 - self.y0)
        self.W = (self.y1 - self.y0) if along_x else (self.x1 - self.x0)

    def box(self, u0, u1, v0, v1):
        """(x0, x1, y0, y1) for a local rectangle; v is measured from the centre line."""
        cx, cy = (self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2
        if self.faces == "east":
            return self.x0 + u0, self.x0 + u1, cy + v0, cy + v1
        if self.faces == "west":
            return self.x1 - u1, self.x1 - u0, cy - v1, cy - v0
        if self.faces == "north":
            return cx - v1, cx - v0, self.y0 + u0, self.y0 + u1
        return cx + v0, cx + v1, self.y1 - u1, self.y1 - u0

    def flight(self, part, u0, u1, v0, v1, z_back, z_front, risers):
        """Stair running along u: z_back at u0, z_front at u1."""
        x0, x1, y0, y1 = self.box(u0, u1, v0, v1)
        axis = "x" if self.faces in ("east", "west") else "y"
        rising = self.faces in ("east", "north")  # u grows with the world axis
        za, zb = (z_back, z_front) if rising else (z_front, z_back)
        flight(part, x0, x1, y0, y1, axis, za, zb, risers, base=0.0)
        balustrades(part, x0, x1, y0, y1, axis, za, zb, base=0.0)


def shrine(ctx, key, faces, era, *, floor, roof, height, door, side=None, centre=None, tiers=1, hall_pillars=None):
    D = ctx.D
    rect = [D.v(f"subsidiary_shrines.{key}.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]
    f = Frame(rect, faces)
    name = key.replace("_", "-")
    p = ctx.part(f"{name}-shrine", f"{name}-shrine", era, "approximate")
    side = side or min(f.W * 0.72, f.L * 0.45, 7.0)
    stair_len = max(1.2, floor * 1.5)
    stair_half = min(1.5, f.W * 0.3)
    deck = f.L - stair_len
    if centre is None:
        cu = side / 2 + 0.3
    else:
        cx, cy = centre
        cu = {"east": cx - f.x0, "west": f.x1 - cx, "north": cy - f.y0, "south": f.y1 - cy}[faces]
    c0, c1 = cu - side / 2, cu + side / 2
    half_w = f.W / 2

    s = Solid()
    s.add(*f.box(0, deck, -half_w, half_w), 0, floor, "granite")
    # cella
    top = max(roof, floor + CELLA_DOOR_HEIGHT + 0.5)
    s.add(*f.box(c0, c1, -side / 2, side / 2), floor, top, "granite")
    s.cut(*f.box(c0 + CELLA_WALL, c1 - CELLA_WALL, -side / 2 + CELLA_WALL, side / 2 - CELLA_WALL), floor, top - 0.5)
    s.cut(*f.box(c1 - CELLA_WALL - 0.01, c1 + 0.01, -door / 2, door / 2), floor, floor + CELLA_DOOR_HEIGHT)
    s.add(*f.box(c0 - 0.3, c1 + 0.3, -side / 2 - 0.3, side / 2 + 0.3), top - 0.4, top, "granite")
    # hall in front of the cella
    hall_end = deck - 0.5
    if hall_end - c1 > 1.6:
        hw = min(half_w - 0.4, side / 2 + 0.6)
        n = max(1, int((hall_end - c1) / 3.0))
        spots = [c1 + (hall_end - c1) * (i + 1) / n - 0.25 for i in range(n)]
        if hall_pillars == 4:
            spots = [c1 + (hall_end - c1) * 0.45, hall_end - 0.25]
        for u in spots:
            for v in (-hw + 0.25, hw - 0.25) if hw < 3.5 else (-hw + 0.25, -stair_half - 0.3, stair_half + 0.3, hw - 0.25):
                s.add(*f.box(u - 0.22, u + 0.22, v - 0.22, v + 0.22), floor, top - 0.4, "granite")
        s.add(*f.box(c1, hall_end + 0.2, -hw - 0.2, hw + 0.2), top - 0.4, top, "granite")
    p.solid(s)

    risers = max(3, round(floor / 0.2))
    f.flight(p, deck, f.L, -stair_half, stair_half, floor, 0.0, risers)
    if floor > 0.7:  # guards round the plinth, open at the stair head
        for u0, u1, v0, v1 in ((0, deck, -half_w, -half_w + GUARD), (0, deck, half_w - GUARD, half_w), (0, GUARD, -half_w, half_w),
                               (deck - GUARD, deck, -half_w, -stair_half - GUARD), (deck - GUARD, deck, stair_half + GUARD, half_w)):
            p.rail(*f.box(u0, u1, v0, v1), floor, height=1.0)

    # tower over the cella
    m = Mesh()
    tx0, tx1, ty0, ty1 = f.box(c0, c1, -side / 2, side / 2)
    cx, cy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
    body = (height - top) * 0.55
    half, z = side / 2 - 0.1, top
    for i in range(tiers):
        h = body / tiers
        m.box(cx - half + 0.35, cx + half - 0.35, cy - half + 0.35, cy + half - 0.35, z, z + h * 0.75, "stucco")
        m.box(cx - half, cx + half, cy - half, cy + half, z + h * 0.75, z + h, "stucco")
        z += h
        half *= 0.8
    m.cylinder(cx, cy, half * 0.6, z, z + (height - z) * 0.25, "stucco", n=8)
    dome(m, cx, cy, z + (height - z) * 0.25, half * 0.85, (height - z) * 0.75, "stucco")
    p.add(m, col=True)
    # a plain form inside the cella
    u = c0 + CELLA_WALL + 0.6
    p.box(*f.box(u - 0.4, u + 0.4, -0.4, 0.4), floor, floor + 0.5, "granite-dark")
    p.box(*f.box(u - 0.2, u + 0.2, -0.2, 0.2), floor + 0.5, floor + 1.4, "granite-dark")
    return f, p


def build(ctx):
    D = ctx.D
    s = "subsidiary_shrines"
    v = lambda k: D.v(f"{s}.{k}")

    shrine(ctx, "amman", "south", "pandya", floor=v("amman.floor_z"), roof=v("amman.roof_z"), height=v("amman.vimana_height"),
           door=v("amman.door_width"), side=v("amman.vimana_side"), centre=v("amman.vimana_centre"))
    f, p = shrine(ctx, "subrahmanya", "east", "nayaka", floor=v("subrahmanya.floor_z"), roof=v("subrahmanya.roof_z"),
                  height=v("subrahmanya.vimana_height"), door=1.8, side=v("subrahmanya.vimana_side"),
                  centre=v("subrahmanya.vimana_centre"), tiers=v("subrahmanya.vimana_tiers"))
    shrine(ctx, "chandikeshvara", "south", "chola", floor=v("chandikeshvara.floor_z"), roof=5.0,
           height=v("chandikeshvara.height"), door=1.2, tiers=v("chandikeshvara.tiers"))
    shrine(ctx, "ganesha", "east", "maratha", floor=v("ganesha.floor_z"), roof=4.6, height=v("ganesha.height"), door=1.4,
           tiers=v("ganesha.tiers"), hall_pillars=v("ganesha.hall_pillars"))
    shrine(ctx, "karuvurar", "east", "modern", floor=v("karuvurar.floor_z"), roof=3.6, height=v("karuvurar.height"), door=1.2)
    shrine(ctx, "nataraja_mandapa", "south", "maratha", floor=v("nataraja_mandapa.floor_z"), roof=4.4,
           height=v("nataraja_mandapa.height"), door=1.8)
    shrine(ctx, "varahi", "north", "modern", floor=0.45, roof=2.4, height=v("varahi.height"), door=1.2, side=2.8)
    dakshinamurti(ctx)


def dakshinamurti(ctx):
    D = ctx.D
    k = "dakshinamurti_shrine"
    x0, x1, y0, y1 = (D.v(f"{k}.{a}") for a in ("x_min", "x_max", "y_min", "y_max"))
    floor, height = D.v(f"{k}.floor_z"), D.v(f"{k}.height")
    s0, s1 = D.v(f"{k}.stair_y")
    width, steps = D.v(f"{k}.stair_width"), D.v(f"{k}.steps")
    cx = (x0 + x1) / 2
    p = ctx.part("dakshinamurti-shrine", "dakshinamurti-shrine", "maratha", "approximate")
    s = Solid()
    s.add(x0, x1, y0, y1, 0, floor, "granite")
    top = floor + height * 0.65
    s.add(x0, x1, y0, y1, floor, top, "stucco")
    s.cut(x0 + 0.3, x1 - 0.3, y0 + 1.3, y1 - 0.4, floor, top - 0.35)
    s.cut(cx - 0.65, cx + 0.65, y0 - 0.01, y0 + 1.31, floor, floor + 2.3)
    s.add(x0 - 0.2, x1 + 0.2, y0 - 0.2, y1, top - 0.25, top, "stucco")
    p.solid(s)
    flight(p, cx - width / 2, cx + width / 2, s0, s1, "y", 0.0, floor, steps, base=0.0)
    balustrades(p, cx - width / 2, cx + width / 2, s0, s1, "y", 0.0, floor, base=0.0)
    m = Mesh()
    dome(m, cx, (y0 + y1) / 2, top, 1.1, floor + height - top, "stucco")
    p.add(m)
