"""Courtyard furniture on the axis: raised platform, mast, altar, dais."""
import math
import random

from lib.geom import Mesh, Solid, circle, rect


def _sheet(m, rows, mat, closed=False):
    """A smooth surface through rows of points; u runs along a row, each next row is above it (seen from outside)."""
    n = len(rows[0])
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
             for j in range(len(rows) - 1) for i in range(n if closed else n - 1)]
    m.indexed([p for row in rows for p in row], faces, mat)


def _turned(m, cx, cy, profile, mat, n):
    """profile = [(z, radius)] rising; one smooth band, so make a separate call at every sharp edge."""
    _sheet(m, [[(x, y, z) for x, y in circle(cx, cy, rad, n)] for z, rad in profile], mat, closed=True)


def _blob(m, at, size, mat, n=8, k=5):
    """A rounded lump: an ellipsoid with half-sizes `size`."""
    rows = []
    for j in range(k + 1):
        lat = math.pi * (j / k - 0.5)
        c = max(math.cos(lat), 0.05)
        rows.append([(at[0] + size[0] * c * math.cos(2 * math.pi * i / n),
                      at[1] + size[1] * c * math.sin(2 * math.pi * i / n),
                      at[2] + size[2] * math.sin(lat)) for i in range(n)])
    _sheet(m, rows, mat, closed=True)


def _tube(m, path, radii, mat, side, n=5):
    """A bent round bar through `path` (points in one upright plane whose sideways direction is `side`)."""
    rows = []
    for i, (p, rad) in enumerate(zip(path, radii)):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        t = [b[c] - a[c] for c in range(3)]
        length = math.sqrt(sum(c * c for c in t))
        t = [c / length for c in t]
        up = (side[1] * t[2] - side[2] * t[1], side[2] * t[0] - side[0] * t[2], side[0] * t[1] - side[1] * t[0])
        rows.append([tuple(p[c] + rad * (math.cos(2 * math.pi * k / n) * side[c] + math.sin(2 * math.pi * k / n) * up[c])
                           for c in range(3)) for k in range(n)])
    # the ring turns from `side` towards side x t, so rows that follow t face outwards
    _sheet(m, rows[::-1], mat, closed=True)


def _elephant(m, cx, cy, z, angle):
    """A small elephant leaping out from a corner, facing `angle`; its front feet are in the air."""
    ca, sa = math.cos(angle), math.sin(angle)
    side = (-sa, ca, 0.0)

    def at(out, over, up):
        return (cx + ca * out - sa * over, cy + sa * out + ca * over, z + up)

    mat = "mast-brass"
    _tube(m, [at(0.50, 0, -0.14), at(0.59, 0, -0.12), at(0.69, 0, -0.08), at(0.75, 0, -0.06)],
          [0.04, 0.085, 0.08, 0.05], mat, side, n=7)  # body
    _blob(m, at(0.78, 0, -0.01), (0.075, 0.075, 0.08), mat, n=7, k=4)  # head
    _tube(m, [at(0.83, 0, -0.01), at(0.89, 0, -0.07), at(0.93, 0, -0.08), at(0.96, 0, -0.02), at(0.95, 0, 0.05)],
          [0.035, 0.027, 0.021, 0.017, 0.012], mat, side)  # trunk
    for s in (-1, 1):
        _tube(m, [at(0.76, 0.05 * s, 0.01), at(0.73, 0.11 * s, 0.0), at(0.73, 0.11 * s, -0.07)],
              [0.022, 0.035, 0.012], mat, side)  # ear
        _tube(m, [at(0.72, 0.045 * s, -0.11), at(0.82, 0.05 * s, -0.14), at(0.85, 0.05 * s, -0.20)],
              [0.035, 0.027, 0.024], mat, side)  # front leg
        _tube(m, [at(0.55, 0.05 * s, -0.14), at(0.55, 0.055 * s, -0.22), at(0.52, 0.055 * s, -0.27)],
              [0.042, 0.03, 0.028], mat, side)  # hind leg


def _scaled_roof(m, fx, fy, z0, z1, eave, neck):
    """Square roof with a swelling profile, eaves that sweep up at the corners, and rows of rounded scales."""
    def point(face, u, v, lift=0.0):  # u -1..1 across a face, v 0 eave .. 1 neck
        half = neck + (eave - neck) * (1 - v) ** 0.7 * (1 + 0.6 * v) + lift
        z = z0 + (z1 - z0) * v ** 0.75 + (0.11 * abs(u) ** 3 + 0.035 * max(0.0, 1 - 9 * u * u)) * (1 - v) ** 2 + lift * 0.3
        x, y = ((half, u * half), (-u * half, half), (-half, -u * half), (u * half, -half))[face]
        return (fx + x, fy + y, z)

    across, up = 10, 6
    for face in range(4):
        _sheet(m, [[point(face, 2 * i / across - 1, j / up) for i in range(across + 1)] for j in range(up + 1)], "mast-bronze")
        for j in range(up - 1):
            count = 8 - j // 2
            w = 2 / count
            for i in range(count + (j % 2)):
                mid = -1 + w * (i + 0.5 - 0.5 * (j % 2))
                left, right = max(-1.0, mid - w * 0.46), min(1.0, mid + w * 0.46)
                a, b = point(face, left, (j + 1.15) / up, 0.004), point(face, right, (j + 1.15) / up, 0.004)
                c, d = point(face, right, (j + 0.45) / up, 0.03), point(face, left, (j + 0.45) / up, 0.03)
                tipped = point(face, (left + right) / 2, j / up, 0.05)
                m.poly([d, c, b, a], "mast-bronze")
                m.poly([d, tipped, c], "mast-copper-dark")
        _tube(m, [point(face, i / 4 - 1, 0.0, 0.015) for i in range(9)], [0.028] * 9, "mast-copper-dark",
              ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))[face])  # rolled eave edge
        m.poly([point(face, -1, 0), (fx, fy, z0 + 0.04), point(face, 1, 0)], "mast-copper-dark")  # underside
        _blob(m, point(face, 1, 0.0, 0.01), (0.04, 0.04, 0.055), "mast-brass", n=6, k=4)


def _shrine(fx, fy, z0, r):
    """The foot of the flag mast: round base, elephant brackets, a little open shrine and its scaled roof."""
    m = Mesh()
    # rounded base: brass foot, swelling copper bowl with petals, brass neck
    _turned(m, fx, fy, [(z0, 0.54), (z0 + 0.04, 0.56), (z0 + 0.08, 0.50)], "mast-brass", 24)
    _turned(m, fx, fy, [(z0 + 0.08, 0.44), (z0 + 0.13, 0.52), (z0 + 0.19, 0.50), (z0 + 0.24, 0.38)], "mast-copper", 24)
    for i in range(20):  # lotus petals
        a = 2 * math.pi * i / 20
        _blob(m, (fx + 0.495 * math.cos(a), fy + 0.495 * math.sin(a), z0 + 0.15), (0.04, 0.04, 0.065), "mast-copper", n=6, k=3)
    _turned(m, fx, fy, [(z0 + 0.23, 0.36), (z0 + 0.27, 0.33), (z0 + 0.31, 0.36)], "mast-brass", 24)
    _turned(m, fx, fy, [(z0 + 0.31, 0.38), (z0 + 0.36, 0.49), (z0 + 0.40, 0.52)], "mast-copper", 24)

    def slab(half, za, zb, mat):
        m.box(fx - half, fx + half, fy - half, fy + half, z0 + za, z0 + zb, mat)

    slab(0.50, 0.40, 0.44, "mast-copper-dark")
    slab(0.54, 0.44, 0.49, "mast-brass")
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        _elephant(m, fx, fy, z0 + 0.42, a)
    # slim turned columns: one at each corner and one close beside it on either face
    spots = {(sx * u, sy * v) for sx in (-1, 1) for sy in (-1, 1) for u, v in ((0.43, 0.43), (0.43, 0.29), (0.29, 0.43))}
    for dx, dy in sorted(spots):
        for profile in ([(0.49, 0.048), (0.54, 0.032), (0.62, 0.045), (0.70, 0.031)], [(0.70, 0.031), (1.14, 0.027)],
                        [(1.14, 0.027), (1.20, 0.047), (1.27, 0.055)]):
            _turned(m, fx + dx, fy + dy, [(z0 + z, rad) for z, rad in profile], "mast-brass", 6)
    # copper panels set back behind the columns, each with an arched niche and a standing figure
    slab(0.24, 0.49, 1.27, "mast-copper-dark")
    for nx, ny in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        def at(over, out, up):
            return (fx + nx * out - ny * over, fy + ny * out + nx * over, z0 + up)

        def size(over, out, up):
            return (abs(nx) * out + abs(ny) * over, abs(ny) * out + abs(nx) * over, up)

        side = (nx, ny, 0.0)
        m.poly([at(-0.23, 0.247, 0.54), at(0.23, 0.247, 0.54), at(0.23, 0.247, 1.22), at(-0.23, 0.247, 1.22)], "mast-relief")
        arch = [at(-0.15, 0.255, 0.58), at(-0.15, 0.255, 0.96)]
        arch += [at(-0.15 * math.cos(t), 0.255, 0.96 + 0.17 * math.sin(t)) for t in (0.5, 1.0, math.pi / 2, 2.14, 2.64)]
        arch += [at(0.15, 0.255, 0.96), at(0.15, 0.255, 0.58)]
        _tube(m, arch, [0.022] * len(arch), "mast-brass", side)
        for over, up, wide, tall in ((0, 0.78, 0.07, 0.13), (0, 0.95, 0.045, 0.05), (-0.085, 0.73, 0.032, 0.11),
                                     (0.085, 0.73, 0.032, 0.11), (0, 0.63, 0.11, 0.045)):
            _blob(m, at(over, 0.25, up), size(wide, 0.035, tall), "mast-relief", n=6, k=3)
    # cornice, then the roof and a collar where the mast comes out
    slab(0.50, 1.27, 1.31, "mast-copper-dark")
    slab(0.54, 1.31, 1.35, "mast-brass")
    _scaled_roof(m, fx, fy, z0 + 1.36, z0 + 1.86, 0.70, r * 1.25)
    _turned(m, fx, fy, [(z0 + 1.84, r * 1.5), (z0 + 1.89, r * 1.55), (z0 + 1.96, r * 1.05)], "mast-copper-dark", 32)
    return m


def _brick_platform(part, x0, x1, y0, y1, top, steps, tread):
    """A low granite platform with steps all round and a brick top; collision is one sloping skirt."""
    rise = top / steps
    s = Solid()
    for i in range(steps):
        d = (steps - 1 - i) * tread
        s.add(x0 - d, x1 + d, y0 - d, y1 + d, i * rise, (i + 1) * rise, "granite")
    s.add(x0 + 0.35, x1 - 0.35, y0 + 0.35, y1 - 0.35, top - 0.08, top, "court-brick")
    part.solid(s, col=False)
    d = steps * tread
    part.col.prism(rect(x0 - d, x1 + d, y0 - d, y1 + d), -0.02, top, "granite", rect(x0, x1, y0, y1))


def _lawns(D):
    lawns = [[D.v(f"site.paving.{n}.{k}") for k in ("x_min", "x_max", "y_min", "y_max")] for n in ("lawn_north", "lawn_south")]
    gap0, gap1 = D.v("space_between_gopurams.x_min"), D.v("space_between_gopurams.x_max")
    lane = D.v("space_between_gopurams.lane_width_west_end")
    return lawns + [[gap0, gap1, -lane - 4, -4], [gap0, gap1, 4, lane + 4]]


def _kerbs_and_tufts(ctx):
    """Low dressed granite kerbs round the lawns, and clumps of grass along the edges people walk by."""
    lawns = _lawns(ctx.D)
    p = ctx.part("lawn-kerbs", "ground", "unknown", "approximate")
    m = Mesh()
    w, h = 0.18, 0.055
    for x0, x1, y0, y1 in lawns:
        for y in (y0, y1):
            m.box(x0 - w / 2, x1 + w / 2, y - w / 2, y + w / 2, -0.02, h, "path-granite")
        for x in (x0, x1):
            m.box(x - w / 2, x + w / 2, y0 + w / 2, y1 - w / 2, -0.02, h, "path-granite")
    p.add(m)

    rnd = random.Random(7)
    tufts = Mesh()
    north, south = lawns[0], lawns[1]
    edges = [(north[0], north[1], north[2], 1, 1.0), (south[0], south[1], south[3], -1, 1.0),
             (north[0], north[1], north[3], -1, 0.4)]
    total = sum((b - a) * share for a, b, _, _, share in edges)
    for a, b, y, inward, share in edges:
        for _ in range(int(480 * (b - a) * share / total)):
            cx, cy = rnd.uniform(a + 0.5, b - 0.5), y + inward * (0.14 + rnd.random() ** 2 * 1.6)
            for _ in range(8):
                x, yy = cx + rnd.gauss(0, 0.14), cy + rnd.gauss(0, 0.12)
                if inward * (yy - y) < 0.12:
                    continue
                tall = rnd.uniform(0.05, 0.13)
                for _ in range(4):
                    turn = rnd.uniform(0, math.tau)
                    ux, uy = math.cos(turn) * 0.014, math.sin(turn) * 0.014
                    bx, by = x + rnd.uniform(-0.035, 0.035), yy + rnd.uniform(-0.035, 0.035)
                    tip = (bx + rnd.uniform(-0.05, 0.05), by + rnd.uniform(-0.05, 0.05), tall)
                    base = [(bx - ux, by - uy, -0.005), (bx + ux, by + uy, -0.005), tip]
                    tufts.poly(base, "lawn")
                    tufts.poly(base[::-1], "lawn")
    p.add(tufts)


def _fixtures(ctx, platform_top):
    """A few permanent modern things: lamp posts and fences between the gates, plaques, benches, drain covers."""
    p = ctx.part("court-fixtures", "court-fixtures", "modern", "approximate")
    m, col = Mesh(), Mesh()

    for x in (199.0, 213.0, 227.0):  # four-headed lamp posts
        for y in (-9.0, 9.0):
            m.revolve(x, y, [(0.0, 0.16), (0.35, 0.14), (0.4, 0.07), (4.2, 0.05)], "mast-bronze", n=8)
            m.box(x - 0.45, x + 0.45, y - 0.025, y + 0.025, 4.05, 4.1, "mast-bronze")
            m.box(x - 0.025, x + 0.025, y - 0.45, y + 0.45, 4.11, 4.16, "mast-bronze")
            for dx, dy in ((0.45, 0), (-0.45, 0), (0, 0.45), (0, -0.45)):
                m.revolve(x + dx, y + dy, [(4.14, 0.05), (4.3, 0.13), (4.36, 0.04)], "whitewash", n=8)
            col.box(x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.0, 2.0, "granite")

    gap0, gap1 = ctx.D.v("space_between_gopurams.x_min"), ctx.D.v("space_between_gopurams.x_max")
    for y in (-4.3, 4.3):  # spear-headed iron fence in front of the outer lawns
        x0, x1 = gap0 + 2.0, gap1 - 2.0
        for z in (0.22, 0.82):
            m.box(x0, x1, y - 0.012, y + 0.012, z, z + 0.035, "whitewash")
        n = int((x1 - x0) / 0.19)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            r = 0.035 if i % 10 == 0 else 0.011
            ring = rect(x - r, x + r, y - r, y + r)
            m.loft(ring, 0.0, ring, 0.94, "whitewash")
            m.loft(rect(x - r * 2.2, x + r * 2.2, y - 0.008, y + 0.008), 0.94,
                   rect(x - 0.002, x + 0.002, y - 0.002, y + 0.002), 1.06, "whitewash")
        col.box(x0, x1, y - 0.04, y + 0.04, 0.0, 1.1, "granite")

    # sloping notice plaques on short posts: (x, y, turn of the reading side)
    for x, y, turn in ((74.0, -16.8, -1.57), (17.0, 21.0, 0.0), (1.0, 41.0, 0.0), (-27.5, -19.0, 1.57),
                       (64.0, -38.5, 1.57), (167.0, 5.5, 0.0)):
        ca, sa = math.cos(turn), math.sin(turn)

        def at(u, v, z, x=x, y=y, ca=ca, sa=sa):
            return (x + ca * v - sa * u, y + sa * v + ca * u, z)

        m.revolve(x, y, [(0.0, 0.09), (0.05, 0.05), (0.86, 0.045)], "path-granite", n=8)
        lo = [at(-0.36, 0.2, 0.82), at(0.36, 0.2, 0.82), at(0.36, -0.2, 1.06), at(-0.36, -0.2, 1.06)]
        hi = [(a, b, c + 0.045) for a, b, c in lo]
        m.poly(hi, "mast-bronze")
        m.poly(lo[::-1], "mast-bronze")
        for i in range(4):
            j = (i + 1) % 4
            m.poly([lo[i], lo[j], hi[j], hi[i]], "mast-bronze")
        m.poly([at(-0.31, 0.16, 0.901), at(0.31, 0.16, 0.901), at(0.31, -0.16, 1.093), at(-0.31, -0.16, 1.093)], "whitewash")
        col.box(x - 0.2, x + 0.2, y - 0.2, y + 0.2, 0.0, 1.0, "granite")

    for x in (30.0, 57.0, 96.0, 131.0):  # low granite benches beside the south walk
        m.box(x - 0.9, x + 0.9, -25.3, -24.8, 0.34, 0.45, "granite")
        for dx in (-0.65, 0.65):
            m.box(x + dx - 0.1, x + dx + 0.1, -25.25, -24.85, 0.0, 0.34, "granite")
        col.box(x - 0.9, x + 0.9, -25.3, -24.8, 0.0, 0.45, "granite")

    for x, y in ((80.0, -9.0), (94.0, 8.0), (108.0, -10.5), (130.0, -9.0), (132.0, 9.5)):  # flush drain covers
        m.box(x - 0.3, x + 0.3, y - 0.3, y + 0.3, platform_top - 0.02, platform_top + 0.012, "mast-bronze")
        for k in range(-2, 3):
            m.box(x - 0.24, x + 0.24, y + k * 0.09 - 0.02, y + k * 0.09 + 0.02, platform_top, platform_top + 0.024, "path-granite")

    p.add(m)
    p.add(col, vis=False, col=True)


def build(ctx):
    D = ctx.D

    def bounds(path):
        return [D.v(f"{path}.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]

    top = D.v("site.raised_platform.top_z")
    p = ctx.part("raised-platform", "raised-platform", "unknown", "approximate")
    _brick_platform(p, *bounds("site.raised_platform"), top, 3, 0.35)

    p = ctx.part("kuravanji-platform", "kuravanji-platform", "maratha", "approximate")
    _brick_platform(p, *bounds("site.kuravanji_platform"), D.v("site.kuravanji_platform.top_z"), 4, 0.3)

    _kerbs_and_tufts(ctx)
    _fixtures(ctx, top)

    p = ctx.part("flagpole", "flagpole", "maratha", "approximate")
    fx, fy = D.v("flagpole.x"), D.v("flagpole.y")
    half, bh = D.v("flagpole.base_side") / 2, D.v("flagpole.base_height")
    p.box(fx - half, fx + half, fy - half, fy + half, top, top + bh * 0.3, "granite")
    p.box(fx - half * 0.7, fx + half * 0.7, fy - half * 0.7, fy + half * 0.7, top + bh * 0.3, top + bh, "granite")
    # Polished copper with darker rings, one dark sleeve about mid-shaft, and a brass box under a dark roofed cap
    # (restored after 2020; docs/research/materials.md).
    r, h = D.v("flagpole.shaft_diameter") / 2, D.v("flagpole.height")
    z0, tip = top + bh, top + h
    m = Mesh()  # shaft and finial, smooth so that they read as round
    _turned(m, fx, fy, [(z0 + 1.2, r), (tip - 0.6, r)], "mast-copper", 32)  # starts inside the roof
    _turned(m, fx, fy, [(tip - 0.6, r), (tip - 0.3, r * 2)], "mast-bronze", 24)
    _turned(m, fx, fy, [(tip - 0.3, r * 2), (tip, 0.02)], "mast-bronze", 24)
    for dz, k in ((-1.45, 2.3), (-1.05, 1.9), (-0.7, 1.6)):
        _turned(m, fx, fy, [(tip + dz, r), (tip + dz + 0.08, r * k), (tip + dz + 0.16, r * k), (tip + dz + 0.22, r)],
                "mast-copper-dark", 24)
    zs = [z0 + 2.15 + 0.62 * i for i in range(20) if z0 + 2.15 + 0.62 * i < tip - 1.3]
    for z in zs:
        _turned(m, fx, fy, [(z - 0.06, r), (z - 0.035, r * 1.3), (z, r * 1.38), (z + 0.035, r * 1.3), (z + 0.06, r)],
                "mast-copper-dark", 24)
    k = len(zs) // 2
    _turned(m, fx, fy, [(zs[k - 1] + 0.05, r * 1.04), (zs[k] - 0.05, r * 1.04)], "mast-copper-dark", 32)
    p.add(m)
    pole = Mesh()  # simple blocker, never drawn
    pole.cylinder(fx, fy, r, z0, tip, "mast-bronze", n=8)
    p.add(pole, vis=False, col=True)
    p.add(_shrine(fx, fy, z0, r))  # visible only

    p = ctx.part("bali-pitha", "bali-pitha", "unknown", "approximate")
    ax, ay, half, h = D.v("bali_pitha.x"), D.v("bali_pitha.y"), D.v("bali_pitha.side") / 2, D.v("bali_pitha.height")
    p.box(ax - half, ax + half, ay - half, ay + half, top, top + h * 0.6, "granite")
    p.box(ax - half * 0.6, ax + half * 0.6, ay - half * 0.6, ay + half * 0.6, top + h * 0.6, top + h, "granite")
