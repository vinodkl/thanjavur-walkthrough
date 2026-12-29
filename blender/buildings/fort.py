"""Fort wall, outer (Maratha) entrance and the invisible limits of the site.

Looked at (reference/downloads/step4/cloister/): ye001, ye004, ye007, ye008 (CC BY 4.0), maratha, wall, moat
(look only). Sizes not in dimensions.json are read from those photos (approximate).
"""
import math
import random

from lib.carvings import figures
from lib.geom import Mesh, Solid

BOUND = {"north": 150.0, "south": -117.0, "west": -161.0, "east": 283.0}  # inside the moat banks
MERLON = (0.92, 1.24)  # width and spacing of the tall round-headed merlons (ye001, ye007)
FLANK_H = 6.5          # the high walls beside the outer gate, below the gate shoulders (ye007)
FORECOURT = 13.3       # the merlon walls along the forecourt, just off its paving


def build(ctx):
    wall(ctx)
    forecourt(ctx)
    gate(ctx)
    bounds(ctx)


def mitred(points, offset):
    """Offsets an open polyline sideways, mitring the joints so segments never overlap."""
    out = []
    for i, p in enumerate(points):
        normals = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if 0 <= a and b < len(points):
                dx, dy = points[b][0] - points[a][0], points[b][1] - points[a][1]
                n = math.hypot(dx, dy)
                normals.append((-dy / n, dx / n))
        nx, ny = sum(n[0] for n in normals) / len(normals), sum(n[1] for n in normals) / len(normals)
        k = offset / max(nx * nx + ny * ny, 0.3)
        out.append((p[0] + nx * k, p[1] + ny * k))
    return out


def merlons(m, a, b, side, z, height, thick=0.45, margin=0.8, loopholes=False):
    """Round-headed weathered merlons along a-b, set `side` metres to the left of the line (ye001, ye007)."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    w = MERLON[0] / 2
    n = int((length - 2 * margin) / MERLON[1])
    for i in range(n):
        c = margin + (i + 0.5) * (length - 2 * margin) / n
        outline = [(-w, 0.0), (w, 0.0), (w, height * 0.72), (w * 0.62, height * 0.93), (0.0, height),
                   (-w * 0.62, height * 0.93), (-w, height * 0.72)]

        def at(along, across, up):
            return (a[0] + ux * (c + along) - uy * across, a[1] + uy * (c + along) + ux * across, z + up)

        right = [at(u, side - thick / 2, v) for u, v in outline]
        left = [at(u, side + thick / 2, v) for u, v in outline]
        m.poly(right, "cloister-weathered")
        m.poly(left[::-1], "cloister-weathered")
        for k in range(1, len(outline)):
            j = (k + 1) % len(outline)
            mat = "shrine-weathered" if k in (2, 3, 4) else "cloister-weathered"
            m.poly([right[j], right[k], left[k], left[j]], mat)
        if loopholes:  # three small dark arrow-slit holes across each merlon (ye001, ye007)
            for u in (-w * 0.45, 0.0, w * 0.45):
                hw, z0, z1 = 0.055, height * 0.46, height * 0.58
                r_q = [at(u - hw, side - thick / 2 - 0.015, z0), at(u + hw, side - thick / 2 - 0.015, z0),
                       at(u + hw, side - thick / 2 - 0.015, z1), at(u - hw, side - thick / 2 - 0.015, z1)]
                l_q = [at(u + hw, side + thick / 2 + 0.015, z0), at(u - hw, side + thick / 2 + 0.015, z0),
                       at(u - hw, side + thick / 2 + 0.015, z1), at(u + hw, side + thick / 2 + 0.015, z1)]
                m.poly(r_q, "granite-dark")
                m.poly(l_q, "granite-dark")


def wall(ctx):
    D = ctx.D
    p = ctx.part("fort-wall", "fort-wall", "maratha", "approximate")
    h, t, mh = D.v("fort_wall.height"), D.v("fort_wall.thickness"), D.v("fort_wall.merlon_height")
    chain = D.v("fort_wall.polyline_xy")[::-1] + D.v("fort_wall.east_face_polyline_xy")[1:]
    cy = D.v("maratha_entrance.centre_y")
    half_gate = D.v("maratha_entrance.width") / 2 - 0.3
    pieces, current = [], [chain[0]]
    for a, b in zip(chain, chain[1:]):
        # open the run where the outer entrance stands
        if a[0] > 275 and b[0] > 275 and min(a[1], b[1]) < cy < max(a[1], b[1]):
            at = lambda y: [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y]
            lo, hi = sorted((cy - half_gate, cy + half_gate), reverse=b[1] < a[1])
            current.append(at(lo))
            pieces.append(current)
            current = [at(hi), b]
        else:
            current.append(b)
    pieces.append(current)
    if len(pieces) != 2:
        raise ValueError("the outer entrance did not cut the fort wall")
    rng = random.Random(67)
    for piece in pieces:
        left, right = mitred(piece, t / 2), mitred(piece, -t / 2)
        m = Mesh()
        for i in range(len(piece) - 1):
            quad = [right[i], right[i + 1], left[i + 1], left[i]]
            a, b = piece[i], piece[i + 1]
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
            flank = a[0] > 275 and b[0] > 275
            high = FLANK_H if flank else h
            m.prism(quad, 0, high, "granite")  # export turns this into the dark red-brown fort stone
            # weathered dark stone plinth & upper stone string course on the outer face (wall.jpg, ye001)
            out_r = [right[i], right[i + 1]]
            nx, ny = uy, -ux  # outward normal (right-hand side of a->b)
            for z0, z1, proud, mat in ((0.0, 0.72, 0.14, "hall-upper"), (high - 0.32, high, 0.08, "hall-upper")):
                p0 = (out_r[0][0] + nx * proud, out_r[0][1] + ny * proud)
                p1 = (out_r[1][0] + nx * proud, out_r[1][1] + ny * proud)
                m.prism([p0, p1, out_r[1], out_r[0]], z0, z1, mat)
            if flank:  # weathered plastered coping with dark streaks (ye007, ye008)
                cap = [mitred(piece, k)[i:i + 2] for k in (-t / 2 - 0.12, t / 2 + 0.12)]
                m.prism([cap[0][0], cap[0][1], cap[1][1], cap[1][0]], high, high + 0.35, "cloister-weathered")
                continue
            # the merlons stand on the outer (right-hand) edge of the wall
            merlons(m, a, b, -(t / 2 - 0.3), h, mh, margin=1.8 if length > 6 else 0.6,
                    loopholes=(a[0] > 240 or b[0] > 240))
            # square bastions at intervals on the outer face
            count = int(length // 55) if length > 55 else (1 if length > 32 and a[0] > 245 else 0)
            for k in range(count):
                c = (k + 0.5) * length / count

                def at(along, out, ux=ux, uy=uy, a=a, c=c):
                    return (a[0] + ux * (c + along) + uy * out, a[1] + uy * (c + along) - ux * out)

                ring = [at(-3.0, t / 2 - 0.05), at(-2.5, t / 2 + 2.2), at(2.5, t / 2 + 2.2), at(3.0, t / 2 - 0.05)]
                m.prism(ring, 0, h + 0.15, "granite")
                for q0, q1 in ((ring[0], ring[1]), (ring[1], ring[2]), (ring[2], ring[3])):
                    merlons(m, q0, q1, 0.28, h + 0.15, mh, margin=0.15)
        p.add(m, col=False)
        col = Mesh()
        for i in range(len(piece) - 1):
            flank = piece[i][0] > 275 and piece[i + 1][0] > 275
            col.prism([right[i], right[i + 1], left[i + 1], left[i]], 0, FLANK_H if flank else h + mh, "granite")
        p.add(col, vis=False, col=True)


def forecourt(ctx):
    """The low walls with round-headed merlons on both sides of the approach to the outer gate (ye007)."""
    D = ctx.D
    p = ctx.part("forecourt-walls", "fort-wall", "maratha", "approximate")
    cy = D.v("maratha_entrance.centre_y")
    x0, x1 = D.v("maratha_entrance.x_max") + 0.4, D.v("moat.east.x_max") - 2.0
    for side in (-1, 1):
        y = cy + side * FORECOURT
        m = Mesh()
        m.box(x0, x1, y - 0.35, y + 0.35, 0.0, 1.0, "fort-stone")
        merlons(m, (x0, y), (x1, y), 0.0, 1.0, 1.35, thick=0.5, margin=0.1, loopholes=True)
        p.add(m, col=True)


def arch(cy, half, spring, n=16):
    """Points (y, z) of a round arch head from the south springing over to the north one."""
    return [(cy - half * math.cos(math.pi * i / n), spring + half * math.sin(math.pi * i / n)) for i in range(n + 1)]


def upright(m, x, pts, mat, out=1):
    """A polygon in the plane x = const facing east (out = 1) or west; pts counter-clockwise as (y, z) seen from
    the east."""
    w = [(x, y, z) for y, z in pts]
    m.poly(w if out > 0 else w[::-1], mat)


def niche(m, x, y, z, w, h, out, figure=None):
    """A little arched shrine standing proud of the gable, with a seated or standing figure (ye008)."""
    def at(u, v, up):
        return (x + out * v, y + out * u, z + up)

    m.poly([at(u, 0.14, up) for u, up in ((-w / 2, 0.0), (w / 2, 0.0), (w / 2, h * 0.64), (-w / 2, h * 0.64))], "gate-shade")
    a, b = at(-w * 0.62, 0.0, -0.12), at(w * 0.62, 0.42, 0.0)
    m.box(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z - 0.12, z, "gate-stucco")
    for u in (-w / 2, w / 2 - 0.13):
        a, b = at(u, 0.0, 0.0), at(u + 0.13, 0.28, h * 0.62)
        m.box(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z, z + h * 0.62, "stucco")
    outer = [(-w * 0.62, h * 0.62), (-w * 0.55, h * 0.82), (-w * 0.3, h * 0.96), (0.0, h * 1.12),
             (w * 0.3, h * 0.96), (w * 0.55, h * 0.82), (w * 0.62, h * 0.62)]
    front = [at(u, 0.3, v) for u, v in outer]
    back = [at(u, 0.0, v) for u, v in outer]
    m.poly(front[::-1], "gate-stucco")
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        m.poly([back[i], back[j], front[j], front[i]], "stucco")
    if figure:
        figures.add(m, figure, lambda u, v, up: at(u, v + 0.32, up), h * 0.72, "stucco")


def shell(m, x, y, z, r, out, mat="gate-stucco"):
    """A fan of ribs, like the shell over a niche."""
    ribs = 7
    for i in range(ribs):
        a0, a1 = math.pi * i / ribs, math.pi * (i + 0.8) / ribs
        am = (a0 + a1) / 2
        upright(m, x + out * 0.02 * (i % 2), [(y, z), (y - r * math.cos(a0) * 0.8, z + r * math.sin(a0) * 0.8),
                                              (y - r * math.cos(am) * 1.08, z + r * math.sin(am) * 1.08),
                                              (y - r * math.cos(a1) * 0.8, z + r * math.sin(a1) * 0.8)][::-1],
                mat if i % 2 else "stucco", out)


def curl(m, x, y, z, r, hand, out):
    """A spiral scroll in relief: a ribbon winding inward."""
    pts = []
    for i in range(14):
        a = i * 0.62
        k = r * (1 - i / 17)
        pts.append(((k * math.cos(a) * hand, k * math.sin(a)), (k * 0.66 * math.cos(a) * hand, k * 0.66 * math.sin(a))))
    for (o0, i0), (o1, i1) in zip(pts, pts[1:]):
        quad = [(y + o0[0], z + o0[1]), (y + o1[0], z + o1[1]), (y + i1[0], z + i1[1]), (y + i0[0], z + i0[1])]
        area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(quad, quad[1:] + quad[:1]))
        upright(m, x, quad if area > 0 else quad[::-1], "gate-stucco", out)


def urn(m, x, y, z, size):
    m.revolve(x, y, [(z, 0.2 * size), (z + 0.12 * size, 0.12 * size), (z + 0.35 * size, 0.3 * size),
                     (z + 0.6 * size, 0.22 * size), (z + 0.7 * size, 0.09 * size), (z + 0.85 * size, 0.17 * size),
                     (z + 1.15 * size, 0.02)], "stucco", n=8)


def crest_extras(m, x1, cy, height_at, top):
    """Shells, scrolls, small figures and urns crowding the gable of the outer face (ye008)."""
    face = x1 + 0.3
    for y, z, r in ((0.0, 11.75, 0.62), (-1.75, 11.05, 0.45), (1.75, 11.05, 0.45), (-3.3, 10.3, 0.4), (3.3, 10.3, 0.4),
                    (-4.75, 9.2, 0.36), (4.75, 9.2, 0.36)):
        shell(m, face, cy + y, z, r, 1)
    for side in (-1, 1):
        for y, z, r in ((0.85, 11.35, 0.32), (2.55, 10.35, 0.36), (4.0, 9.35, 0.3), (5.75, 8.75, 0.42),
                        (7.6, top + 0.45, 0.4)):
            curl(m, x1 + 0.17, cy + side * y, z, r, -side, 1)
        for y, z, size in ((0.9, 9.95, 0.55), (2.5, 9.35, 0.55), (4.15, 8.55, 0.55), (5.6, 8.0, 0.7), (1.5, 9.35, 0.42),
                           (3.45, 8.75, 0.42)):
            figures.add(m, "stucco_standing" if size > 0.5 else "stucco_seated",
                        lambda u, v, up, y=cy + side * y, z=z: (x1 + 0.05 + v, y + u, z + up), size, "stucco")
        for y, size in ((8.55, 1.15), (5.1, 0.75)):
            urn(m, x1 - 0.25, cy + side * y, height_at(cy + side * y) + 0.02, size)


def sentry(part, x, cy, y):
    """One of the two small domed shrines standing against the gate's outer face (ye008)."""
    y += cy
    s = Solid()
    s.add(x, x + 1.6, y - 1.4, y + 1.4, 0.0, 3.3, "stucco")
    s.cut(x + 0.7, x + 2.0, y - 0.6, y + 0.6, 0.25, 2.1)
    part.solid(s)
    m = Mesh()
    for i in range(6):  # arched head of the doorway
        a0, a1 = math.pi * i / 6, math.pi * (i + 1) / 6
        upright(m, x + 1.601, [(y - 0.6 * math.cos(a0), 2.1 - 0.6 + 0.6 * math.sin(a0)),
                               (y - 0.6 * math.cos(a1), 2.1 - 0.6 + 0.6 * math.sin(a1)),
                               (y - 0.6 * math.cos(a1), 2.1), (y - 0.6 * math.cos(a0), 2.1)], "stucco")
    upright(m, x + 0.72, [(y - 0.6, 0.25), (y + 0.6, 0.25), (y + 0.6, 2.1), (y - 0.6, 2.1)], "granite-dark")
    m.box(x - 0.05, x + 1.95, y - 1.75, y + 1.75, 3.3, 3.55, "granite-dark")
    m.box(x, x + 1.7, y - 1.3, y + 1.3, 3.55, 3.8, "cloister-weathered")
    m.revolve(x + 0.85, y, [(3.8, 1.0), (4.2, 1.02), (4.6, 0.75), (4.9, 0.3), (5.0, 0.12)], "shrine-weathered", n=12)
    m.revolve(x + 0.85, y, [(5.0, 0.08), (5.15, 0.15), (5.4, 0.02)], "shrine-weathered", n=6)
    part.add(m)


def gate(ctx):
    """A plain ochre-plastered block with one tall round arch; over it a curving gable crowded with stucco
    shrines and figures."""
    D = ctx.D
    p = ctx.part("maratha-entrance", "maratha-entrance", "maratha", "approximate")
    x0, x1 = D.v("maratha_entrance.x_min"), D.v("maratha_entrance.x_max")
    cy, w, h = D.v("maratha_entrance.centre_y"), D.v("maratha_entrance.width") / 2, D.v("maratha_entrance.height")
    aw, ah = D.v("maratha_entrance.arch_width") / 2, D.v("maratha_entrance.arch_height")
    spring = ah - aw
    top = h - 0.7  # flat shoulders of the block

    s = Solid()
    s.add(x0, x1, cy - w, cy + w, 0, top, "stucco")
    s.cut(x0 - 1, x1 + 1, cy - aw, cy + aw, 0, ah)
    p.solid(s, vis=False)
    s = Solid()
    s.add(x0, x1, cy - w, cy + w, 0, spring, "stucco")
    s.cut(x0 - 1, x1 + 1, cy - aw, cy + aw, 0, spring + 1)
    p.solid(s, col=False)

    m = Mesh()
    head = arch(cy, aw, spring)
    # outline of the block and gable above the springing, one point per arch point
    n = len(head) - 1
    crown = [(-w, top), (-w * 0.74, top), (-w * 0.56, top + 0.15), (-5.0, top + 0.9), (-4.5, 9.5), (-3.9, 9.7),
             (-3.4, 10.4), (-2.3, 10.7), (-1.6, 11.3), (0.0, 11.45)]
    crown += [(-y, z) for y, z in crown[-2::-1]]
    skyline = [(cy + y, z) for y, z in crown]

    def height_at(y):
        for (ya, za), (yb, zb) in zip(skyline, skyline[1:]):
            if ya <= y <= yb:
                return za + (zb - za) * (y - ya) / (yb - ya)
        return top

    # both faces and the roof: strips between the arch (or springing line) and the skyline
    cuts = sorted({round(y, 4) for y, _ in skyline} | {round(y, 4) for y, _ in head})

    def arch_z(y):
        d = min(abs(y - cy), aw)
        return spring + math.sqrt(max(aw * aw - d * d, 0.0)) if abs(y - cy) <= aw + 1e-3 else spring

    for ya, yb in zip(cuts, cuts[1:]):
        inside = abs((ya + yb) / 2 - cy) < aw
        za, zb = (arch_z(ya), arch_z(yb)) if inside else (spring, spring)
        quad = [(ya, za), (yb, zb), (yb, height_at(yb)), (ya, height_at(ya))]
        upright(m, x1, quad, "stucco", 1)
        upright(m, x0, quad, "stucco", -1)
        m.poly([(x0, ya, height_at(ya)), (x1, ya, height_at(ya)), (x1, yb, height_at(yb)), (x0, yb, height_at(yb))],
               "stucco")
    for side in (-1, 1):  # ends of the block
        y = cy + side * w
        q = [(x0, y, spring), (x1, y, spring), (x1, y, top), (x0, y, top)]
        m.poly(q if side < 0 else q[::-1], "stucco")
    for (ya, za), (yb, zb) in zip(head, head[1:]):  # the vault
        m.poly([(x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za)], "gate-stucco")
    for n_, face, out in ((0, x1, 1), (1, x0, -1)):
        # moulded band round the arch with a row of small leaves outside it
        xa = face + out * 0.22
        for k, (inner, outer_r, x) in enumerate(((aw, aw + 0.28, xa), (aw + 0.28, aw + 0.52, face + out * 0.12))):
            a, b = arch(cy, inner, spring), arch(cy, outer_r, spring)
            for i in range(n):
                upright(m, x, [a[i], a[i + 1], b[i + 1], b[i]], "gate-stucco", out)
                q = [(face, *b[i]), (x, *b[i]), (x, *b[i + 1]), (face, *b[i + 1])]
                m.poly(q if out > 0 else q[::-1], "gate-stucco")
        teeth = arch(cy, aw + 0.52, spring, 30)
        tips = arch(cy, aw + 0.85, spring, 60)[1::2]
        for i in range(30):
            upright(m, face + out * 0.1, [teeth[i], teeth[i + 1], tips[i]], "stucco", out)
        # string course across the block at the springing, and pilasters
        for side in (-1, 1):
            for y0_, y1_ in ((aw + 0.55, w),):
                a, b = sorted((cy + side * y0_, cy + side * y1_))
                for z0_, z1_, proud in ((top - 0.28, top, 0.28), (6.0, 6.14, 0.12), (top - 0.62, top - 0.52, 0.16)):
                    lo, hi = sorted((face, face + out * proud))
                    m.box(lo, hi, a, b, z0_, z1_, "gate-stucco")
            for off in (aw + 0.6, w - 0.7):
                a, b = sorted((cy + side * off, cy + side * (off + 0.5)))
                lo, hi = sorted((face, face + out * 0.13))
                m.box(lo, hi, a, b, 0.0, top - 0.28, "stucco")
        # the crest: five arched shrines stepping up to the middle, figures and bulls on the shoulders
        for y, z, wide, tall, fig in ((0.0, 10.3, 1.5, 1.7, "stucco_standing"), (-1.75, 9.9, 1.15, 1.35, "stucco_standing"),
                                      (1.75, 9.9, 1.15, 1.35, "stucco_standing"), (-3.3, 9.3, 1.05, 1.15, "stucco_seated"),
                                      (3.3, 9.3, 1.05, 1.15, "stucco_seated"), (-4.75, 8.3, 0.95, 1.0, "stucco_seated"),
                                      (4.75, 8.3, 0.95, 1.0, "stucco_seated")):
            niche(m, face - out * 0.12, cy + y, z - 0.2, wide, tall, out, fig)
        # a second, lower row of small shrines over the flanks of the arch, and curled ends to the gable
        for y, z in ((-3.7, 8.0), (3.7, 8.0), (-2.75, 9.0), (2.75, 9.0)):
            niche(m, face - out * 0.12, cy + y, z - 0.2, 0.62, 0.75, out, "stucco_seated")
        for side in (-1, 1):
            for y, z, r in ((5.3, top + 0.35, 0.45), (4.55, 9.45, 0.32), (3.4, 10.3, 0.26)):
                ring = [(cy + side * y + r * math.cos(k * math.pi / 4), z + r * math.sin(k * math.pi / 4)) for k in range(8)]
                upright(m, face + out * 0.14, ring, "gate-stucco", out)
                upright(m, face + out * 0.16, [(cy + side * y + (p - cy - side * y) * 0.45, z + (q - z) * 0.45)
                                               for p, q in ring], "gate-shade", out)
            for off, size in ((6.2, 1.05), (7.1, 0.75)):
                base_z = height_at(cy + side * off)
                figures.add(m, "stucco_seated", lambda u, v, up, y=cy + side * off, z=base_z, f=face, o=out:
                            (f - o * 0.1 + o * v, y + o * u, z + up), size, "stucco")
            y = cy + side * 8.1  # couchant bull at each end
            m.box(face - 0.55, face + 0.1, y - 0.55, y + 0.55, top, top + 0.45, "stucco")
            a, b = sorted((y - side * 0.55, y - side * 0.2))
            m.box(face - 0.45, face, a, b, top + 0.45, top + 0.95, "stucco")
    crest_extras(m, x1, cy, height_at, top)
    # ridge with its row of pots
    for k in range(-3, 4):
        y = k * 0.45
        base = height_at(cy + y) - 0.06
        m.revolve((x0 + x1) / 2, cy + y, [(base, 0.12), (base + 0.22, 0.2), (base + 0.45, 0.08), (base + 0.62, 0.02)],
                  "stucco", n=8)
    p.add(m)
    sentry(p, x1, cy, -(aw + 3.1))
    sentry(p, x1, cy, aw + 3.1)


def bounds(ctx):
    D = ctx.D
    p = ctx.part("site-bounds", "site-bounds", "unknown", "approximate")
    n, s, w, e = BOUND["north"], BOUND["south"], BOUND["west"], BOUND["east"]
    cy = D.v("maratha_entrance.centre_y")
    cw = D.v("moat.causeway.width") / 2
    end = D.v("moat.causeway.x_max") - 1
    t = 0.5
    for box in ((w - t, e, s - t, s), (w - t, e, n, n + t), (w - t, w, s, n),
                (e, e + t, s, cy - cw), (e, e + t, cy + cw, n),
                (e, end, cy - cw - t, cy - cw), (e, end, cy + cw, cy + cw + t), (end, end + t, cy - cw - t, cy + cw + t)):
        p.rail(*box, -1.0, height=6)
