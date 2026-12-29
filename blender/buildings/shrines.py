"""The smaller shrines of the court, each with its own plan, walls, roof and tower.

Footprints and heights come from dimensions.json. Wall, pillar and roof ornament is approximate.
Frames: u runs from the back of a shrine toward the side it faces, v across it (negative = right hand
of a person inside looking out, matching Frame.box).
"""
import math

from buildings.tower_crown import bull
from lib.carvings import figures, kudu
from lib.geom import Mesh, Solid
from lib.shapes import GUARD, balustrades, flight

STONE, CARVED, DARK = "granite", "granite-tier", "granite-dark"
BUFF, WORN = "shrine-buff", "shrine-weathered"
WALL = 0.6
DOOR_H = 2.7


# ---------------------------------------------------------------- frames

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

    def side(self, v_sign):
        """World name of the side of the building towards +v or -v."""
        a = self.box(0, 1, 0, 0)
        b = self.box(0, 1, v_sign, v_sign)
        dx, dy = b[0] - a[0], b[2] - a[2]
        if abs(dx) > abs(dy):
            return "east" if dx > 0 else "west"
        return "north" if dy > 0 else "south"


def flight_to(part, side, edge, a0, a1, floor, run, mat=STONE, rails=True):
    """A stair climbing to `floor` against the wall line `edge` on the given side, spanning a0..a1 along it."""
    risers = max(3, round(floor / 0.21))
    if side in ("east", "west"):
        x0, x1 = (edge, edge + run) if side == "east" else (edge - run, edge)
        y0, y1, axis = a0, a1, "x"
    else:
        y0, y1 = (edge, edge + run) if side == "north" else (edge - run, edge)
        x0, x1, axis = a0, a1, "y"
    za, zb = (floor, 0.0) if side in ("east", "north") else (0.0, floor)
    flight(part, x0, x1, y0, y1, axis, za, zb, risers, mat, base=0.0)
    if rails:
        balustrades(part, x0, x1, y0, y1, axis, za, zb, mat, base=0.0, height=0.45)


class Face:
    """One wall of a rectangle: u to the viewer's right, v outward from the wall, z up."""

    def __init__(self, rect, side):
        x0, x1, y0, y1 = rect
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        self.name = side
        self.o, self.n = {"east": ((x1, my), (1, 0)), "west": ((x0, my), (-1, 0)),
                          "north": ((mx, y1), (0, 1)), "south": ((mx, y0), (0, -1))}[side]
        self.s = (-self.n[1], self.n[0])
        self.w = (y1 - y0) if side in ("east", "west") else (x1 - x0)

    def __call__(self, u, v, z):
        return (self.o[0] + self.s[0] * u + self.n[0] * v, self.o[1] + self.s[1] * u + self.n[1] * v, z)

    def shifted(self, du, z, dv=0.0):
        return lambda u, v, zz: self(u + du, v + dv, z + zz)

    def box(self, m, u0, u1, v0, v1, z0, z1, mat):
        a, b = self(u0, v0, 0), self(u1, v1, 0)
        m.box(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z0, z1, mat)


SIDES = ("east", "north", "west", "south")


def grow(rect, d):
    return (rect[0] - d, rect[1] + d, rect[2] - d, rect[3] + d)


def ring(rect):
    x0, x1, y0, y1 = rect
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def bands(m, rect, profile, mat):
    """profile = [(offset from the rectangle, z), ...] swept round it, closed by the two end faces."""
    for (e0, z0), (e1, z1) in zip(profile, profile[1:]):
        m.loft(ring(grow(rect, e0)), z0, ring(grow(rect, e1)), z1, mat)
    m.cap(ring(grow(rect, profile[0][0])), profile[0][1], mat, up=False)
    m.cap(ring(grow(rect, profile[-1][0])), profile[-1][1], mat)


# ---------------------------------------------------------------- wall ornament

ARCH = [(.36, 0), (.50, .10), (.38, .20), (.46, .45), (.36, .68), (.18, .82), (0, 1.0),
        (-.18, .82), (-.36, .68), (-.46, .45), (-.38, .20), (-.50, .10), (-.36, 0)]


def deity(m, name, place, h, mat, detail="near"):
    """figures.add without the back-to-back twin triangles, which Blender rejects as duplicate faces."""
    t = Mesh()
    figures.add(t, name, place, h, mat, detail=detail)
    seen, faces = set(), []
    for face in t.faces:
        if frozenset(face) not in seen and len(set(face)) == len(face):
            seen.add(frozenset(face))
            faces.append(face)
    m.indexed(t.verts, faces, mat)


def arch(m, place, w, h, d, mat):
    """A cheap horseshoe gable: a shaped slab with a raised boss."""
    front = [place(u * w, d, z * h) for u, z in ARCH]
    back = [place(u * w, 0, z * h) for u, z in ARCH]
    m.poly(front, mat)
    for i in range(len(ARCH)):
        j = (i + 1) % len(ARCH)
        m.poly([back[i], back[j], front[j], front[i]], mat)
    ring_ = [place(.2 * w, d, .45 * h), place(0, d, .66 * h), place(-.2 * w, d, .45 * h), place(0, d, .2 * h)]
    tip = place(0, d + d * .6, .45 * h)
    for i in range(4):
        m.poly([ring_[i], ring_[(i + 1) % 4], tip], mat)


def pot_pilaster(m, f, u, z0, z1, w, mat):
    """A small pilaster rising out of a pot (kumbha-panjara), much simplified."""
    h = z1 - z0
    x, y, _ = f(u, .02, 0)
    m.revolve(x, y, [(z0, w * .22), (z0 + h * .05, w * .2), (z0 + h * .1, w * .48), (z0 + h * .17, w * .36),
                     (z0 + h * .2, w * .14)], mat, n=8)
    f.box(m, u - w * .12, u + w * .12, -.02, .10, z0 + h * .19, z0 + h * .7, mat)
    f.box(m, u - w * .38, u + w * .38, -.02, .14, z0 + h * .7, z0 + h * .74, mat)
    arch(m, f.shifted(u, z0 + h * .74), w * .95, h * .26, .10, mat)

def plinth(m, rect, h, mat=STONE, frieze=False):
    """A moulded base: foot, lotus course, rounded course, a recessed band and the top ledge."""
    p = [(.22, 0), (.22, .14), (.10, .17), (.20, .30), (.20, .34), (.08, .37), (.19, .43), (.21, .50), (.19, .57),
         (.08, .63), (.03, .66), (.03, .80), (.17, .83), (.17, .93), (.04, .96)]
    bands(m, rect, [(e, z * h) for e, z in p] + [(.02, h - .006)], mat)
    pitch = .74 if frieze else .9
    for side in SIDES:
        f = Face(rect, side)
        n = max(1, int(f.w / pitch))
        for i in range(n):
            u = -f.w / 2 + f.w * (i + .5) / n
            if frieze:          # a row of little crouching beasts in the recessed band
                f.box(m, u - .13, u + .13, 0, .15, h * .66, h * .76, mat)
                f.box(m, u - .08, u + .08, .02, .20, h * .72, h * .82, mat)
            else:
                f.box(m, u - .09, u + .09, 0, .12, h * .665, h * .795, mat)


def pilaster(m, f, u, z0, z1, w=.24, d=.14, mat=STONE):
    h = z1 - z0
    f.box(m, u - w * .75, u + w * .75, -.02, d * 1.3, z0, z0 + h * .07, mat)
    f.box(m, u - w / 2, u + w / 2, -.02, d, z0 + h * .07, z1 - h * .17, mat)
    f.box(m, u - w * .65, u + w * .65, -.02, d * 1.25, z1 - h * .17, z1 - h * .13, mat)
    f.box(m, u - w * .42, u + w * .42, -.02, d * .85, z1 - h * .13, z1 - h * .10, mat)
    f.box(m, u - w * .75, u + w * .75, -.02, d * 1.4, z1 - h * .10, z1 - h * .055, mat)
    f.box(m, u - w * 1.35, u + w * 1.35, -.02, d * 1.1, z1 - h * .055, z1, mat)


def niche(m, f, u, z0, z1, w, figure=None, mat=STONE):
    """A framed niche standing proud of the wall, with a horseshoe pediment and perhaps a figure."""
    h = z1 - z0
    head = z0 + h * .62
    f.box(m, u - w * .72, u + w * .72, -.02, .30, z0, z0 + h * .08, mat)
    f.box(m, u - w / 2, u + w / 2, -.02, .025, z0 + h * .08, head, DARK)
    for s in (-1, 1):
        a, b = sorted((u + s * w * .5, u + s * w * .68))
        f.box(m, a, b, -.02, .20, z0 + h * .08, head, mat)
    f.box(m, u - w * .82, u + w * .82, -.02, .28, head, head + h * .06, mat)
    arch(m, f.shifted(u, head + h * .06), w * 1.5, h * .30, .16, mat)
    if figure:
        deity(m, figure, f.shifted(u, z0 + h * .08, .03), h * .52, mat, detail="far")


def storey(m, rect, z0, z1, sides=SIDES, pitch=1.3, door=None, figs=True, pots=True, mat=STONE, pw=.22):
    """Pilasters along the walls, niches in the middle bays, pot-and-pillar reliefs between them.

    door = (side, centre along that face, width): ornament keeps clear of the opening.
    """
    H = z1 - z0
    for side in sides:
        f = Face(rect, side)
        n = max(1, round(f.w / pitch))
        if n % 2 == 0:
            n += 1
        bay = f.w / n

        def clear(u, half):
            return not door or door[0] != side or abs(u - door[1]) > door[2] / 2 + half

        for i in range(n + 1):
            u = max(-f.w / 2 + pw, min(f.w / 2 - pw, -f.w / 2 + bay * i))
            if clear(u, pw):
                pilaster(m, f, u, z0, z1, pw, .13, mat)
        for i in range(n):
            u = -f.w / 2 + bay * (i + .5)
            w = min(.75, bay * .45)
            if not clear(u, w):
                continue
            mid = i == n // 2
            if mid or (n >= 5 and (i - n // 2) % 2 == 0):
                name = "deity_four_arm" if figs and mid else None
                niche(m, f, u, z0 + H * .04, z0 + H * .9, w, name, mat)
            elif pots and bay > .8:
                pot_pilaster(m, f, u, z0 + H * .04, z0 + H * .88, min(.6, bay * .5), mat)


def cornice(m, rect, z, over=.45, pitch=1.5, mat=STONE):
    """A rolled overhanging eave with little horseshoe arches and a row of beasts above."""
    bands(m, rect, [(.04, z - .16), (over * .75, z - .12), (over, z - .02), (over * .96, z + .07),
                    (over * .7, z + .19), (over * .25, z + .28), (.10, z + .30)], mat)
    for side in SIDES:
        f = Face(rect, side)
        n = max(1, int(f.w / pitch))
        for i in range(n):
            u = -f.w / 2 + f.w * (i + .5) / n
            arch(m, f.shifted(u, z - .08, over - .06), .48, .42, .10, mat)


def barrel(m, f, u, v, z, w, d, h, mat):
    """An oblong vaulted roof with its ridge along the wall."""
    prof = [(-d / 2, 0), (-d * .56, h * .3), (-d * .42, h * .72), (-d * .15, h), (d * .15, h), (d * .42, h * .72),
            (d * .56, h * .3), (d / 2, 0)]
    a = [f(u - w / 2, v + pv, z + pz) for pv, pz in prof]
    b = [f(u + w / 2, v + pv, z + pz) for pv, pz in prof]
    for i in range(len(prof) - 1):
        m.poly([b[i], a[i], a[i + 1], b[i + 1]][::-1], mat)
    m.poly(a, mat)
    m.poly(b[::-1], mat)
    for k in (-.3, .3):
        x, y, _ = f(u + w * k, v, 0)
        m.revolve(x, y, [(z + h - .02, .07), (z + h + h * .14, .11), (z + h + h * .36, .01)], mat, n=5)


def dome(m, cx, cy, z0, r, h, mat, n=8, ribs=True, nasi=True, gold=True, fn=10):
    """Bulbous roof on n sides with ribs, four horseshoe gables and a finial; height h includes the finial."""
    hd = h * .76
    phase = math.pi / n
    prof = [(0, .86), (.07, .99), (.16, .93), (.32, 1.0), (.52, .94), (.70, .76), (.85, .48), (.95, .28), (1.0, .19)]
    flat = 1 / math.cos(phase)
    m.revolve(cx, cy, [(z0 + t * hd, r * k * flat) for t, k in prof], mat, n=n, phase=phase)
    if ribs:
        for i in range(n):
            a = phase + 2 * math.pi * i / n
            ca, sa = math.cos(a), math.sin(a)
            w = max(.03, r * .05)
            for (t0, k0), (t1, k1) in zip(prof[2:], prof[3:]):
                q = []
                for t, k, s, lift in ((t0, k0, -1, 0), (t1, k1, -1, 0), (t1, k1, 0, 1), (t0, k0, 0, 1),
                                      (t0, k0, 1, 0), (t1, k1, 1, 0)):
                    rr = r * k * flat + lift * w * 1.2
                    q.append((cx + ca * rr - sa * s * w, cy + sa * rr + ca * s * w, z0 + t * hd))
                m.poly([q[0], q[3], q[2], q[1]], mat)
                m.poly([q[3], q[4], q[5], q[2]], mat)
    if nasi:
        for side in SIDES:
            f = Face((cx - r, cx + r, cy - r, cy + r), side)
            kudu.add(m, f.shifted(0, z0 + hd * .06, -.08), r * 1.05, hd * .62, r * .24, mat)
    top = "gilded" if gold else mat
    zf, k = z0 + hd - .03, h - hd + .03
    s = min(r * .42, k * .42)
    m.revolve(cx, cy, [(zf, s * .5), (zf + k * .10, s * .85), (zf + k * .16, s * .35), (zf + k * .34, s),
                       (zf + k * .50, s * .7), (zf + k * .57, s * .25), (zf + k * .66, s * .55),
                       (zf + k * .74, s * .2), (zf + k * .86, s * .4), (zf + k, .01)], top, n=fn)


def parapet(m, rect, z, h, mat=STONE):
    """The string of miniature roofs on top of a storey: domed pavilions at the corners, vaults between."""
    size = min(h * 1.0, (rect[1] - rect[0]) * .24, (rect[3] - rect[2]) * .24)
    x0, x1, y0, y1 = rect
    for cx in (x0 + size / 2, x1 - size / 2):
        for cy in (y0 + size / 2, y1 - size / 2):
            a = size * .40
            m.box(cx - a, cx + a, cy - a, cy + a, z - .02, z + h * .40, mat)
            m.box(cx - a * 1.3, cx + a * 1.3, cy - a * 1.3, cy + a * 1.3, z + h * .40, z + h * .50, mat)
            dome(m, cx, cy, z + h * .50, size * .44, h * .72, mat, ribs=False, nasi=False, gold=False, fn=5)
    for side in SIDES:
        f = Face(rect, side)
        room = f.w - 2 * size - .2
        if room < .5:
            continue
        f.box(m, -room / 2 - .1, room / 2 + .1, -.30, -.05, z - .02, z + h * .30, mat)
        count = 1 if room < 4 else (3 if room < 10 else 5)
        for i in range(count):
            u = -room / 2 + room * (i + .5) / count
            w = min(h * 1.7, room / count * .72)
            f.box(m, u - w * .42, u + w * .42, -size * .7, -.02, z - .02, z + h * .42, mat)
            f.box(m, u - w * .53, u + w * .53, -size * .75, .08, z + h * .42, z + h * .50, mat)
            barrel(m, f, u, -size * .34, z + h * .50, w * .9, size * .62, h * .40, mat)
            arch(m, f.shifted(u, z + h * .48), w * .42, h * .44, .12, mat)


def statue(m, f, u, v, z, h, mat):
    """A tiny figure for the tiers: a body and a head, read only as sculpture."""
    w = h * .22
    x, y, _ = f(u, v, 0)
    m.revolve(x, y, [(z, w), (z + h * .34, w * .55), (z + h * .58, w * .9), (z + h * .68, w * .3),
                     (z + h * .74, w * .55), (z + h, w * .1)], mat, n=4, phase=math.pi / 4)


def figure(m, f, u, v, z, h, mat, seated=False):
    """A carved figure of about 100 triangles: legs, waist, shoulders, head with a tall crown, two arms."""
    x, y, _ = f(u, v, 0)
    if seated:
        m.box(*sorted((f(u - h * .34, v, 0)[0], f(u + h * .34, v + h * .24, 0)[0])),
              *sorted((f(u - h * .34, v, 0)[1], f(u + h * .34, v + h * .24, 0)[1])), z, z + h * .16, mat)
        body = [(.14, .17), (.34, .12), (.54, .19), (.60, .07)]
    else:
        body = [(0, .09), (.30, .10), (.46, .15), (.55, .09), (.68, .17), (.73, .06)]
    m.revolve(x, y, [(z + h * t, h * r) for t, r in body], mat, n=5)
    top = body[-1][0]
    m.revolve(x, y, [(z + h * top, h * .07), (z + h * (top + .08), h * .11), (z + h * (top + .15), h * .06),
                     (z + h, h * .012)], mat, n=5)
    s = body[-2]
    for side in (-1, 1):
        a = (u + side * h * .14, z + h * s[0])
        b = (u + side * h * .27, z + h * (s[0] - .22))
        pts = [f(a[0] - h * .04, v + h * .04, a[1]), f(b[0] - h * .03, v + h * .08, b[1]),
               f(b[0] + h * .03, v + h * .08, b[1]), f(a[0] + h * .04, v + h * .04, a[1])]
        m.poly(pts, mat)
        m.poly(pts[::-1], mat)


def beast(m, x, y, z, deg, size, mat):
    """The seated bull of the main tower, small, turned to face `deg`."""
    one = bull()
    c, s = math.cos(math.radians(deg)) * size, math.sin(math.radians(deg)) * size
    m.indexed([(x + a * c - b * s, y + a * s + b * c, z + h * size) for a, b, h in one.verts], one.faces, mat)


def mitred(m, f, profile, door, mat):
    """Mouldings along one wall, mitred at the corners and broken at a doorway (centre, width)."""
    half = f.w / 2
    spans = [(None, None)] if not door else [(None, door[0] - door[1] / 2), (door[0] + door[1] / 2, None)]
    for a, b in spans:
        u0 = lambda v: -half - v if a is None else a
        u1 = lambda v: half + v if b is None else b
        for (v0, z0), (v1, z1) in zip(profile, profile[1:]):
            m.poly([f(u0(v0), v0, z0), f(u1(v0), v0, z0), f(u1(v1), v1, z1), f(u0(v1), v1, z1)], mat)
        if a is not None:
            m.poly([f(a, v, z) for v, z in profile], mat)
        if b is not None:
            m.poly([f(b, v, z) for v, z in profile][::-1], mat)


def posts(m, rect, z0, z1, mat, pitch=.55):
    """The lower dado: a plain band with slim posts."""
    for side in SIDES:
        f = Face(rect, side)
        n = max(2, int(f.w / pitch))
        for i in range(n + 1):
            u = -f.w / 2 + .1 + (f.w - .2) * i / n
            f.box(m, u - .075, u + .075, -.02, .09, z0, z1, mat)
            f.box(m, u - .11, u + .11, -.02, .12, z1 - .10, z1, mat)


def tall_base(m, rect, floor, mat, doors, high=1.15):
    """Dado with posts, then a stack of mouldings that carries on above the floor on the walls."""
    bands(m, rect, [(.30, 0), (.30, .16), (.14, .20), (.14, .24), (.03, .26), (.03, .88), (.20, .92), (.24, 1.02),
                    (.10, 1.08), (.06, 1.14), (.22, 1.22), (.25, 1.33), (.21, floor - .07), (.02, floor - .006)], mat)
    posts(m, rect, .27, .86, mat)
    z = floor + .004
    for side in SIDES:
        f = Face(rect, side)
        door = doors.get(side)
        mitred(m, f, [(-.01, z), (.20, z), (.20, z + .14), (.06, z + .18), (.06, z + .28), (.17, z + .33),
                      (.22, z + .45), (.16, z + .56), (.04, z + .60), (.04, z + .74), (.19, z + .80),
                      (.19, z + .94), (.07, z + .98), (.07, z + high - .08), (.15, z + high - .06),
                      (.15, z + high), (-.01, z + high)], door, mat)
        n = int(f.w / .5)
        for i in range(n):
            u = -f.w / 2 + f.w * (i + .5) / n
            if not door or abs(u - door[0]) > door[1] / 2 + .2:
                f.box(m, u - .10, u + .10, .0, .14, z + .62, z + .73, mat)


def tower(m, cx, cy, z, top, half, tiers, mat=CARVED, figs=False, round_dome=True, gold=True, n=8):
    """Diminishing storeys, an octagonal neck and the dome, ending exactly at `top`."""
    total = top - z
    crown = total * (.50 if tiers == 1 else .42)
    step = (total - crown) / tiers if tiers else 0
    for i in range(tiers):
        h = step
        inner = half * .80
        r = (cx - inner, cx + inner, cy - inner, cy + inner)
        wall_top = z + h * .60
        m.box(*r, z - .03, wall_top, mat)
        storey(m, r, z, wall_top, pitch=max(.9, inner * .62), figs=False, pots=False, mat=mat,
               pw=max(.10, inner * .055))
        cornice(m, r, wall_top + .02, over=min(.38, half * .10), pitch=max(.9, half * .5), mat=mat)
        parapet(m, (cx - half * .93, cx + half * .93, cy - half * .93, cy + half * .93), wall_top + .30, h * .40 - .30 + .12, mat)
        a = inner * .72                                    # core carrying on up to the storey above
        m.box(cx - a, cx + a, cy - a, cy + a, wall_top - .01, z + h + .01, mat)
        if figs:                # rows of little figures crowding each storey
            for side in SIDES:
                f = Face(r, side)
                count = max(3, int(f.w / .9))
                for j in range(count):
                    if j != count // 2:
                        statue(m, f, -f.w * .44 + f.w * .88 * j / (count - 1), .16, z + h * .02, h * .46, mat)
        z += h
        half *= .78
    neck = (top - z) * .30
    nr = half * .62
    flat = 1 / math.cos(math.pi / n)
    m.cylinder(cx, cy, nr * flat, z - .05, z + neck, mat, n=n, phase=math.pi / n)
    if tiers:
        for side in SIDES:
            f = Face((cx - nr, cx + nr, cy - nr, cy + nr), side)
            niche(m, f, 0, z, z + neck * .98, min(.8, nr * .5), None, mat)
            for s in (-1, 1):
                pilaster(m, f, s * nr * .36, z, z + neck, .14, .10, mat)
    m.cylinder(cx, cy, half * .86 * flat, z + neck - .04, z + neck + .12, mat, n=n, phase=math.pi / n)
    dome(m, cx, cy, z + neck + .10, half * (.82 if round_dome else .74), top - z - neck - .10, mat, n=n, gold=gold)


def pillar(m, cx, cy, z0, z1, a=.20, mat=STONE, rich=True):
    """A slim hall pillar: moulded base, square and eight-sided shaft, spreading capital and bracket."""
    h = z1 - z0
    m.box(cx - a * 1.25, cx + a * 1.25, cy - a * 1.25, cy + a * 1.25, z0, z0 + .16, mat)
    m.box(cx - a, cx + a, cy - a, cy + a, z0 + .16, z0 + h * .28, mat)
    m.cylinder(cx, cy, a * .80, z0 + h * .28, z0 + h * .62, mat, n=8, phase=math.pi / 8)
    m.box(cx - a * .92, cx + a * .92, cy - a * .92, cy + a * .92, z0 + h * .62, z0 + h * .76, mat)
    if rich:
        m.revolve(cx, cy, [(z0 + h * .76, a * .7), (z0 + h * .79, a * 1.15), (z0 + h * .82, a * .75),
                           (z0 + h * .84, a * 1.5), (z0 + h * .86, a * 1.5)], mat, n=8, phase=math.pi / 8)
    m.box(cx - a * 1.45, cx + a * 1.45, cy - a * 1.45, cy + a * 1.45, z0 + h * .86, z0 + h * .91, mat)
    for dx, dy in ((a * 2.6, a * .75), (a * .75, a * 2.6)):
        m.box(cx - dx, cx + dx, cy - dy, cy + dy, z0 + h * .91, z1 + .01, mat)


# ---------------------------------------------------------------- rooms

def cella(s, f, u0, u1, hw, floor, top, door, mat, door_h=DOOR_H):
    """A closed room in frame `f` with one door in its front wall."""
    s.add(*f.box(u0, u1, -hw, hw), floor, top, mat)
    s.cut(*f.box(u0 + WALL, u1 - WALL, -hw + WALL, hw - WALL), floor, top - .45)
    s.cut(*f.box(u1 - WALL - .01, u1 + .01, -door / 2, door / 2), floor, floor + door_h)


def image(p, f, u, floor):
    """The image of the cell, kept simple and wrapped in cloth."""
    x0, x1, y0, y1 = f.box(u - .45, u + .45, -.45, .45)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    p.box(x0, x1, y0, y1, floor, floor + .45, DARK)
    m = Mesh()
    m.revolve(cx, cy, [(floor + .45, .34), (floor + .75, .36), (floor + 1.05, .24), (floor + 1.2, .14)], "painted", n=10)
    m.revolve(cx, cy, [(floor + 1.19, .12), (floor + 1.32, .15), (floor + 1.5, .02)], DARK, n=8)
    p.add(m)


def doorframe(m, f_rect, side, centre, floor, w, h, mat=DARK):
    f = Face(f_rect, side)
    for s in (-1, 1):
        a, b = sorted((centre + s * w / 2, centre + s * (w / 2 + .22)))
        f.box(m, a, b, -.03, .14, floor, floor + h, mat)
        f.box(m, a - .04, b + .04, -.03, .20, floor, floor + .3, mat)
    f.box(m, centre - w / 2 - .34, centre + w / 2 + .34, -.03, .18, floor + h, floor + h + .22, mat)


def guards(p, rect, floor, gaps):
    """Invisible rails round a high plinth; gaps = [(side, a0, a1)] in world coordinates along that side."""
    x0, x1, y0, y1 = rect
    for side in SIDES:
        along_x = side in ("north", "south")
        lo, hi = (x0, x1) if along_x else (y0, y1)
        spans = [(lo, hi)]
        for s, a0, a1 in gaps:
            if s == side:
                spans = [(c, d) for c0, c1 in spans for c, d in ((c0, min(c1, a0)), (max(c0, a1), c1)) if d - c > .05]
        for c, d in spans:
            if side == "south":
                p.rail(c, d, y0, y0 + GUARD, floor, 1.0)
            elif side == "north":
                p.rail(c, d, y1 - GUARD, y1, floor, 1.0)
            elif side == "west":
                p.rail(x0, x0 + GUARD, c, d, floor, 1.0)
            else:
                p.rail(x1 - GUARD, x1, c, d, floor, 1.0)


def part(ctx, key, era):
    name = key.replace("_", "-")
    return ctx.part(f"{name}-shrine", f"{name}-shrine", era, "approximate")


def rect_of(D, key):
    return [D.v(f"subsidiary_shrines.{key}.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]


# ---------------------------------------------------------------- Subrahmanya

def shrine_row(m, f, z, h, d, mat, figure_mat):
    """Miniature shrines of differing heights, the middle one largest, rising over the ledge above."""
    n = max(3, round(f.w / .72)) | 1
    w = f.w / n
    for i in range(n):
        u = -f.w / 2 + w * (i + .5)
        mid = i == n // 2
        g = 1.65 if mid else (1.0, .95, 1.3, .85)[abs(i - n // 2) % 4]
        if i % 2 == 0 or mid:
            top = z + h * .46 * g
            wide = w * (1.5 if mid else 1.0)
            f.box(m, u - wide * .36, u + wide * .36, -.30, d * .6, z - .02, top, mat)
            f.box(m, u - wide * .50, u + wide * .50, -.30, d * .8, top, top + h * .09, WORN)
            barrel(m, f, u, d * .25, top + h * .09, wide * .9, d * 1.1, h * .34 * g, mat if i % 4 else WORN)
            arch(m, f.shifted(u, top, d * .8), wide * .8, h * .55 * g, .10, mat)
        else:
            figure(m, f, u, d * .25, z, h * 1.1 * g, figure_mat, seated=True)


def crowded_tiers(m, cx, cy, z, zt, hb, ht, tiers, mat, stone=None):
    """Storeys filling a straight slope from half-width hb at z to ht at zt, crowded with figures and little roofs."""
    weights = [1 - .08 * i for i in range(tiers)]
    at = lambda zz: hb + (ht - hb) * (zz - z) / (zt - z)
    z0 = z
    for tier in range(tiers):
        h = (zt - z) * weights[tier] / sum(weights)
        c = at(z0 + h * .5) - .36
        r = (cx - c, cx + c, cy - c, cy + c)
        wall = z0 + h * .58
        stone_ = stone or mat
        m.box(*r, z0 - .05, z0 + h + .02, stone_)
        bands(m, r, [(.04, wall - .03), (.17, wall + .02), (.17, wall + .07), (.05, wall + .12)], WORN)
        for side in SIDES:
            f = Face(r, side)
            n = max(3, round(f.w / .74)) | 1
            w = f.w / n
            for i in range(n + 1):
                u = -f.w / 2 + .07 + (f.w - .14) * i / n
                f.box(m, u - .06, u + .06, -.02, .17, z0 - .02, wall - .10, stone_)
                f.box(m, u - .12, u + .12, -.02, .23, wall - .14, wall, stone_)
            for i in range(n):
                u = -f.w / 2 + .07 + (f.w - .14) * (i + .5) / n
                f.box(m, u - w * .30, u + w * .30, -.02, .015, z0, wall - .12, DARK)     # shadow behind
                if i == n // 2:          # the middle bay stands out
                    f.box(m, u - w * .62, u + w * .62, -.02, .22, z0 - .03, z0 + h * .10, WORN)
                    for k in (-1, 1):
                        f.box(m, u + k * w * .55 - .07, u + k * w * .55 + .07, -.02, .36, z0, wall, mat)
                    figure(m, f, u, .24, z0 + h * .10, h * .60, mat, seated=True)
                    arch(m, f.shifted(u, wall, .36), w * 1.35, h * .42, .14, WORN)
                else:
                    figure(m, f, u, .17, z0 + .01, h * (.60 if i % 2 else .55), mat)
            shrine_row(m, Face(grow(r, .06), side), wall + .06, h * .56, .26, mat, mat)
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            qx, qy, a = cx + sx * (c + .06), cy + sy * (c + .06), min(.34, c * .14)
            m.box(qx - a, qx + a, qy - a, qy + a, wall + .10, wall + h * .30, stone_)
            # a figure leaning out at each corner breaks the outline
            diag = Face((qx + sx * .12, qx + sx * .12, qy, qy), "east" if sx > 0 else "west")
            figure(m, diag, 0, .08, z0 + h * .02, h * .50, mat, seated=True)
            dome(m, qx, qy, wall + h * .30, a * 1.15, h * .34, WORN, ribs=False, nasi=False, gold=False, fn=5)
        z0 += h


def crowded_tower(m, cx, cy, z, zt, top, half):
    """Three crowded storeys from z to zt under a tall six-sided barrel cap."""
    crown = top - zt
    crowded_tiers(m, cx, cy, z, zt, half, half * .43, 3, BUFF, WORN)
    R = half * .29
    neck = crown * .16
    m.cylinder(cx, cy, R * 1.12, zt - .05, zt + neck, BUFF, n=6, phase=0)
    for k in range(6):
        ang = math.radians(60 * k + 30)
        n_, t_ = (math.cos(ang), math.sin(ang)), (-math.sin(ang), math.cos(ang))
        at = lambda u, v, zz, n_=n_, t_=t_: (cx + n_[0] * (R * .97 + v) + t_[0] * u,
                                             cy + n_[1] * (R * .97 + v) + t_[1] * u, zt + zz)
        figure(m, at, 0, .12, .02, neck * 1.5, BUFF, seated=True)
    for deg in (45, 135, 225, 315):
        ang = math.radians(deg)
        beast(m, cx + math.cos(ang) * R * 1.8, cy + math.sin(ang) * R * 1.8, zt, deg, .55, WORN)
    m.cylinder(cx, cy, R * 1.35, zt + neck - .04, zt + neck + .12, WORN, n=6, phase=0)
    zd = zt + neck + .10
    hd = (top - zd) * .82
    prof = [(0, .98), (.18, 1.10), (.45, 1.13), (.68, 1.06), (.82, .90), (.93, .62), (1.0, .30)]
    m.revolve(cx, cy, [(zd + t * hd, R * k_) for t, k_ in prof], WORN, n=6, phase=0)
    for k in range(12):                  # ribs on the corners and the middle of every face
        ang = math.radians(30 * k)
        c_, s_ = math.cos(ang), math.sin(ang)
        flat = 1 if k % 2 == 0 else .866
        for (t0, k0), (t1, k1) in zip(prof, prof[1:]):
            q = lambda t, kk, off, lift: (cx + c_ * (R * kk * flat + lift) - s_ * off,
                                          cy + s_ * (R * kk * flat + lift) + c_ * off, zd + t * hd)
            m.poly([q(t0, k0, -.06, 0), q(t0, k0, 0, .08), q(t1, k1, 0, .08), q(t1, k1, -.06, 0)], BUFF)
            m.poly([q(t0, k0, 0, .08), q(t0, k0, .06, 0), q(t1, k1, .06, 0), q(t1, k1, 0, .09)], BUFF)
    for side in SIDES:                   # the great arch faces front and back, smaller ones the flanks
        f = Face((cx - R, cx + R, cy - R, cy + R), side)
        big = side in ("west", "east")
        kudu.add(m, f.shifted(0, zd + hd * .02, .02), R * (1.75 if big else 1.2), hd * (.98 if big else .72),
                 R * .30, BUFF)
    zf, kk, fr = zd + hd - .03, top - zd - hd + .03, R * .22
    m.revolve(cx, cy, [(zf, fr * 1.6), (zf + kk * .2, fr * .6), (zf + kk * .4, fr), (zf + kk * .6, fr * .3),
                       (zf + kk * .75, fr * .6), (zf + kk, .01)], "gilded", n=10)


def sanctum_wall(m, rect, z_dado, z_base, z_top, z_eave, door):
    """Dado, five deep mouldings, a wall with free-standing round columns, and a thick cornice."""
    step = (z_base - z_dado) / 5
    profile = [(-.01, 0), (.62, 0), (.62, .22), (.46, .28), (.40, .40), (.40, z_dado - .34), (.52, z_dado - .26),
               (.56, z_dado - .06), (.10, z_dado)]
    for i in range(5):                       # each course: a rounded projection over a deep shadow gap
        z, out = z_dado + step * i, .52 - .05 * i
        profile += [(.05, z + step * .24), (out * .8, z + step * .34), (out, z + step * .55),
                    (out, z + step * .72), (out * .75, z + step * .94), (.05, z + step * .98)]
    profile.append((-.01, z_base))
    for side in SIDES:
        f = Face(rect, side)
        d = (0, 2.3) if side == door else None
        mitred(m, f, profile, d, BUFF)
        n = int(f.w / .55)
        for i in range(n + 1):               # slim posts of the dado
            u = -f.w / 2 + .1 + (f.w - .2) * i / n
            if d and abs(u) < 1.3:
                continue
            f.box(m, u - .07, u + .07, .36, .52, .40, z_dado - .34, BUFF)
            f.box(m, u - .11, u + .11, .36, .55, z_dado - .48, z_dado - .34, BUFF)
        if side == door:
            continue
        r, v = .17, .17 * 1.67               # clear of the wall by a third of a column's width
        for u in (-3.72, -2.68, -1.66, -.90, .90, 1.66, 2.68, 3.72):
            x, y, _ = f(u, v, 0)
            h = z_top - z_base
            f.box(m, u - .22, u + .22, -.02, v + .22, z_base, z_base + .16, BUFF)
            m.revolve(x, y, [(z_base + .16, r * .8), (z_base + h * .09, r * 1.45), (z_base + h * .17, r * 1.3),
                             (z_base + h * .22, r * .7), (z_base + h * .27, r), (z_base + h * .76, r * .82),
                             (z_base + h * .80, r * 1.3), (z_base + h * .83, r * .8), (z_base + h * .88, r * 1.65),
                             (z_base + h * .91, r * 1.65)], BUFF, n=8)
            f.box(m, u - .28, u + .28, -.02, v + .24, z_base + h * .91, z_top + .01, BUFF)
        for u in (-3.2, -2.17, 2.17, 3.2):   # little framed reliefs between the columns
            f.box(m, u - .24, u + .24, -.02, .10, z_base + .55, z_base + .68, BUFF)
            f.box(m, u - .19, u + .19, -.02, .015, z_base + .68, z_base + 1.55, DARK)
            figure(m, f, u, .08, z_base + .68, .82, BUFF)
            arch(m, f.shifted(u, z_base + 1.55), .62, .55, .10, BUFF)
            f.box(m, u - .34, u + .34, -.02, .08, z_top - 1.05, z_top - .92, BUFF)
            arch(m, f.shifted(u, z_top - .92), .55, .45, .08, BUFF)
    deep = z_eave - z_top
    bands(m, rect, [(.04, z_top - .02), (.45, z_top + deep * .10), (.80, z_top + deep * .28), (.85, z_top + deep * .45),
                    (.72, z_top + deep * .66), (.50, z_top + deep * .80), (.56, z_top + deep * .84),
                    (.56, z_eave - .03), (.10, z_eave)], WORN)
    for side in SIDES:
        f = Face(rect, side)
        for i in range(7):
            u = -f.w / 2 + f.w * (i + .5) / 7
            arch(m, f.shifted(u, z_top + deep * .22, .80), .80 if i == 3 else .58, deep * (1.0 if i == 3 else .76),
                 .10, BUFF)
        n = int(f.w / .3)
        for i in range(n):
            u = -f.w / 2 + f.w * (i + .5) / n
            f.box(m, u - .07, u + .07, .40, .66, z_top - .14, z_top + deep * .12, BUFF)


def central_bay(m, rect, side, z_base, z_top):
    """The projecting middle of a sanctum wall: a small flight below and a framed niche above."""
    f = Face(rect, side)
    for i in range(4):                                   # its own little flight, between two cheeks
        f.box(m, -.55, .55, .3, 1.35 - .18 * i, i * .2, (i + 1) * .2, BUFF)
    for k in (-1, 1):
        a, b = sorted((k * .55, k * .80))
        f.box(m, a, b, .3, 1.30, 0, .45, WORN)
        f.box(m, a, b, .3, .90, .45, .80, BUFF)
    f.box(m, -.62, .62, -.02, .60, .80, z_base + .001, BUFF)
    f.box(m, -.72, .72, -.02, .72, z_base - .14, z_base, BUFF)
    f.box(m, -.66, .66, -.02, .30, z_base, z_top, BUFF)
    head = z_base + (z_top - z_base) * .64
    f.box(m, -.40, .40, .30, .315, z_base + .30, head, DARK)
    f.box(m, -.58, .58, .30, .62, z_base + .14, z_base + .30, BUFF)
    deity(m, "deity_four_arm", f.shifted(0, z_base + .30, .32), (head - z_base - .30) * .92, BUFF, detail="far")
    for u in (-.50, .50):
        f.box(m, u - .08, u + .08, .30, .56, z_base + .30, head, BUFF)
    f.box(m, -.74, .74, .30, .68, head, head + .14, WORN)
    arch(m, f.shifted(0, head + .14, .46), 1.1, (z_top - head) * .7, .18, BUFF)


def subrahmanya(ctx):
    D = ctx.D
    k = "subsidiary_shrines.subrahmanya"
    v = lambda a: D.v(f"{k}.{a}")
    rect = rect_of(D, "subrahmanya")
    f = Frame(rect, "east")
    p = part(ctx, "subrahmanya", "nayaka")
    floor, roof, top = v("floor_z"), v("roof_z"), v("vimana_height")
    x0, x1, y0, y1 = rect
    cx, cy = v("vimana_centre")
    half = v("vimana_side") / 2
    cw = v("corridor_width") / 2 - .5
    hall_x0 = v("hall_x_min")
    hall_x1 = x1 - 2.6
    hall_hw = min(cy - y0, y1 - cy) - .35

    tower_r = (cx - half, cx + half, cy - half, cy + half)
    link_r = (tower_r[1], hall_x0, cy - cw, cy + cw)
    hall_r = (hall_x0, hall_x1, cy - hall_hw, cy + hall_hw)

    s = Solid()
    for r in (tower_r, link_r, hall_r):
        s.add(*r, 0, floor, BUFF)
    wall_top = roof
    # fractions of the height to the finial, measured on the west photograph (Commons, Temple_3582)
    z_dado, z_base, high, z_eave, z_crown = (top * k_ for k_ in (.14, .28, .52, .56, .86))
    # sanctum: walls round a cell, door to the east
    s.add(*tower_r, floor, high, BUFF)
    s.cut(cx - half + 1.1, cx + half - 1.1, cy - half + 1.1, cy + half - 1.1, floor, wall_top - .5)
    s.cut(cx + half - 1.11, cx + half + .01, cy - .8, cy + .8, floor, floor + DOOR_H)
    # the vestibule between sanctum and hall, with a door at each end and at each flank stair
    lx0, lx1 = link_r[0], link_r[1]
    s.add(lx0, lx1, cy - cw, cy + cw, floor, wall_top, BUFF)
    s.cut(lx0 - .01, lx1 - WALL, cy - cw + WALL, cy + cw - WALL, floor, wall_top - .45)
    s.cut(lx1 - WALL - .01, lx1 + .01, cy - 1.0, cy + 1.0, floor, floor + DOOR_H)
    door_x = hall_x0 - 2.2
    s.cut(door_x - .75, door_x + .75, cy - cw - .01, cy + cw + .01, floor, floor + DOOR_H)
    p.solid(s)

    # open hall: rows of slim pillars under a flat roof
    nx, ny = 4, 4
    xs = [hall_x0 + .6 + (hall_x1 - hall_x0 - 1.2) * i / (nx - 1) for i in range(nx)]
    ys = [cy - hall_hw + .5, cy - 1.7, cy + 1.7, cy + hall_hw - .5]
    m = Mesh()
    for px in xs:
        for py in ys[:ny]:
            pillar(m, px, py, floor, roof - .3, .19, BUFF)
            p.col.box(px - .24, px + .24, py - .24, py + .24, floor, roof - .3, STONE)
    hr = (hall_x0, hall_x1, cy - hall_hw + .2, cy + hall_hw - .2)
    m.box(*hr, roof - .3, roof + .02, BUFF)
    cornice(m, hr, roof + .02, .55, 1.8, BUFF)
    parapet(m, grow(hr, -.05), roof + .30, .9, BUFF)
    p.add(m, col=False)

    # carved walls on the tall base
    m = Mesh()
    lmid = (lx0 + lx1) / 2
    base_top = floor + 1.15
    sanctum_wall(m, tower_r, z_dado, z_base, high, z_eave, "east")
    tall_base(m, (lx0 + .02, lx1 + .01, link_r[2] + .012, link_r[3] - .012), floor - .004, BUFF,
              {"south": (door_x - lmid, 1.9), "north": (lmid - door_x, 1.9), "east": (0, 2.6)})
    plinth(m, (hall_r[0] + .01, hall_r[1], hall_r[2], hall_r[3]), floor - .002, BUFF, frieze=True)
    posts(m, (hall_r[0] + .01, hall_r[1], hall_r[2], hall_r[3]), .2, floor * .55, BUFF)
    for r, sides, door in ((link_r, ("south",), ("south", door_x - lmid, 2.0)),
                           (link_r, ("north",), ("north", lmid - door_x, 2.0))):
        storey(m, r, base_top, wall_top - .1, sides=sides, pitch=1.15, mat=BUFF, door=door, figs=True)
    for side in ("north", "west", "south"):
        central_bay(m, tower_r, side, z_base, high)
    for side in ("north", "south"):
        f = Face(link_r, side)
        n = max(2, round(f.w / 1.15))
        n += 1 - n % 2
        for i in range(n):
            for du in (-.34, .34):
                u = -f.w / 2 + f.w * (i + .5) / n + du * f.w / n * 1.05
                if abs(u - (door_x - lmid if side == "south" else lmid - door_x)) < 1.3:
                    continue
                x, y, _ = f(u, .20, 0)
                m.revolve(x, y, [(base_top, .11), (base_top + .2, .075), (wall_top - .55, .065),
                                 (wall_top - .42, .14), (wall_top - .36, .08), (wall_top - .28, .16),
                                 (wall_top - .12, .16)], BUFF, n=6)
    for side, u in (("south", door_x - lmid), ("north", lmid - door_x)):
        doorframe(m, link_r, side, u, floor, 1.5, DOOR_H)
    doorframe(m, tower_r, "east", 0, floor, 1.6, DOOR_H)
    doorframe(m, link_r, "east", 0, floor, 2.0, DOOR_H)
    cornice(m, (lx0 + .3, lx1 - .02, link_r[2] + .01, link_r[3] - .01), wall_top, .48, 1.4, WORN)
    parapet(m, grow(link_r, -.15), wall_top + .28, .85, BUFF)
    crowded_tower(m, cx, cy, z_eave, z_crown, top, half * 1.15)
    # figures standing along the roofs of the vestibule and hall
    for r, sides, z, h in ((link_r, ("north", "south"), wall_top + .30, .75), (hr, ("north", "south", "east"), roof + .30, .72)):
        for side in sides:
            f = Face(r, side)
            n = int(f.w / 1.15)
            for i in range(n):
                figure(m, f, -f.w / 2 + f.w * (i + .5) / n, .08, z, h, BUFF, seated=i % 3 == 1)
    p.add(m, col=False)
    p.col.box(*grow(tower_r, -1.0), high, high + 5.0, STONE)

    # stairs: east entrance and both flanks of the vestibule
    flight_to(p, "east", hall_x1, cy - 1.6, cy + 1.6, floor, x1 - hall_x1)
    flight_to(p, "south", cy - cw, door_x - .9, door_x + .9, floor, cy - cw - y0)
    flight_to(p, "north", cy + cw, door_x - .9, door_x + .9, floor, y1 - cy - cw)
    guards(p, hall_r, floor, [("east", cy - 1.85, cy + 1.85), ("west", cy - cw, cy + cw)])
    image(p, Frame(tower_r, "east"), 2.0, floor)


# ---------------------------------------------------------------- Amman

def amman(ctx):
    D = ctx.D
    k = "subsidiary_shrines.amman"
    v = lambda a: D.v(f"{k}.{a}")
    rect = rect_of(D, "amman")
    f = Frame(rect, "south")
    p = part(ctx, "amman", "pandya")
    floor, roof, height = v("floor_z"), v("roof_z"), v("vimana_height")
    x0, x1, y0, y1 = rect
    cx, cy = v("vimana_centre")
    side = v("vimana_side")
    door = v("door_width")
    L = f.L
    hw = f.W / 2
    mid = (x0 + x1) / 2
    cu = y1 - cy
    c0, c1 = cu - side / 2, cu + side / 2          # sanctum, measured from the north end
    a1 = c1 + 6.0                                  # vestibule
    h1 = L - 8.5                                   # great hall
    deck = L - 2.2                                 # open front porch

    s = Solid()
    s.add(*f.box(c0, c1, -side / 2, side / 2), 0, floor, STONE)
    s.add(*f.box(c1, a1, -side / 2 - .6, side / 2 + .6), 0, floor, STONE)
    s.add(*f.box(a1, h1, -hw + .5, hw - .5), 0, floor, STONE)
    s.add(*f.box(h1, deck, -hw + 1.6, hw - 1.6), 0, floor, STONE)
    cella(s, f, c0, c1, side / 2, floor, roof, door, STONE)
    for u0, u1, w, dw in ((c1, a1, side / 2 + .6, door + .2), (a1, h1, hw - .5, 2.4)):
        s.add(*f.box(u0, u1, -w, w), floor, roof, STONE)
        back = u0 + WALL if w > side / 2 + .7 else u0 - .01   # the wider hall keeps its own back wall
        s.cut(*f.box(back, u1 - WALL, -w + WALL, w - WALL), floor, roof - .45)
        s.cut(*f.box(u1 - WALL - .01, u1 + .01, -dw / 2, dw / 2), floor, floor + DOOR_H + .2)
    s.cut(*f.box(a1 - .01, a1 + WALL + .01, -(door + .2) / 2, (door + .2) / 2), floor, floor + DOOR_H + .2)
    p.solid(s)

    m = Mesh()
    rects = {"cell": f.box(c0, c1, -side / 2, side / 2), "link": f.box(c1, a1, -side / 2 - .6, side / 2 + .6),
             "hall": f.box(a1, h1, -hw + .5, hw - .5)}
    for i, r in enumerate(rects.values()):
        plinth(m, grow(r, -.003 * i), floor - .003 * i, STONE)
    porch_r = f.box(h1, deck, -hw + 1.6, hw - 1.6)
    plinth(m, (porch_r[0], porch_r[1], porch_r[2], porch_r[3] - .02), floor - .009, STONE, frieze=True)
    storey(m, rects["cell"], floor, roof - .15, sides=("east", "north", "west"), pitch=1.4, pots=True)
    storey(m, rects["link"], floor, roof - .15, sides=("east", "west"), pitch=1.6, figs=False)
    storey(m, rects["hall"], floor, roof - .15, sides=("east", "west"), pitch=1.15, figs=True, pots=True)
    storey(m, rects["hall"], floor, roof - .15, sides=("north",), pitch=1.15, figs=False, pots=False,
           door=("north", 0, side + 1.4))      # the vestibule joins here
    z = floor + .002
    for side_ in ("east", "west"):      # base mouldings and a string course along the hall flanks
        face = Face(rects["hall"], side_)
        mitred(m, face, [(-.01, z), (.19, z), (.19, z + .12), (.06, z + .16), (.17, z + .26), (.20, z + .34),
                         (.13, z + .42), (-.01, z + .46)], None, STONE)
        mitred(m, face, [(-.01, roof - .62), (.17, roof - .58), (.17, roof - .50), (-.01, roof - .46)], None, STONE)
        n = int(face.w / .4)
        for i in range(n):
            u = -face.w / 2 + face.w * (i + .5) / n
            face.box(m, u - .07, u + .07, -.01, .13, roof - .72, roof - .60, STONE)
    storey(m, rects["hall"], floor, roof - .15, sides=("south",), pitch=2.0, figs=False, pots=False,
           door=("south", 0, 3.0))
    doorframe(m, rects["hall"], "south", 0, floor, 2.4, DOOR_H + .2)
    for r in rects.values():
        cornice(m, r, roof + .02, .5, 1.6, STONE)
        bands(m, r, [(-.1, roof + .28), (-.1, roof + .75), (.05, roof + .8), (.05, roof + .92), (-.12, roof + .95)], CARVED)
    # the tall tower, as in Commons "Brihadisvara Temple of Thanjavur 09.jpg": two storeys of little shrines and
    # figures, a neck, a scaled rounded dome and a metal finial, about 1.45 times the wall height in all
    shell, m = m, Mesh()
    foot = roof + .9
    rise = height - foot
    z1 = foot + rise * .50
    crowded_tiers(m, cx, cy, foot, z1, side * .49, side * .35, 2, BUFF)
    neck = rise * .10
    m.cylinder(cx, cy, side * .27, z1 - .05, z1 + neck, BUFF, n=8, phase=math.pi / 8)
    for face in SIDES:
        g = Face((cx - side * .25, cx + side * .25, cy - side * .25, cy + side * .25), face)
        niche(m, g, 0, z1, z1 + neck * 1.15, .6, None, BUFF)
        figure(m, g, 0, .30, z1 + .06, neck * .8, BUFF, seated=True)
    for deg in (45, 135, 225, 315):
        a = math.radians(deg)
        beast(m, cx + math.cos(a) * side * .40, cy + math.sin(a) * side * .40, z1, deg, .5, WORN)
    scaled_dome(m, cx, cy, z1 + neck, side * .30, rise * .25, height, bulge=.10)
    swap = {BUFF: STONE, WORN: CARVED}           # the same reddish stone as the walls below
    m.mats = [swap.get(x, x) for x in m.mats]
    shell.extend(m)
    m = shell
    # front porch: pillars on the plinth, flat roof with a painted-plaster parapet
    px0, px1, py0, py1 = porch_r
    for u in (h1 + 2.0, h1 + 4.1, deck - .35):
        for vv in (-hw + 2.0, -3.6, -1.5, 1.5, 3.6, hw - 2.0):
            a = f.box(u - .01, u + .01, vv - .01, vv + .01)
            qx, qy = (a[0] + a[1]) / 2, (a[2] + a[3]) / 2
            pillar(m, qx, qy, floor, roof - .9, .22, STONE)
            p.col.box(qx - .26, qx + .26, qy - .26, qy + .26, floor, roof - .9, STONE)
    pr = f.box(h1 - .2, deck, -hw + 1.5, hw - 1.5)
    m.box(*pr, roof - .9, roof - .55, STONE)
    cornice(m, pr, roof - .53, .6, 1.2, STONE)
    bands(m, grow(pr, -.15), [(0, roof - .25), (0, roof + .35), (.12, roof + .4), (.12, roof + .52), (-.05, roof + .55)], "stucco")
    south = Face(pr, "south")
    kudu.add(m, south.shifted(0, roof + .5, -.1), 3.2, 1.5, .45, "stucco")
    p.add(m, col=False)
    p.col.box(*grow(rects["cell"], -1.2), roof, roof + 3.0, STONE)

    flight_to(p, "south", y1 - deck, mid - 1.6, mid + 1.6, floor, L - deck)
    for r in (porch_r,):
        guards(p, r, floor, [("south", mid - 1.85, mid + 1.85), ("north", r[0], r[1])])
    image(p, f, c0 + WALL + .7, floor)


# ---------------------------------------------------------------- Chandikeshvara

def square_dome(m, cx, cy, z0, r, h, mat):
    """A four-sided bell curving smoothly to its tip, one flat horseshoe arch lying on each face; h with finial."""
    hd = h - .55
    prof = [(0, .90), (.07, 1.0), (.18, 1.0), (.32, .96), (.47, .90), (.62, .79), (.75, .65), (.86, .48), (.94, .30),
            (1.0, .12)]

    def rad(t):
        for (t0, k0), (t1, k1) in zip(prof, prof[1:]):
            if t <= t1:
                return r * (k0 + (k1 - k0) * (t - t0) / (t1 - t0))
        return r * prof[-1][1]

    ring_ = []
    for i in range(24):
        a = 2 * math.pi * i / 24
        c, s_ = math.cos(a), math.sin(a)
        k = (abs(c) ** 5 + abs(s_) ** 5) ** -.2
        ring_.append((c * k, s_ * k))
    at = lambda t: [(cx + x * rad(t), cy + y * rad(t)) for x, y in ring_]
    for (t0, _), (t1, _) in zip(prof, prof[1:]):
        m.loft(at(t0), z0 + t0 * hd, at(t1), z0 + t1 * hd, mat)
    m.cap(at(0), z0, mat, up=False)
    m.cap(at(1), z0 + hd, mat)
    shape = [(.04, .64), (.11, .80), (.20, .70), (.32, .80), (.44, .76), (.54, .56), (.62, .30), (.70, .02)]
    for side in SIDES:
        f = Face((cx, cx, cy, cy), side)
        on = lambda u, t, lift: f(u, rad(t) + lift, z0 + t * hd)
        for (t0, w0), (t1, w1) in zip(shape, shape[1:]):
            a0, a1 = w0 * r, w1 * r
            for q in ([(-a0, t0), (-a0 * .68, t0), (-a1 * .68, t1), (-a1, t1)],       # the raised rim
                      [(a0 * .68, t0), (a0, t0), (a1, t1), (a1 * .68, t1)]):
                m.poly([on(u, t, .09) for u, t in q], mat)
            m.poly([on(-a0 * .68, t0, .03), on(a0 * .68, t0, .03), on(a1 * .68, t1, .03), on(-a1 * .68, t1, .03)], DARK)
            for sg in (-1, 1):
                edge = [on(sg * a0, t0, -.02), on(sg * a0, t0, .09), on(sg * a1, t1, .09), on(sg * a1, t1, -.02)]
                m.poly(edge if sg > 0 else edge[::-1], mat)
        disc = [(math.cos(math.pi * i / 6) * r * .30, .30 + math.sin(math.pi * i / 6) * r * .30 / hd) for i in range(12)]
        for i in range(12):
            (ua, ta), (ub, tb) = disc[i], disc[(i + 1) % 12]
            m.poly([on(ua, ta, .05), on(ub, tb, .05), on(ub * .6, .30 + (tb - .30) * .6, .11),
                    on(ua * .6, .30 + (ta - .30) * .6, .11)], mat)
        m.poly([on(u * .6, .30 + (t - .30) * .6, .11) for u, t in disc], mat)
    zf, k, s = z0 + hd - .03, h - hd + .03, r * .18
    m.revolve(cx, cy, [(zf, s * .6), (zf + k * .15, s), (zf + k * .3, s * .35), (zf + k * .52, s * .8),
                       (zf + k * .68, s * .25), (zf + k, .01)], "gilded", n=10)


def chandikeshvara(ctx):
    D = ctx.D
    k = "subsidiary_shrines.chandikeshvara"
    v = lambda a: D.v(f"{k}.{a}")
    x0, x1, y0, y1 = rect_of(D, "chandikeshvara")
    p = part(ctx, "chandikeshvara", "chola")
    floor, height = v("floor_z"), v("height")
    bx0, bx1, by0, by1 = x0 + .35, x1 - .35, y0 + 2.35, y1 - .2
    body = (bx0, bx1, by0, by1)
    wall_top = floor + 2.6
    mid_x = (bx0 + bx1) / 2
    door_w, door_h = 1.1, 2.2
    slit_y, slit_w = by0 + 1.3, .50

    s = Solid()
    s.add(*body, 0, floor, STONE)
    s.add(*body, floor, wall_top, STONE)
    s.cut(bx0 + .5, bx1 - .5, by0 + .5, by1 - .5, floor, wall_top - .3)
    s.cut(mid_x - door_w / 2, mid_x + door_w / 2, by0 - .01, by0 + .51, floor, floor + door_h)
    s.cut(bx0 - .01, bx1 + .01, slit_y - slit_w / 2, slit_y + slit_w / 2, floor + .02, floor + 2.0)
    p.solid(s)
    for xa in (bx0 + .2, bx1 - .3):         # the slim side openings are for light, not for walking through
        p.col.box(xa, xa + .1, slit_y - slit_w / 2 - .02, slit_y + slit_w / 2 + .02, floor, floor + 2.0, STONE)

    m = Mesh()
    plinth(m, body, floor, STONE, frieze=True)
    storey(m, body, floor, wall_top - .1, sides=("north",), pitch=1.25, pots=False, pw=.2)
    storey(m, body, floor, wall_top - .1, sides=("south",), pitch=1.25, pots=False, pw=.2, door=("south", 0, door_w + .55))
    mid = (by0 + by1) / 2
    for side, u in (("west", mid - slit_y), ("east", slit_y - mid)):
        storey(m, body, floor, wall_top - .1, sides=(side,), pitch=1.25, pots=False, pw=.2, door=(side, u, slit_w + .2))
        f = Face(body, side)
        for k_ in (-1, 1):
            pilaster(m, f, u + k_ * (slit_w / 2 + .12), floor, wall_top - .1, .14, .12)
    doorframe(m, body, "south", 0, floor, door_w, door_h)
    cornice(m, body, wall_top + .02, .45, 1.1)
    roof = wall_top + .32
    m.box(*grow(body, -.02), wall_top, roof, STONE)
    # tower over the northern end: a low storey, then neck and bell dome, about half the whole height
    size = bx1 - bx0
    cx, cy = mid_x, by1 - size / 2
    tr = (cx - size * .39, cx + size * .39, cy - size * .39, cy + size * .39)
    ledge = height * .555
    m.box(*tr, roof - .02, ledge, STONE)
    storey(m, tr, roof, ledge - .12, pitch=1.0, figs=False, pots=False, pw=.12)
    cornice(m, tr, ledge - .06, .22, .9)
    parapet(m, grow(tr, .38), roof + .02, (ledge - roof) * 1.05)
    z = ledge + .18
    nk, nr = .95, .95
    m.box(cx - nr, cx + nr, cy - nr, cy + nr, z - .25, z + nk, STONE)
    for side in SIDES:
        f = Face((cx - nr, cx + nr, cy - nr, cy + nr), side)
        niche(m, f, 0, z, z + nk, .45, None, STONE)
        figure(m, f, 0, .14, z + .1, nk * .6, STONE, seated=True)
        for sgn in (-1, 1):
            pilaster(m, f, sgn * nr * .82, z, z + nk, .13, .09)
    for deg in (45, 135, 225, 315):
        a = math.radians(deg)
        beast(m, cx + math.cos(a) * size * .42, cy + math.sin(a) * size * .42, z, deg, .34, STONE)
    bands(m, (cx - nr, cx + nr, cy - nr, cy + nr), [(.05, z + nk - .06), (.30, z + nk + .05), (.12, z + nk + .18)], STONE)
    square_dome(m, cx, cy, z + nk + .16, 1.28, height - (z + nk + .16), STONE)
    for bx, by, deg in ((bx0 + .42, by0 + .5, 90), (bx1 - .42, by0 + .5, 90), (bx0 + .42, mid - .2, 270)):
        beast(m, bx, by, roof - .01, deg, .48, STONE)
    p.add(m, col=False)
    p.col.box(*grow(tr, -.4), wall_top, wall_top + 3.0, STONE)

    # steps up to the door in the south face
    flight_to(p, "south", by0, mid_x - 1.0, mid_x + 1.0, floor, by0 - y0)
    image(p, Frame(body, "south"), 1.25, floor)


# ---------------------------------------------------------------- the simpler shrines

def small(ctx, key, faces, era, floor, roof, height, door, *, tiers=1, cell=None, pillars=0, upper="stucco",
          wall=STONE, ornament=True, gold=True, rect=None):
    """Cell with a tower, an open pillared porch in front of it and a stair."""
    D = ctx.D
    rect = rect or rect_of(D, key)
    f = Frame(rect, faces)
    p = part(ctx, key, era)
    side = cell or min(f.W - 1.4, f.L * .45, 6.0)
    half = side / 2
    run = max(1.1, floor * 1.3)
    deck = f.L - run
    c0, c1 = .35, .35 + side
    s = Solid()
    s.add(*f.box(0, deck, -f.W / 2 + .2, f.W / 2 - .2), 0, floor, STONE)
    cella(s, f, c0, c1, half, floor, roof, door, wall, door_h=min(DOOR_H, roof - floor - .5))
    p.solid(s)
    m = Mesh()
    platform = f.box(0, deck, -f.W / 2 + .2, f.W / 2 - .2)
    plinth(m, platform, floor - .004, STONE)
    room = f.box(c0, c1, -half, half)
    front = faces
    if ornament:
        others = tuple(x for x in SIDES if x != front)
        storey(m, room, floor, roof - .15, sides=others, pitch=1.6, figs=False, pots=False, mat=wall)
        storey(m, room, floor, roof - .15, sides=(front,), pitch=1.6, figs=False, pots=False, mat=wall,
               door=(front, 0, door + .6))
    doorframe(m, room, front, 0, floor, door, min(DOOR_H, roof - floor - .5))
    cornice(m, room, roof + .02, .4, 1.3, wall)
    cx, cy = (room[0] + room[1]) / 2, (room[2] + room[3]) / 2
    zr = roof + .3
    if height - roof > 3.0:
        parapet(m, grow(room, -.02), zr, min(.8, (height - roof) * .16), upper)
    tower(m, cx, cy, zr, height, half * .80, tiers, upper, gold=gold)
    if pillars:
        end = deck - .35
        rows = max(1, pillars // 2)
        hw = min(f.W / 2 - .65, half + .2)
        for i in range(rows):
            u = c1 + (end - c1) * (i + 1) / rows
            for vv in (-hw, hw):
                a = f.box(u - .01, u + .01, vv - .01, vv + .01)
                qx, qy = (a[0] + a[1]) / 2, (a[2] + a[3]) / 2
                pillar(m, qx, qy, floor, roof - .3, .18, wall)
                p.col.box(qx - .22, qx + .22, qy - .22, qy + .22, floor, roof - .3, STONE)
        hall = f.box(c1 - .1, deck - .1, -hw - .3, hw + .3)
        m.box(*hall, roof - .3, roof - .02, wall)
        cornice(m, hall, roof - .02, .4, 1.3, wall)
        for bx in (hall[0] + .25, hall[1] - .25):
            for by in (hall[2] + .25, hall[3] - .25):
                m.box(bx - .20, bx + .20, by - .12, by + .12, roof + .70, roof + .90, wall)
                m.box(bx + .08, bx + .24, by - .08, by + .08, roof + .86, roof + 1.04, wall)
        bands(m, grow(hall, -.12), [(0, roof + .2), (0, roof + .55), (.08, roof + .6), (.08, roof + .7), (-.05, roof + .72)], upper)
    p.add(m, col=False)
    p.col.box(*grow(room, -side * .2), roof, roof + (height - roof) * .7, STONE)

    a0, a1, a2, a3 = f.box(0, 1, -1.2, 1.2)
    stair_side = faces
    edge = {"east": rect[0] + deck, "west": rect[1] - deck, "north": rect[2] + deck, "south": rect[3] - deck}[faces]
    lo, hi = (a2, a3) if faces in ("east", "west") else (a0, a1)
    flight_to(p, stair_side, edge, lo, hi, floor, run, rails=floor > .7)
    if floor > .7:
        guards(p, platform, floor, [(faces, lo - .25, hi + .25)])
    image(p, f, c0 + WALL + .55, floor)


def scaled_dome(m, cx, cy, zd, r, rise, top, bulge=0.0):
    """A rounded dome covered in fish scales, a small arch at the foot of each side and a metal finial to `top`."""
    def radius(t):              # t = latitude; `bulge` swells the dome above its foot
        return math.cos(t) * (1 + bulge * math.sin(2 * t))

    m.cylinder(cx, cy, r * 1.08, zd - .08, zd + .05, WORN, n=16)
    lat = [math.pi / 2 * i / 8 for i in range(9)]
    m.revolve(cx, cy, [(zd + rise * math.sin(a), max(.12, r * radius(a))) for a in lat], WORN, n=24)
    for row in range(7):                     # overlapping rows of scales
        t0, t1 = math.radians(4 + row * 11), math.radians(4 + row * 11 + 12)
        n = max(10, int(32 * math.cos(t0)))
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (row % 2)) / n
            da = math.pi / n * .92
            def on(t, aa, lift):
                rr = (r + lift) * radius(t)
                return (cx + rr * math.cos(aa), cy + rr * math.sin(aa), zd + (rise + lift) * math.sin(t))
            m.poly([on(t0, a, .07), on(t0 + (t1 - t0) * .4, a + da, .004), on(t1, a + da * .55, -.018),
                    on(t1, a - da * .55, -.018), on(t0 + (t1 - t0) * .4, a - da, .004)], BUFF)
    for face in SIDES:
        f = Face((cx - r, cx + r, cy - r, cy + r), face)
        kudu.add(m, f.shifted(0, zd, -.06 + r * bulge * .6), r * .72, rise * .68, r * .22, BUFF)
    zf = zd + rise - .04
    k_, w = top - zf, min(1.3, r / 1.8)
    m.revolve(cx, cy, [(zf, .34 * w), (zf + k_ * .2, .14 * w), (zf + k_ * .4, .24 * w), (zf + k_ * .58, .08 * w),
                       (zf + k_ * .74, .14 * w), (zf + k_, .01)], "gilded", n=10)


def ganesha(ctx):
    D = ctx.D
    k = "subsidiary_shrines.ganesha"
    v = lambda a: D.v(f"{k}.{a}")
    x0, x1, y0, y1 = rect_of(D, "ganesha")
    p = part(ctx, "ganesha", "maratha")
    floor, height = v("floor_z"), v("height")
    cy = (y0 + y1) / 2
    roof = 4.6
    side, hw = 5.6, 3.5
    run = 1.7
    cella_r = (x0 + .35, x0 + .35 + side, cy - side / 2, cy + side / 2)
    hall_r = (cella_r[1], x1 - run, cy - hw, cy + hw)

    s = Solid()
    s.add(*cella_r, 0, floor, BUFF)
    s.add(*hall_r, 0, floor, BUFF)
    s.add(*cella_r, floor, roof, BUFF)
    s.cut(cella_r[0] + WALL, cella_r[1] - WALL, cella_r[2] + WALL, cella_r[3] - WALL, floor, roof - .45)
    s.cut(cella_r[1] - WALL - .01, cella_r[1] + .01, cy - .7, cy + .7, floor, floor + 2.5)
    for yy0, yy1 in ((hall_r[2], hall_r[2] + .4), (hall_r[3] - .4, hall_r[3])):   # plain plastered flanks
        s.add(hall_r[0], hall_r[1], yy0, yy1, floor, roof - .35, "whitewash")
    p.solid(s)

    m = Mesh()
    plinth(m, cella_r, floor, BUFF)
    plinth(m, (hall_r[0] + .01, hall_r[1], hall_r[2], hall_r[3]), floor - .004, BUFF)
    storey(m, cella_r, floor, roof - .12, sides=("north", "west", "south"), pitch=1.05, mat=BUFF, figs=False)
    doorframe(m, cella_r, "east", 0, floor, 1.4, 2.5)
    cornice(m, cella_r, roof + .02, .4, 1.1, BUFF)
    # the porch: corner piers, two free pillars, deep sloping eave
    px = hall_r[1] - .28
    for yy in (cy - 1.35, cy + 1.35):
        pillar(m, px, yy, floor, roof - .35, .24, BUFF, rich=False)
        p.col.box(px - .26, px + .26, yy - .26, yy + .26, floor, roof - .35, STONE)
    for yy in (hall_r[2] + .24, hall_r[3] - .24):
        m.box(hall_r[1] - .50, hall_r[1] + .03, yy - .27, yy + .27, floor, roof - .35, BUFF)
        m.box(hall_r[1] - .60, hall_r[1] + .09, yy - .36, yy + .36, roof - .62, roof - .42, BUFF)
    hr = (hall_r[0] - .05, hall_r[1], hall_r[2], hall_r[3])
    m.box(*hr, roof - .37, roof + .30, BUFF)
    bands(m, hr, [(.02, roof - .30), (.78, roof - .28), (.80, roof - .18), (.55, roof + .10), (.10, roof + .34)], BUFF)
    bands(m, grow(hr, -.08), [(0, roof + .30), (0, roof + .58), (.14, roof + .64), (.14, roof + .74), (-.05, roof + .76)], BUFF)
    for south in (True, False):           # the small arched window in each flank
        f = Face(hall_r, "south" if south else "north")
        frame = [(-.30, floor + .55), (.30, floor + .55), (.30, floor + 1.35), (.18, floor + 1.55), (0, floor + 1.63),
                 (-.18, floor + 1.55), (-.30, floor + 1.35)]
        for (a, za), (b, zb) in zip(frame, frame[1:] + frame[:1]):
            m.poly([f(a, .012, za), f(b, .012, zb), f(b * .7, .07, floor + 1.05 + (zb - floor - 1.05) * .82),
                    f(a * .7, .07, floor + 1.05 + (za - floor - 1.05) * .82)], BUFF)
        f.box(m, -.19, .19, -.02, .02, floor + .66, floor + 1.45, DARK)
        for zz in (floor + .9, floor + 1.18):
            f.box(m, -.19, .19, 0, .045, zz, zz + .05, BUFF)
        f.box(m, -.028, .028, 0, .05, floor + .66, floor + 1.45, BUFF)
    east = Face(hr, "east")               # the carved panel standing on the roof edge
    east.box(m, -.55, .55, -.45, -.05, roof + .74, roof + 1.75, BUFF)
    east.box(m, -.40, .40, -.05, .0, roof + .88, roof + 1.6, DARK)
    figure(m, east, 0, .06, roof + .86, .72, BUFF, seated=True)
    for u in (-.5, .5):
        east.box(m, u - .08, u + .08, -.05, .10, roof + .76, roof + 1.7, BUFF)
    arch(m, east.shifted(0, roof + 1.7, -.20), 1.35, .6, .18, BUFF)
    for bx, by, deg in ((hr[1] - .35, hr[2] + .35, 180), (hr[1] - .35, hr[3] - .35, 180),
                        (hr[0] + 1.2, hr[2] + .35, 0), (hr[0] + 1.2, hr[3] - .35, 0)):
        beast(m, bx, by, roof + .75, deg, .48, BUFF)

    # the crowded tower over the cella with its scaled dome
    cx = (cella_r[0] + cella_r[1]) / 2
    z = roof + .30
    m.box(*grow(cella_r, -.3), roof, z, BUFF)
    r = side * .31
    neck, finial = .50, .75
    zt = height - finial - r - neck
    crowded_tiers(m, cx, cy, z, zt, side / 2 * 1.02, side / 2 * .80, 3, BUFF)
    nr = r * .92
    m.cylinder(cx, cy, nr, zt - .05, zt + neck, BUFF, n=8, phase=math.pi / 8)
    for face in SIDES:
        f = Face((cx - nr * .93, cx + nr * .93, cy - nr * .93, cy + nr * .93), face)
        figure(m, f, 0, .12, zt + .02, neck * 1.2, BUFF, seated=True)
    for deg in (45, 135, 225, 315):
        a = math.radians(deg)
        beast(m, cx + math.cos(a) * side * .36, cy + math.sin(a) * side * .36, zt, deg, .42, WORN)
    scaled_dome(m, cx, cy, zt + neck, r, r, height)
    p.add(m, col=False)
    p.col.box(*grow(cella_r, -1.2), roof, roof + (height - roof) * .7, STONE)

    # stair before the porch, a little to one side
    stair_y = cy + .25
    flight_to(p, "east", hall_r[1], stair_y - 1.05, stair_y + 1.05, floor, run, BUFF, rails=False)
    guards(p, hall_r, floor, [("east", stair_y - 1.3, stair_y + 1.3)])
    image(p, Frame(cella_r, "east"), WALL + .55, floor)


def karuvurar(ctx):
    """A plastered room behind a four-pillar porch, seated figures and a low vault on the roof."""
    D = ctx.D
    k = "subsidiary_shrines.karuvurar"
    x0, x1, y0, y1 = rect_of(D, "karuvurar")
    p = part(ctx, "karuvurar", "modern")
    floor, height = D.v(f"{k}.floor_z"), D.v(f"{k}.height")
    cy, roof, run = (y0 + y1) / 2, 3.6, 1.1
    edge = x1 - run
    room = (x0 + .35, x0 + 4.0, cy - 3.5, cy + 3.5)
    porch = (room[1], edge, cy - 3.6, cy + 3.6)
    s = Solid()
    s.add(x0 + .1, edge, cy - 3.75, cy + 3.75, 0, floor, STONE)
    s.add(*room, floor, roof, "whitewash")
    s.cut(room[0] + WALL, room[1] - WALL, room[2] + WALL, room[3] - WALL, floor, roof - .45)
    s.cut(room[1] - WALL - .01, room[1] + .01, cy - .65, cy + .65, floor, floor + 2.2)
    p.solid(s)
    m = Mesh()
    plinth(m, (x0 + .1, edge - .02, cy - 3.75, cy + 3.75), floor - .004, STONE)
    front = Face(room, "east")

    def outline(uc, w, spring, lift):       # a cusped arch, as points from the left foot to the right foot
        shape = [(-1, 0), (-1, .1), (-.82, .34), (-.9, .5), (-.55, .78), (-.22, .82), (0, 1.0),
                 (.22, .82), (.55, .78), (.9, .5), (.82, .34), (1, .1), (1, 0)]
        return [front(uc + a * w, lift, spring + b * w * .75) for a, b in shape]

    for uc, w, sill in ((0, .66, floor + 2.2), (-2.25, .75, floor + 1.55), (2.25, .75, floor + 1.55)):
        outer, inner = outline(uc, w + .13, sill, .06), outline(uc, w, sill, .06)
        for i in range(len(outer) - 1):
            m.poly([outer[i], inner[i], inner[i + 1], outer[i + 1]], "stucco")
        if uc:
            for sg in (-1, 1):
                a, b = sorted((uc + sg * w, uc + sg * (w + .13)))
                front.box(m, a, b, -.01, .06, floor, sill, "stucco")
    front.box(m, -2.6, -1.9, -.01, .015, floor + .75, floor + 1.45, DARK)
    front.box(m, -2.7, -1.8, -.01, .12, floor + .65, floor + .75, STONE)
    doorframe(m, room, "east", 0, floor, 1.3, 2.2)
    for yy in (cy - 3.2, cy - 1.2, cy + 1.2, cy + 3.2):
        pillar(m, edge - .3, yy, floor, roof - .3, .17, STONE, rich=False)
        p.col.box(edge - .52, edge - .08, yy - .22, yy + .22, floor, roof - .3, STONE)
    slab = (room[0], edge, cy - 3.65, cy + 3.65)
    m.box(*slab, roof - .3, roof + .02, STONE)
    bands(m, slab, [(.02, roof), (.16, roof + .06), (.16, roof + .16), (.02, roof + .2)], STONE)
    top = Face(slab, "east")
    for u in (-3.0, -1.7, 1.7, 3.0):
        top.box(m, u - .30, u + .30, -.42, -.08, roof + .18, roof + .30, "whitewash")
        figure(m, top, u, -.30, roof + .30, .98, "whitewash", seated=True)
    top.box(m, -.62, .62, -.42, -.12, roof + .18, roof + 1.12, "whitewash")
    figure(m, top, 0, -.08, roof + .30, .76, "whitewash", seated=True)
    for u in (-.52, .52):
        top.box(m, u - .07, u + .07, -.14, .0, roof + .2, roof + 1.05, "whitewash")
    top.box(m, -.72, .72, -.42, .03, roof + 1.05, roof + 1.17, "whitewash")
    # the low vault behind, its ridge across the front, with a row of small points
    zr = height - .12
    vault = Face((room[0], room[1], room[2], room[3]), "east")
    barrel(m, vault, 0, -1.6, roof + .18, 5.8, 2.4, zr - roof - .18, "whitewash")
    for i in range(18):
        u = -2.75 + 5.5 * i / 17
        x, y, _ = vault(u, -1.6, 0)
        m.revolve(x, y, [(zr - .04, .13), (height, .01)], "whitewash", n=4)
    p.add(m, col=False)
    flight_to(p, "east", edge, cy - 1.2, cy + 1.2, floor, run, rails=False)
    image(p, Frame(room, "east"), WALL + .5, floor)


def nataraja(ctx):
    """A Maratha pillared hall with a flat roof, plastered parapet and a small vaulted crest."""
    D = ctx.D
    k = "subsidiary_shrines.nataraja_mandapa"
    rect = rect_of(D, "nataraja_mandapa")
    f = Frame(rect, "south")
    p = part(ctx, "nataraja_mandapa", "maratha")
    floor, height = D.v(f"{k}.floor_z"), D.v(f"{k}.height")
    x0, x1, y0, y1 = rect
    mid = (x0 + x1) / 2
    run = 1.5
    body = (x0 + .4, x1 - .4, y0 + run, y1 - .4)
    roof = height - 1.3
    s = Solid()
    s.add(*body, 0, floor, STONE)
    back = (body[0], body[1], body[3] - 4.0, body[3])
    s.add(*back, floor, roof - .3, "whitewash")
    s.cut(back[0] + WALL, back[1] - WALL, back[2] - .01, back[3] - WALL, floor, roof - .7)
    s.add(back[0], back[1], back[2], back[2] + .5, floor, roof - .3, "whitewash")
    s.cut(mid - 1.1, mid + 1.1, back[2] - .01, back[2] + .51, floor, floor + DOOR_H)
    p.solid(s)
    m = Mesh()
    plinth(m, body, floor - .004, STONE)
    nx = 4
    y = body[2] + .5
    while y < back[2] - 1.0:
        for i in range(nx):
            x = body[0] + .5 + (body[1] - body[0] - 1.0) * i / (nx - 1)
            pillar(m, x, y, floor, roof - .3, .20, STONE)
            p.col.box(x - .24, x + .24, y - .24, y + .24, floor, roof - .3, STONE)
        y += 2.6
    m.box(*body, roof - .3, roof, STONE)
    cornice(m, body, roof, .6, 1.4, STONE)
    bands(m, grow(body, -.15), [(0, roof + .28), (0, roof + .8), (.14, roof + .85), (.14, roof + 1.0), (-.05, roof + 1.03)], "stucco")
    south = Face(body, "south")
    kudu.add(m, south.shifted(0, roof + .95, -.25), 2.6, 1.35, .4, "stucco")
    for side in ("east", "west"):
        storey(m, back, floor, roof - .45, sides=(side,), pitch=1.6, figs=False, pots=False, mat="whitewash")
    p.add(m, col=False)
    flight_to(p, "south", body[2], mid - 1.3, mid + 1.3, floor, run)
    if floor > .7:
        guards(p, body, floor, [("south", mid - 1.55, mid + 1.55)])
    image(p, Frame(back, "south"), 2.6, floor)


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
    s.add(x0, x1, y0, y1, 0, floor, STONE)
    top = floor + height * .65
    s.add(x0, x1, y0, y1, floor, top, CARVED)
    s.cut(x0 + .3, x1 - .3, y0 + 1.3, y1 - .4, floor, top - .35)
    s.cut(cx - .65, cx + .65, y0 - .01, y0 + 1.31, floor, floor + 2.3)
    p.solid(s)
    m = Mesh()
    rect = (x0, x1, y0, y1)
    # base mouldings, only near the top so that they stay clear of the main base
    plinth(m, (x0, x1, y0, y1 - .25), floor * .52, CARVED, frieze=True)
    storey(m, (x0, x1, y0, y1 - .25), floor * .52, floor - .5, sides=("east", "west", "south"), pitch=1.0,
           figs=False, mat=CARVED, pw=.16)
    bands(m, rect, [(.02, floor - .55), (.20, floor - .45), (.20, floor - .30), (.08, floor - .24),
                    (.16, floor - .10), (.02, floor - .006)], CARVED)
    storey(m, rect, floor, top - .1, sides=("east", "west"), pitch=1.4, figs=False, mat=CARVED, pw=.18)
    storey(m, rect, floor, top - .1, sides=("south",), pitch=1.0, door=("south", 0, 1.5), figs=False, pots=False,
           mat=CARVED, pw=.18)
    cornice(m, (x0, x1, y0, y1 - .1), top + .02, .36, .9, CARVED)
    cy = (y0 + y1) / 2
    for dx in (-1, 1):
        for yy in (y0 + .35, y1 - .55):
            dome(m, cx + dx * 1.15, yy, top + .28, .28, .65, CARVED, ribs=False, nasi=False, gold=False)
    flat = 1 / math.cos(math.pi / 8)
    m.cylinder(cx, cy, .9 * flat, top + .25, top + 1.0, CARVED, n=8, phase=math.pi / 8)
    dome(m, cx, cy, top + .98, 1.25, floor + height - top + .1, CARVED)
    for side, sign in ((cx - width / 2 - GUARD, -1), (cx + width / 2 + GUARD, 1)):
        for zz in (.02, 1.45, 2.95):          # moulded courses along the flank of the stair
            start = s0 + (s1 - s0) * (zz + .30) / floor
            for lo, hi, out in ((0, .12, .10), (.12, .26, .17), (.26, .34, .08)):
                a, b = sorted((side - sign * .02, side + sign * out))
                m.box(a, b, start, y0 - .01, zz + lo, zz + hi, CARVED)
    p.add(m)
    flight(p, cx - width / 2, cx + width / 2, s0, s1, "y", 0.0, floor, steps, base=0.0)
    balustrades(p, cx - width / 2, cx + width / 2, s0, s1, "y", 0.0, floor, base=0.0)


def build(ctx):
    D = ctx.D
    s = "subsidiary_shrines"
    v = lambda k: D.v(f"{s}.{k}")
    subrahmanya(ctx)
    amman(ctx)
    chandikeshvara(ctx)
    ganesha(ctx)
    karuvurar(ctx)
    nataraja(ctx)
    small(ctx, "varahi", "north", "modern", 0.45, 2.85, v("varahi.height") + .5, 1.2, tiers=0, cell=2.8,
          upper="whitewash", wall="whitewash", ornament=False, gold=False)
    dakshinamurti(ctx)
    for name, q in ctx.parts.items():
        if name.endswith("-shrine"):
            print(f"{name}: {sum(len(f) - 2 for f in q.vis.faces)} triangles")
