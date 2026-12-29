"""The crown of the tower: corner Nandis, octagonal neck, ribbed dome, horseshoe arches, gilded finial.

Carving is kept to what reads from 30-100 m: outline and deep shadows. Sizes not in dimensions.json
are estimated from reference/downloads/step3/tower-finial.jpg.
"""
import math

from lib.geom import Mesh

STONE, DARK = "granite", "granite-dark"
PLINTH = 0.30  # block under each bull, so that it clears the capstone edge seen from below
T8 = math.tan(math.pi / 8)


def cap_top_z(D):
    """Height where the capstone ends and the crown sits."""
    t = "vimana_tower"
    return (D.v(f"{t}.total_height")
            - D.v(f"{t}.finial.height")
            - D.v(f"{t}.dome.height")
            - D.v(f"{t}.neck.height"))


# ---------------------------------------------------------------- small shape helpers

def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _mul(a, k):
    return tuple(x * k for x in a)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    n = math.sqrt(sum(x * x for x in a)) or 1.0
    return _mul(a, 1 / n)


def _closed(m, verts, faces, mat, smooth):
    """Adds a closed surface, turned so that its faces point outward."""
    vol = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            vol += sum(x * y for x, y in zip(a, _cross(verts[f[i]], verts[f[i + 1]])))
    if vol < 0:
        faces = [f[::-1] for f in faces]
    m.indexed(verts, faces, mat, smooth=smooth)


def tube(m, path, radii, mat, n=8, smooth=True, side=None):
    """A closed loft along `path`; radii are (sideways, upright) half sizes at each point."""
    verts = []
    for i, p in enumerate(path):
        d = _unit(_sub(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]))
        ref = side or ((0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
        s = _unit(_cross(d, ref)) if side is None else _unit(side)
        t = _unit(_cross(s, d))
        a, b = radii[i]
        for k in range(n):
            q = 2 * math.pi * (k + 0.5) / n
            verts.append(_add(p, _add(_mul(s, a * math.cos(q)), _mul(t, b * math.sin(q)))))
    faces = []
    for i in range(len(path) - 1):
        for k in range(n):
            j = (k + 1) % n
            faces.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    faces.append(tuple(range(n))[::-1])
    faces.append(tuple(range((len(path) - 1) * n, len(path) * n)))
    _closed(m, verts, faces, mat, smooth)


def ball(m, c, rx, ry, rz, mat, n=8, rings=4, smooth=True):
    path, radii = [], []
    for i in range(rings + 1):
        a = -math.pi / 2 * 0.86 + math.pi * 0.86 * i / rings
        path.append((c[0], c[1], c[2] + rz * math.sin(a)))
        radii.append((rx * math.cos(a), ry * math.cos(a)))
    tube(m, path, radii, mat, n=n, smooth=smooth, side=(1, 0, 0))


class Face:
    """A wall frame at bearing `deg`: u right (seen from outside), v outward from radius r, z up."""

    def __init__(self, deg, r, z):
        a = math.radians(deg)
        self.n = (math.cos(a), math.sin(a), 0.0)
        self.s = (-math.sin(a), math.cos(a), 0.0)
        self.r, self.z = r, z

    def __call__(self, u, v, z):
        k = self.r + v
        return (self.n[0] * k + self.s[0] * u, self.n[1] * k + self.s[1] * u, self.z + z)

    def box(self, m, u0, u1, v0, v1, z0, z1, mat):
        self.slab(m, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], v0, v1, mat)

    def slab(self, m, outline, v0, v1, mat, back=True):
        """Extrudes an outline in (u, z), counter-clockwise seen from outside, from v0 out to v1."""
        front = [self(u, v1, z) for u, z in outline]
        rear = [self(u, v0, z) for u, z in outline]
        m.poly(front, mat)
        if back:
            m.poly(rear[::-1], mat)
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            m.poly([rear[i], rear[j], front[j], front[i]], mat)

    def point(self, m, u, z, ru, rz, v0, v1, mat):
        """A four-sided boss: a diamond in the wall plane with its apex at v1."""
        ring = [self(u + ru, v0, z), self(u, v0, z + rz), self(u - ru, v0, z), self(u, v0, z - rz)]
        tip = self(u, v1, z)
        for i in range(4):
            m.poly([ring[i], ring[(i + 1) % 4], tip], mat)

    def disc(self, m, u, z, r, v0, v1, mat, n=10, r1=None):
        r1 = r if r1 is None else r1
        ang = [2 * math.pi * i / n for i in range(n)]
        back = [self(u + r * math.cos(a), v0, z + r * math.sin(a)) for a in ang]
        front = [self(u + r1 * math.cos(a), v1, z + r1 * math.sin(a)) for a in ang]
        m.poly(front, mat)
        for i in range(n):
            j = (i + 1) % n
            m.poly([back[i], back[j], front[j], front[i]], mat)


# ---------------------------------------------------------------- Nandi

def bull():
    """A seated bull in local space: nose towards +x, its head turned towards +y, floor at z = 0.
    About 2 m long and 1.6 m to the horn tips."""
    m = Mesh()
    # body, rump to chest; the chest stands upright
    tube(m, [(-.96, 0, .42), (-.82, 0, .50), (-.50, 0, .56), (-.10, 0, .52), (.26, 0, .57), (.48, .01, .62), (.58, .02, .62)],
         [(.20, .22), (.40, .40), (.48, .46), (.44, .42), (.43, .50), (.34, .50), (.20, .36)], STONE, n=10)
    ball(m, (.16, 0, 1.04), .24, .23, .24, STONE, n=8, rings=4)  # hump
    # a short thick neck going up, then the head
    tube(m, [(.34, .02, .80), (.47, .05, 1.08), (.54, .09, 1.32)],
         [(.30, .30), (.23, .24), (.20, .20)], STONE, n=8)
    head = (.59, .12, 1.34)
    fwd = _unit((.74, .67, 0))
    lat = (-fwd[1], fwd[0], 0)

    def h(f, l, z):
        return (head[0] + fwd[0] * f + lat[0] * l, head[1] + fwd[1] * f + lat[1] * l, head[2] + z)

    tube(m, [h(-.16, 0, 0), h(.0, 0, .02), h(.16, 0, -.01), h(.26, 0, -.02), h(.30, 0, -.02)],
         [(.17, .17), (.27, .21), (.20, .17), (.18, .13), (.12, .08)], STONE, n=8)
    for s in (-1, 1):
        tube(m, [h(-.02, s * .15, .15), h(-.03, s * .25, .27), h(.02, s * .25, .38)],
             [(.055, .055), (.04, .04), (.008, .008)], STONE, n=5)                      # horn
        tube(m, [h(-.06, s * .18, .04), h(-.08, s * .35, .07), h(-.09, s * .44, .05)],
             [(.05, .04), (.09, .03), (.01, .01)], STONE, n=5)                          # ear
        ball(m, h(.11, s * .17, .06), .05, .05, .045, STONE, n=5, rings=2)            # eye
        # haunch, folded hind leg and foreleg
        ball(m, (-.62, s * .36, .44), .34, .24, .36, STONE, n=8, rings=4)
        tube(m, [(-.62, s * .50, .18), (-.20, s * .58, .13), (.14, s * .54, .10)],
             [(.13, .15), (.10, .11), (.07, .07)], STONE, n=6)
        tube(m, [(.45, s * .36, .34), (.84, s * .40, .17), (.62, s * .52, .09), (.42, s * .52, .08)],
             [(.13, .15), (.11, .14), (.09, .08), (.07, .07)], STONE, n=6)
    # garland and saddle cloth edge
    tube(m, [(.36, -.31, .90), (.60, -.18, .80), (.74, .03, .78), (.62, .27, .86), (.38, .34, .98)],
         [(.045, .045)] * 5, STONE, n=5)
    for x, r in ((-.30, .465), (.12, .460)):
        tube(m, [(x, math.cos(a) * r, .53 + math.sin(a) * r) for a in [math.pi * i / 8 for i in range(-1, 10)]],
             [(.03, .03)] * 11, STONE, n=4)
    tube(m, [(-.96, .02, .50), (-.96, .30, .30), (-.66, .62, .10), (-.34, .66, .07)],
         [(.06, .06), (.05, .05), (.04, .04), (.07, .06)], STONE, n=5)                  # tail
    return m


def nandis(m, D, z):
    """Two bulls per corner, lying along the two edges with their heads meeting at the corner."""
    n = D.v("vimana_tower.corner_nandis")
    half = D.v("vimana_tower.capstone_width") / 2
    one = bull()
    xs, zs = [v[0] for v in one.verts], [v[2] for v in one.verts]
    print("bull half width", round(max(abs(v[1]) for v in one.verts), 2))
    kl, kz = n["length"] / 2.0 * 1.02, (n["height"] + 0.22) / max(zs)
    ky = 0.95 * kl
    nose_u = half - 0.82                      # nose, measured along the edge
    across = half - 0.80                      # body centre line, in from the edge
    base = []
    for x, y, h in one.verts:
        base.append((nose_u - (max(xs) - x) * kl, across + y * ky, z + PLINTH - 0.01 + h * kz))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for swap in (False, True):
                flip = (sx * sy < 0) != swap
                verts = [((sx * p[1], sy * p[0], p[2]) if swap else (sx * p[0], sy * p[1], p[2])) for p in base]
                faces = [f[::-1] if flip else f for f in one.faces]
                m.indexed(verts, faces, STONE, smooth=True)
            x0, x1 = sorted((sx * (nose_u - 1.95), sx * (nose_u - .15)))
            y0, y1 = sorted((sy * (across - .50), sy * (across + .52)))
            for swap in (False, True):
                if swap:
                    m.box(y0, y1, x0, x1, z - .01, z + PLINTH - .003 * (1 + sx + sy * .5), STONE)
                else:
                    m.box(x0, x1, y0, y1, z - .01, z + PLINTH - .006, STONE)


# ---------------------------------------------------------------- neck

def octagon(a, c):
    """Apothem `a`, half width `c` of the four main faces; counter-clockwise from the east face."""
    pts = [(a, -c), (a, c), (c, a), (-c, a), (-a, c), (-a, -c), (-c, -a), (c, -a)]
    return pts


def eave_ring(a, c, d):
    """Main faces at apothem `a` and half width `c`, stepping back to diagonal faces at apothem `d`."""
    q = d * math.sqrt(2) - c
    quarter = [(a, -c), (a, c), (q, c), (c, q)]
    out = []
    for k in range(4):
        for x, y in quarter:
            for _ in range(k):
                x, y = -y, x
            out.append((x, y))
    return out


def pilaster(m, f, u, v, h, w=0.30):
    f.box(m, u - w * .72, u + w * .72, v - .05, v + w * .66, 0.0, .22, STONE)
    f.box(m, u - w / 2, u + w / 2, v - .05, v + w / 2, .22, h - .48, STONE)
    f.box(m, u - w * .68, u + w * .68, v - .05, v + w * .64, h - .48, h - .34, STONE)
    f.box(m, u - w * .45, u + w * .45, v - .05, v + w * .46, h - .34, h - .22, STONE)
    f.box(m, u - w * .9, u + w * .9, v - .05, v + w * .82, h - .22, h, STONE)


def figure(m, f, u, v, z, k, mat=STONE):
    """A seated deity: one leg folded, one hanging."""
    def p(du, dv, dz):
        return f(u + du * k, v + dv * k, z + dz * k)

    side = f.s
    tube(m, [p(0, 0, .30), p(0, 0, .55), p(0, 0, .80), p(0, -.01, .95)],
         [(.19 * k, .15 * k), (.13 * k, .11 * k), (.23 * k, .14 * k), (.09 * k, .09 * k)], mat, n=8, side=side)
    ball(m, p(0, .03, 1.10), .13 * k, .13 * k, .15 * k, mat)
    tube(m, [p(0, .01, 1.19), p(0, 0, 1.34), p(0, 0, 1.50)], [(.14 * k, .12 * k), (.10 * k, .09 * k), (.02, .02)],
         mat, n=8, side=side)
    for s in (-1, 1):
        tube(m, [p(s * .23, 0, .82), p(s * .36, .08, .58), p(s * .20, .24, .48)],
             [(.07 * k, .07 * k), (.055 * k, .055 * k), (.045 * k, .045 * k)], mat, n=5)
    tube(m, [p(-.08, .02, .30), p(-.46, .18, .28), p(.02, .30, .24)],
         [(.12 * k, .12 * k), (.10 * k, .10 * k), (.06 * k, .06 * k)], mat, n=6)
    tube(m, [p(.10, .02, .30), p(.24, .34, .34), p(.22, .36, -.10)],
         [(.12 * k, .12 * k), (.10 * k, .10 * k), (.06 * k, .06 * k)], mat, n=6)


def neck(m, D, z0):
    t = "vimana_tower"
    h = D.v(f"{t}.neck.height")
    a = D.v(f"{t}.neck.width") / 2 - 0.15
    c = 1.40
    m.prism(octagon(a, c), z0, z0 + h - 0.3, STONE)
    for ring_a, b0, b1 in ((a + .16, 0.0, .20), (a + .09, .20, .34)):   # plinth mouldings
        m.prism(octagon(ring_a, c + (ring_a - a) * T8), z0 + b0, z0 + b1, STONE)
    ph = h - 0.55                                                        # up to the eave
    for k in range(4):
        f = Face(90 * k, a, z0)
        for u in (-1.20, -0.74, 0.74, 1.20):
            pilaster(m, f, u, 0.0, ph, 0.27 if abs(u) < 1 else 0.30)
        f.box(m, -.58, .58, -.02, .03, .34, ph - .30, DARK)             # niche shadow
        f.box(m, -.66, .66, -.02, .34, .34, .56, STONE)                 # pedestal
        f.box(m, -.95, .95, -.02, .46, ph - .28, ph - .06, STONE)       # niche lintel
        f.slab(m, [(-.62, ph - .50), (-.40, ph - .40), (.40, ph - .40), (.62, ph - .50), (.62, ph - .26), (-.62, ph - .26)],
               -.02, .30, STONE)
        figure(m, f, 0.0, 0.16, .60, 1.08)
        for s in (-1, 1):                                                # small attendants
            figure(m, f, s * .97, 0.08, .34, 0.72)
        # diagonal face: two corner pilasters on the slanted wall
        d = (a + c) / math.sqrt(2)
        g = Face(90 * k + 45, d, z0)
        half = (a - c) / math.sqrt(2)
        for u in (-half + .20, half - .20):
            pilaster(m, g, u, 0.0, ph, 0.24)
        g.box(m, -.32, .32, -.02, .10, ph - .62, ph - .38, STONE)


def eave(m, D, z_top):
    """The overhanging cornice: curved soffit, studded fascia, projecting under each large arch."""
    def ring(grow):
        return eave_ring(3.86 + grow, 1.95 + grow * .6, 3.38 + grow)

    levels = [(z_top - .66, -.70), (z_top - .52, -.30), (z_top - .38, .0), (z_top - .08, .04), (z_top, -.12)]
    for (za, ga), (zb, gb) in zip(levels, levels[1:]):
        m.loft(ring(ga), za, ring(gb), zb, STONE)
    m.cap(ring(levels[-1][1]), z_top, STONE)
    m.cap(ring(levels[0][1]), levels[0][0], STONE, up=False)
    pts = ring(.02)
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        dx, dy = q[0] - p[0], q[1] - p[1]
        length = math.hypot(dx, dy)
        count = int(length / .42)
        if count < 2:
            continue
        deg = math.degrees(math.atan2(-dx, dy))
        nx, ny = dy / length, -dx / length
        for j in range(count):
            s = (j + .5) / count
            x, y = p[0] + dx * s, p[1] + dy * s
            f = Face(deg, x * nx + y * ny, z_top - .23)
            f.disc(m, x * f.s[0] + y * f.s[1], 0.0, .14, 0.0, .09, STONE, n=7, r1=.10)


# ---------------------------------------------------------------- dome

# (height fraction, radius fraction): the bulbous outline, with its two base mouldings.
PROFILE = [(0.0, .94), (.035, .985), (.06, .915), (.165, .915), (.19, .985), (.215, .97), (.30, 1.0), (.40, .995),
           (.49, .95), (.58, .89), (.67, .815), (.75, .725), (.82, .63), (.88, .535), (.93, .44), (.97, .35), (1.0, .26)]


class Dome:
    def __init__(self, D, z0):
        self.h = D.v("vimana_tower.dome.height")
        self.R = D.v("vimana_tower.dome.width") / 2 - 0.40      # apothem at the widest ring
        self.z0 = z0

    def r(self, t):
        for (ta, ra), (tb, rb) in zip(PROFILE, PROFILE[1:]):
            if t <= tb:
                return self.R * (ra + (rb - ra) * (t - ta) / (tb - ta))
        return self.R * PROFILE[-1][1]

    def at(self, deg, t, s=0.0, lift=0.0):
        """A point on the facet at bearing `deg`; s in [-1, 1] runs across it."""
        a = math.radians(deg)
        r = self.r(t)
        u = s * r * T8
        r += lift
        return (math.cos(a) * r - math.sin(a) * u, math.sin(a) * r + math.cos(a) * u, self.z0 + t * self.h)


def dome(m, D, z0):
    d = Dome(D, z0)
    ring = lambda r: octagon(r, r * T8)
    for (ta, _), (tb, _) in zip(PROFILE, PROFILE[1:]):
        m.loft(ring(d.r(ta)), z0 + ta * d.h, ring(d.r(tb)), z0 + tb * d.h, STONE)
    m.cap(ring(d.r(1.0)), z0 + d.h, STONE)

    # a net of thin raised diagonal lines over the smooth facets
    lo, hi, edge = .23, .955, .95
    slope, pitch = 4.3, .40                                # s per unit height; spacing of the lines in s
    for k in range(8):
        deg = 45 * k
        for way in (-1, 1):
            c = -edge - slope * (hi - lo)
            while c < edge + slope * (hi - lo):
                # the line s = c + way * slope * (t - lo) (mirrored family starts from the other side)
                t0, t1 = sorted(((-edge - c) / (way * slope) + lo, (edge - c) / (way * slope) + lo))
                t0, t1 = max(t0, lo), min(t1, hi)
                c += pitch
                if t1 - t0 < .015:
                    continue
                n = max(1, math.ceil((t1 - t0) / .05))
                prev = None
                for i in range(n + 1):
                    t = t0 + (t1 - t0) * i / n
                    sv = c - pitch + way * slope * (t - lo)
                    half = .05 / max(d.r(t) * T8, .1)
                    cur = (d.at(deg, t, sv - half, .004), d.at(deg, t, sv, .034), d.at(deg, t, sv + half, .004))
                    if prev:
                        m.poly([prev[0], prev[1], cur[1], cur[0]], STONE)
                        m.poly([prev[1], prev[2], cur[2], cur[1]], STONE)
                    prev = cur

    # eight ribs up the edges, each with a beaded crest, ending in a round flower
    for k in range(8):
        deg = 45 * k + 22.5
        a = math.radians(deg)
        out = (math.cos(a), math.sin(a), 0)
        corner = lambda tt, lift: (out[0] * (d.r(tt) / math.cos(math.pi / 8) + lift),
                                   out[1] * (d.r(tt) / math.cos(math.pi / 8) + lift), z0 + tt * d.h)
        ts = [.52, .58, .64, .70, .78, .85, .91, .96, 1.0]
        side = (-math.sin(a), math.cos(a), 0)
        tube(m, [corner(x, .02) for x in ts], [(.17, .09)] * len(ts), STONE, n=4, smooth=False, side=side)
        tube(m, [corner(x, .09) for x in ts], [(.055, .055)] * len(ts), STONE, n=4, smooth=False, side=side)
        for j in range(12):
            tt = .54 + .44 * j / 11
            ball(m, corner(tt, .13), .055, .055, .06, STONE, n=5, rings=2, smooth=False)
        # flower, facing straight out from the rib
        tt = .40
        f = Face(deg, d.r(tt) / math.cos(math.pi / 8) - .05, z0 + tt * d.h)
        f.disc(m, 0, 0, .50, -.20, .10, STONE, n=14)
        for j in range(14):
            q = 2 * math.pi * j / 14
            f.point(m, .56 * math.cos(q), .56 * math.sin(q), .13, .13, .05, .19, STONE)
        for j in range(12):                                   # raised ring
            q0, q1 = 2 * math.pi * j / 12, 2 * math.pi * (j + 1) / 12
            f.slab(m, [(.39 * math.cos(q0), .39 * math.sin(q0)), (.39 * math.cos(q1), .39 * math.sin(q1)),
                       (.28 * math.cos(q1), .28 * math.sin(q1)), (.28 * math.cos(q0), .28 * math.sin(q0))],
                   .09, .20, STONE, back=False)
        f.disc(m, 0, 0, .21, .09, .26, STONE, n=12, r1=.17)
        f.slab(m, [(-.30, .46), (.30, .46), (.10, .66), (0, .92), (-.10, .66)], -.15, .10, STONE)   # bud above
        ball(m, f(0, .10, .66), .13, .13, .14, STONE, n=6, rings=2)

    # row of heart-shaped petals in the sunk band above the eave
    for k in range(8):
        deg = 45 * k
        r = d.r(.11)
        f = Face(deg, r, z0 + .065 * d.h)
        wide = 2 * r * T8
        for j in range(3):
            u = (j - 1) * wide / 3.15
            f.slab(m, [(u, .02), (u + .27, .24), (u + .30, .40), (u + .17, .49), (u, .40),
                       (u - .17, .49), (u - .30, .40), (u - .27, .24)], -.05, .12, STONE, back=False)
        for t_band, lift in ((.035, .03), (.19, .03)):         # beaded edges of the two mouldings
            for j in range(9):
                p = d.at(deg, t_band, -0.9 + 1.8 * j / 8, lift)
                ball(m, p, .09, .09, .09, STONE, n=4, rings=2, smooth=False)


# ---------------------------------------------------------------- horseshoe arches

# right half of the outline, (u / width, z / height), from the foot up to the crown
HALF = [(.40, 0.0), (.50, .035), (.525, .12), (.48, .19), (.405, .175), (.37, .235), (.43, .33),
        (.465, .45), (.445, .58), (.37, .685), (.25, .755), (.12, .79)]


def arch(m, f, w, h, depth, detail):
    """A horseshoe gable with flame-edged scroll rim and a lion face at the top.

    `f` is the frame of its front plane; `depth` is how far the hood runs back into the dome.
    """
    outline = [(u * w, z * h) for u, z in HALF] + [(0.0, .80 * h)] + [(-u * w, z * h) for u, z in HALF[::-1]]
    front = .80 if detail else .45                             # thickness of the upright slab
    f.slab(m, outline, -front, 0.0, STONE)
    hood = [(u * .50, z * .86) for u, z in outline]          # narrow neck back to the dome, leaving a shadow gap
    f.slab(m, hood, -depth, -front, STONE)

    def band(pts, width, v0, v1):
        """A raised strip along a path, offset towards the inside."""
        inner = []
        for i, p in enumerate(pts):
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
            dx, dz = b[0] - a[0], b[1] - a[1]
            n = math.hypot(dx, dz) or 1
            inner.append((p[0] - dz / n * width, p[1] + dx / n * width))
        for i in range(len(pts) - 1):
            f.slab(m, [inner[i], pts[i], pts[i + 1], inner[i + 1]], v0, v1, STONE, back=False)

    rim = outline[5:len(outline) - 5]
    band(rim, .085 * w, -.02, .09 * w)

    # flames standing out all round the rim
    count = 13 if detail else 9
    lengths = [math.dist(a, b) for a, b in zip(outline, outline[1:])]
    lo, hi = sum(lengths[:4]), sum(lengths[:11])

    def along(s):
        for (a, b), ln in zip(zip(outline, outline[1:]), lengths):
            if s <= ln:
                k = s / ln
                return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
            s -= ln
        return outline[-1], (-1, 0)

    total = sum(lengths)
    for side in (0, 1):
        for i in range(count):
            s = lo + (hi - lo) * (i + .3) / count
            if side:
                s = total - s
            (u, z), (du, dz) = along(s)
            nu, nz = dz, -du                                   # outward
            up = -1 if side else 1                             # flames lick towards the crown
            tu, tz = du * up, dz * up
            L, half = .13 * w, .058 * w
            base_a = (u - tu * half - nu * .04 * w, z - tz * half - nz * .04 * w)
            base_b = (u + tu * half - nu * .04 * w, z + tz * half - nz * .04 * w)
            mid = (u + nu * L * .6 - tu * half * .7, z + nu * 0 + nz * L * .6 - tz * half * .7)
            tip = (u + nu * L * .85 + tu * half * 1.2, z + nz * L * .85 + tz * half * 1.2)
            pts = [base_a, base_b, tip, mid]
            if up < 0:
                pts = [base_b, base_a, mid, tip]
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
            if area < 0:
                pts = pts[::-1]
            f.slab(m, pts, -.14, .05, STONE, back=False)

    # curled scrolls at both feet
    for s in (-1, 1):
        path = []
        for i in range(11):
            q = math.pi * (1.5 - 1.8 * i / 10)
            rr = (.085 - .006 * i) * w
            path.append(f(s * (.40 * w + rr * math.cos(q)), .05, .11 * h + rr * math.sin(q)))
        tube(m, path, [(.028 * w - .0018 * i * w, .028 * w - .0018 * i * w) for i in range(11)], STONE, n=5)

    # a fan of small overlapping leaves round a plain niche at the bottom
    zc = .24 * h
    rows = ((.165, 9), (.235, 13), (.305, 17), (.375, 21)) if detail else ((.18, 8), (.27, 11), (.36, 15))
    size = 1.0 if detail else 1.2
    for row, (radius, n) in enumerate(rows):
        for j in range(n):
            q = math.radians(-22 + 224 * j / (n - 1))
            du, dz = math.cos(q), math.sin(q) * 1.3 * h / w
            norm = math.hypot(du, dz)
            ou, oz = du / norm, dz / norm                       # outward along the leaf
            u, z = radius * w * du, zc + radius * w * dz
            ln, wd = .064 * w * size, .034 * w * size
            v = .012 * row
            ring = [f(u - ou * ln, v, z - oz * ln), f(u + oz * wd, v, z - ou * wd),
                    f(u + ou * ln, v + .012 * w, z + oz * ln), f(u - oz * wd, v, z + ou * wd)]
            apex = f(u + ou * ln * .25, v + .037 * w, z + oz * ln * .25)
            for i in range(4):
                m.poly([ring[i], ring[(i + 1) % 4], apex], STONE)
    nw, z0n, z1n = .085 * w, .09 * h, .33 * h
    niche = [(-nw, z0n), (nw, z0n), (nw, z1n - nw * .7), (nw * .6, z1n - nw * .2), (0, z1n),
             (-nw * .6, z1n - nw * .2), (-nw, z1n - nw * .7)]
    f.slab(m, niche, -.02, .015, DARK, back=False)
    frame = niche[1:] + niche[:1]
    band(frame, -.035 * w, -.02, .085 * w)
    f.box(m, -nw * 1.7, nw * 1.7, -.02, .10 * w, z0n - .045 * h, z0n, STONE)

    # lion face (kirtimukha) between two upright crests that stand free against the sky
    k = w / 3.3
    zl = .815 * h

    def p(u, v, z):
        return f(u * k, v * k, zl + z * k)

    def blob(u, v, z, ru, rv, rz, n=8):
        # ru across the face, rv out from it
        path, radii = [], []
        for i in range(5):
            a = -1.3 + 2.6 * i / 4
            path.append(p(u, v, z + rz * math.sin(a)))
            radii.append((ru * k * math.cos(a), rv * k * math.cos(a)))
        tube(m, path, radii, STONE, n=n, side=f.s)

    blob(0, .10, .06, .48, .34, .38)
    blob(0, .38, -.02, .19, .19, .14, 6)                        # muzzle
    blob(0, .28, -.27, .32, .15, .10, 6)                        # lower jaw, leaving a dark mouth
    for s in (-1, 1):
        blob(s * .20, .38, .20, .13, .12, .13, 6)               # bulging eyes
        blob(s * .52, .08, .0, .24, .20, .27, 6)               # mane curls
        blob(s * .74, .02, -.22, .19, .15, .19, 6)
        crest = [(.14, .28), (.46, .14), (.80, .22), (.98, .40), (.76, .42), (.72, .58), (.88, .86),
                 (.62, .76), (.58, .94), (.66, 1.16), (.42, .98), (.30, .70), (.34, .52), (.16, .50)]
        pts = [(s * u * k, zl + z * k) for u, z in (crest if s > 0 else crest[::-1])]
        f.slab(m, pts, -.20 * k, .16 * k, STONE)
    f.slab(m, [(-.15 * k, zl + .36 * k), (.15 * k, zl + .36 * k), (0, zl + .74 * k)], -.06 * k, .28 * k, STONE)


def arches(m, D, z):
    face = D.v("vimana_tower.dome.width") / 2 + 0.45          # level with the front of the eave
    for k in range(4):
        arch(m, Face(90 * k, face, z - .02), 3.18, 2.85, 1.85, True)
        arch(m, Face(90 * k + 45, 3.38, z - .03), 1.65, 1.32, .80, False)


# ---------------------------------------------------------------- finial

def finial(m, D, total):
    t = "vimana_tower"
    H = D.v(f"{t}.finial.height")
    d = D.v(f"{t}.finial.max_diameter") / 2 + 0.04
    z0 = total - H

    def turn(profile, mat, n=24):
        rings = [(z0 + a * H, r * d) for a, r in profile]
        verts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for z, r in rings for i in range(n)]
        faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
                 for j in range(len(rings) - 1) for i in range(n)]
        m.indexed(verts, faces, mat, smooth=True)
        m.poly(verts[:n][::-1], mat)
        m.poly(verts[-n:], mat)

    turn([(-.015, .92), (.025, .96), (.04, .60), (.08, .42), (.125, .46)], "gilded")        # lotus seat and stem
    pot = [(.12, .50), (.16, .82), (.205, .97), (.255, 1.0), (.265, 1.045), (.285, 1.045), (.295, .99),
           (.345, .89), (.39, .66), (.415, .40)]
    turn(pot, "gilded")
    turn([(.40, .36), (.435, .34), (.45, .58), (.475, .60), (.49, .36), (.52, .33), (.54, .52), (.57, .50),
          (.585, .30), (.64, .34)], "gilded")
    turn([(.63, .40), (.665, .66), (.70, .62), (.715, .46)], "gilded")                   # collar
    for j in range(16):                                                                     # its petals
        a = 2 * math.pi * j / 16
        f = Face(math.degrees(a), .58 * d, z0 + .665 * H)
        f.slab(m, [(-.11 * d, .02 * H), (-.02, -.045 * H), (.02, -.045 * H), (.11 * d, .02 * H)], 0.0, .17 * d, "gilded")
    turn([(.71, .44), (.74, .54), (.79, .55), (.85, .46), (.91, .30), (.96, .15), (1.0, .02)], "mast-brass")


# ---------------------------------------------------------------- assembly

def collision(D, cap_top):
    """The simple solid the crown has always had: neck, dome and four gable blocks."""
    t = "vimana_tower"
    neck_h, dome_h = D.v(f"{t}.neck.height"), D.v(f"{t}.dome.height")
    m = Mesh()
    phase = math.pi / 8
    flat = 1 / math.cos(phase)  # widths are measured across the flats
    nw = D.v(f"{t}.neck.width") / 2 * flat
    m.cylinder(0, 0, nw, cap_top, cap_top + neck_h, STONE, n=8, phase=phase)
    z = cap_top + neck_h
    r = D.v(f"{t}.dome.width") / 2 * flat
    m.revolve(0, 0, [(z, r * 0.9), (z + dome_h * 0.18, r), (z + dome_h * 0.45, r * 0.93),
                     (z + dome_h * 0.72, r * 0.7), (z + dome_h * 0.92, r * 0.36), (z + dome_h, r * 0.13)],
              STONE, n=8, phase=phase)
    w = D.v(f"{t}.dome.width") / 2
    for face in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        cx, cy = face[0] * w, face[1] * w
        dx, dy = (0.35, 1.3) if face[0] else (1.3, 0.35)
        m.box(cx - dx, cx + dx, cy - dy, cy + dy, z + 0.1, z + 1.7, DARK)
        ex, ey = (0.35, 0.1) if face[0] else (0.1, 0.35)
        m.prism([(cx - dx, cy - dy), (cx + dx, cy - dy), (cx + dx, cy + dy), (cx - dx, cy + dy)], z + 1.7, z + 2.7, STONE,
                [(cx - ex, cy - ey), (cx + ex, cy - ey), (cx + ex, cy + ey), (cx - ex, cy + ey)])
    return m


def build(ctx):
    D = ctx.D
    t = "vimana_tower"
    total = D.v(f"{t}.total_height")  # the one height parameter
    cap_top = cap_top_z(D)
    dome_z = cap_top + D.v(f"{t}.neck.height")

    bulls = ctx.part("vimana-capstone-nandis", "vimana-tower", "chola", "approximate")
    m = Mesh()
    nandis(m, D, cap_top)
    bulls.add(m)

    crown = ctx.part("vimana-crown", "vimana-crown", "chola", "approximate")
    m = Mesh()
    neck(m, D, cap_top)
    eave(m, D, dome_z)
    dome(m, D, dome_z)
    arches(m, D, dome_z)
    crown.add(m)
    crown.add(collision(D, cap_top), vis=False, col=True)

    top = ctx.part("vimana-finial", "vimana-finial", "chola", D.conf(f"{t}.total_height", f"{t}.finial"))
    m = Mesh()
    finial(m, D, total)
    top.add(m)
    for p in (bulls, crown, top):
        print(f"{p.name}: {sum(len(f) - 2 for f in p.vis.faces)} triangles")
