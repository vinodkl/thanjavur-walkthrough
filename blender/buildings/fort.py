"""Fort wall, outer (Maratha) entrance and the invisible limits of the site."""
import math

from lib.geom import Mesh, Solid, rect

MERLON = (1.4, 2.6)  # merlon length and spacing: read off the ASI board drawing
BOUND = {"north": 150.0, "south": -117.0, "west": -161.0, "east": 283.0}  # inside the moat banks


def build(ctx):
    D = ctx.D
    wall(ctx)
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
    for piece in pieces:
        left, right = mitred(piece, t / 2), mitred(piece, -t / 2)
        m = Mesh()
        for i in range(len(piece) - 1):
            quad = [right[i], right[i + 1], left[i + 1], left[i]]
            m.prism(quad, 0, h, "granite")
            a, b = piece[i], piece[i + 1]
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
            s = 2.0
            while s + MERLON[0] < length - 2:
                pts = []
                for along, side in ((s, -1), (s + MERLON[0], -1), (s + MERLON[0], 1), (s, 1)):
                    pts.append((a[0] + ux * along - uy * side * (t / 2 - 0.4), a[1] + uy * along + ux * side * (t / 2 - 0.4)))
                m.prism(pts, h, h + mh, "granite")
                s += MERLON[1]
        p.add(m, col=True)


def gate(ctx):
    D = ctx.D
    p = ctx.part("maratha-entrance", "maratha-entrance", "maratha", "approximate")
    x0, x1 = D.v("maratha_entrance.x_min"), D.v("maratha_entrance.x_max")
    cy, w, h = D.v("maratha_entrance.centre_y"), D.v("maratha_entrance.width") / 2, D.v("maratha_entrance.height")
    aw, ah = D.v("maratha_entrance.arch_width") / 2, D.v("maratha_entrance.arch_height")
    s = Solid()
    s.add(x0, x1, cy - w, cy + w, 0, h - 1.0, "stucco")
    s.add(x0, x1 + 0.3, cy - w, cy + w, h - 1.6, h - 1.0, "whitewash")
    s.cut(x0 - 1, x1 + 1, cy - aw, cy + aw, 0, ah)
    s.add(x0 + 1, x1 - 1, cy - w + 1, cy + w - 1, h - 1.0, h - 0.5, "stucco")
    y = cy - w + 1.2
    while y < cy + w - 1.5:
        s.add(x0 + 1, x1 - 1, y, y + 0.8, h - 0.5, h, "stucco")
        y += 1.6
    for side in (-1, 1):  # flanking pilasters
        for off in (aw + 0.5, w - 1.4):
            a, b = sorted((cy + side * off, cy + side * (off + 0.6)))
            s.add(x1, x1 + 0.25, a, b, 0, h - 1.6, "whitewash")
    p.solid(s)
    # arched head of the opening: fill the two spandrels
    spring = ah - aw
    n = 8
    for side in (-1, 1):
        for i in range(n):
            a0, a1 = (math.pi / 2) * i / n, (math.pi / 2) * (i + 1) / n
            pts = [(cy + side * aw * math.cos(a0), spring + aw * math.sin(a0)),
                   (cy + side * aw * math.cos(a1), spring + aw * math.sin(a1)),
                   (cy + side * aw * math.cos(a1), ah), (cy + side * aw * math.cos(a0), ah)]
            if side < 0:
                pts = pts[::-1]
            # polygon in (y,z), extruded along x
            front = [(x1, y_, z_) for y_, z_ in pts]
            back = [(x0, y_, z_) for y_, z_ in pts]
            m = Mesh()
            m.poly(front[::-1], "stucco")
            m.poly(back, "stucco")
            for k in range(4):
                j = (k + 1) % 4
                m.poly([front[k], front[j], back[j], back[k]], "stucco")
            p.add(m)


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
