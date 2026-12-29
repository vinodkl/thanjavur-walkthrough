"""The sanctum: great linga on its round pedestal, its dressing and lamps, the doorway and its guardians.

Sizes of linga and pedestal are published. The mouldings, the cloth, gilt ornaments, garlands, golden
hanging and lamps follow the look of openly licensed photographs (reference/downloads/step4/passage,
looked at only) and are approximate.
"""
import math

from lib.carvings import figures, kudu
from lib.geom import Mesh, circle

from buildings.porch import _curl
from buildings.vimana import placer, quad_box

GOLD = "gilded"
BRASS = "mast-brass"
FLAME = "lamp-flame"


def lathe(m, profile, mat, n, smooth=False, cx=0.0, cy=0.0):
    """A turned surface from (z, radius) pairs, without end caps."""
    if not smooth:
        for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
            m.loft(circle(cx, cy, r0, n), z0, circle(cx, cy, r1, n), z1, mat)
        return
    verts = [(x, y, z) for z, r in profile for x, y in circle(cx, cy, r, n)]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
             for j in range(len(profile) - 1) for i in range(n)]
    m.indexed(verts, faces, mat, smooth=True)


def tube(m, path, r, mat, n=5):
    """A round cord along a path (garlands, chains)."""
    verts = []
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        t = [b[k] - a[k] for k in range(3)]
        u = (t[1], -t[0], 0.0) if abs(t[0]) + abs(t[1]) > 1e-6 else (1.0, 0.0, 0.0)
        lu = math.sqrt(sum(c * c for c in u))
        u = [c / lu for c in u]
        w = (t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0])
        lw = math.sqrt(sum(c * c for c in w))
        w = [c / lw for c in w]
        swell = 1.0 + 0.25 * (i % 2)
        verts += [tuple(p[k] + r * swell * (math.cos(q) * u[k] + math.sin(q) * w[k]) for k in range(3))
                  for q in (2 * math.pi * j / n for j in range(n))]
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)
             for i in range(len(path) - 1) for j in range(n)]
    m.indexed(verts, faces, mat, smooth=True)


def flame(m, x, y, z, s=1.0):
    r = 0.028 * s  # eight triangles: there are many of them
    verts = [(x + r, y, z + 0.04 * s), (x, y + r, z + 0.04 * s), (x - r, y, z + 0.04 * s), (x, y - r, z + 0.04 * s),
             (x, y, z), (x, y, z + 0.14 * s)]
    faces = [f for i in range(4) for f in ((i, (i + 1) % 4, 5), ((i + 1) % 4, i, 4))]
    m.indexed(verts, faces, FLAME, smooth=True)


def lamp_tree(m, x, y, z, height, tiers):
    """A brass lamp column: stacked dishes, each with its wicks."""
    lathe(m, [(z, 0.30), (z + 0.08, 0.28), (z + 0.14, 0.10), (z + 0.22, 0.05), (z + height, 0.045)], BRASS, 12, False, x, y)
    for t in range(tiers):
        zz = z + 0.45 + (height - 0.6) * t / max(1, tiers - 1)
        r = 0.27 - 0.13 * t / max(1, tiers - 1)
        lathe(m, [(zz - 0.07, 0.045), (zz - 0.02, r), (zz, r), (zz - 0.01, 0.045)], BRASS, 12, False, x, y)
        for i in range(5):
            a = 2 * math.pi * (i + 0.5 * t) / 5
            flame(m, x + r * 0.85 * math.cos(a), y + r * 0.85 * math.sin(a), zz, 0.7)
    lathe(m, [(z + height, 0.045), (z + height + 0.08, 0.09), (z + height + 0.2, 0.01)], BRASS, 10, False, x, y)


def indoor_stone(ctx):
    """The tower's shell is one part with the warm outdoor granite; its inside faces (sanctum, entry, both
    passages) get the neutral stone of the halls, which the lamps do not turn orange."""
    walls = ctx.parts.get("vimana-walls")
    if walls is None:
        return
    D = ctx.D
    mesh = walls.vis
    floor, top = D.v("sanctum.floor_z"), D.v("upper_ambulatory.ceiling_z")
    ring = D.v("lower_ambulatory.half_outer") + 0.005
    cell, entry = D.v("sanctum.width") / 2 + 0.005, D.v("sanctum.entry_width") / 2 + 0.005
    x_end = D.v("sanctum.entry_x")[1] + 0.005
    for i, face in enumerate(mesh.faces):
        x, y, z = (sum(mesh.verts[k][a] for k in face) / len(face) for a in range(3))
        if mesh.mats[i] not in ("granite", "granite-dark") or z < floor - 0.01:
            continue
        inside = abs(x) <= ring and abs(y) <= ring and z <= top + 0.01
        shaft = abs(x) <= cell and abs(y) <= cell
        way_in = 0 <= x <= x_end and abs(y) <= entry and z <= top
        if inside or shaft or way_in:
            mesh.mats[i] = "hall-granite"


def build(ctx):
    D = ctx.D
    floor = D.v("sanctum.floor_z")
    r = D.v("sanctum.pedestal_diameter") / 2
    h = D.v("sanctum.pedestal_height")
    top_ped = floor + h
    p = ctx.part("lingam-pedestal", "lingam", "chola", D.conf("sanctum.pedestal_diameter", "sanctum.pedestal_height"))
    m = Mesh()
    lathe(m, [(floor, r), (floor + 0.16, r), (floor + 0.17, r * 0.94), (floor + 0.32, r * 0.94), (floor + 0.33, r * 0.90),
              (floor + 0.42, r * 0.90)], "granite-dark", 48)
    lathe(m, [(floor + 0.42, r * 0.90), (floor + 0.48, r * 0.985), (floor + 0.58, r), (floor + 0.68, r * 0.985),
              (floor + 0.74, r * 0.90)], "granite-dark", 48, True)
    lathe(m, [(floor + 0.74, r * 0.90), (floor + 0.76, r * 0.80), (floor + 1.02, r * 0.80), (floor + 1.04, r * 0.87),
              (floor + 1.10, r * 0.87), (floor + 1.34, r * 0.985), (floor + 1.36, r * 0.985), (floor + 1.38, r),
              (floor + h - 0.03, r), (floor + h, r * 0.975), (floor + h, r * 0.89), (floor + h - 0.09, r * 0.87),
              (floor + h - 0.09, 0.05)], "granite-dark", 48)
    for i in range(36):  # lotus petals under the top slab
        a = 2 * math.pi * (i + 0.5) / 36

        def petal(da, rr, z, a=a):
            return (rr * math.cos(a + da), rr * math.sin(a + da), z)

        base_l, base_r = petal(-0.075, r * 0.875, floor + 1.10), petal(0.075, r * 0.875, floor + 1.10)
        mid = petal(0.0, r * 0.985, floor + 1.21)
        tip = petal(0.0, r * 1.012, floor + 1.34)
        left, right = petal(-0.078, r * 0.945, floor + 1.25), petal(0.078, r * 0.945, floor + 1.25)
        for tri in ((base_l, base_r, mid), (base_r, right, mid), (right, tip, mid), (tip, left, mid), (left, base_l, mid)):
            m.poly(list(tri), "granite-dark")
    for i in range(16):  # uprights on the neck
        a = 2 * math.pi * i / 16
        lathe(m, [(floor + 0.76, 0.09), (floor + 1.02, 0.09)], "granite-dark", 6, False,
              r * 0.80 * math.cos(a), r * 0.80 * math.sin(a))
    # the spout that drains the anointing water, to the north
    z = top_ped - 0.30
    m.box(-0.20, 0.20, r * 0.93, r + 0.55, z, z + 0.10, "granite-dark")
    for x0, x1 in ((-0.30, -0.20), (0.20, 0.30)):
        m.box(x0, x1, r * 0.93, r + 0.55, z - 0.02, z + 0.20, "granite-dark")
    m.prism([(-0.14, r + 0.55), (0.14, r + 0.55), (0.04, r + 0.90), (-0.04, r + 0.90)], z - 0.01, z + 0.09, "granite-dark")
    p.add(m)
    p.col.cylinder(0, 0, r, floor, floor + h, "granite", n=32)

    lr = D.v("sanctum.linga_diameter") / 2
    top = floor + D.v("sanctum.linga_height")
    q = ctx.part("lingam", "lingam", "chola", D.conf("sanctum.linga_height", "sanctum.linga_diameter", "sanctum.pedestal_height"))
    m = Mesh()
    base = top_ped - 0.10
    dome = [(top - lr + lr * math.sin(t), max(0.02, lr * math.cos(t))) for t in
            (math.pi / 2 * i / 10 for i in range(11))]
    lathe(m, [(base, lr)] + dome, "linga-stone", 48, True)
    q.col.cylinder(0, 0, lr, top_ped, top - lr * 0.4, "granite", n=24)
    q.add(m)

    dress = ctx.part("lingam-dressing", "lingam", "unknown", "approximate")
    m = Mesh()
    cloth = lr + 0.018
    lathe(m, [(base, cloth + 0.05), (base + 0.35, cloth + 0.012), (top_ped + 0.95, cloth)], "cloth", 48, True)
    for zz in (top_ped + 0.14, top_ped + 0.95):
        lathe(m, [(zz, cloth + 0.022), (zz + 0.09, cloth + 0.022)], GOLD, 48, True)

    def on_linga(angle, z, lift):
        rr = lr if z <= top - lr else math.sqrt(max(0.0, lr * lr - (z - (top - lr)) ** 2))
        return ((rr + lift) * math.cos(angle), (rr + lift) * math.sin(angle), z)

    for zz in (top_ped + 1.36, top_ped + 1.52, top_ped + 1.68):  # the three bands of ash, in gilt, facing east
        for i in range(12):
            a0, a1 = -0.55 + 1.1 * i / 12, -0.55 + 1.1 * (i + 1) / 12
            m.poly([on_linga(a0, zz, 0.02), on_linga(a1, zz, 0.02), on_linga(a1, zz + 0.09, 0.02),
                    on_linga(a0, zz + 0.09, 0.02)], GOLD)
    _curl(m, on_linga(0.0, top_ped + 1.20, 0.04), (1, 0, 0), 0.085, 0.030, GOLD, 12)
    _curl(m, on_linga(0.0, top - 0.42, 0.05), (1, 0, 0.6), 0.13, 0.026, GOLD, 14)
    for drop, spread, mat in ((0.95, 0.95, "cloth"), (1.45, 1.25, "cloth"), (1.20, 1.10, "mural-red")):
        high = top - 0.55
        path = [on_linga(spread * (i / 10 - 1), high - drop * math.sin(math.pi * i / 20), 0.075) for i in range(21)]
        tube(m, path, 0.035, mat)
    dress.add(m)

    lamps = ctx.part("sanctum-lamps", "lingam", "unknown", "approximate")
    m = Mesh()
    # golden hanging behind the linga, pleated, on two brass posts
    n, half_w, back = 24, 1.35, -1.45
    for i in range(n):
        y0, y1 = -half_w + 2 * half_w * i / n, -half_w + 2 * half_w * (i + 1) / n
        x0, x1 = back + 0.09 * (i % 2), back + 0.09 * ((i + 1) % 2)
        h0, h1 = (top_ped + 3.0 + 0.55 * math.cos(y / half_w * math.pi / 2) for y in (y0, y1))
        quad = [(x0, y0, top_ped - 0.05), (x1, y1, top_ped - 0.05), (x1, y1, h1), (x0, y0, h0)]
        m.poly(quad, GOLD)
        m.poly([(px - 0.02, py, pz) for px, py, pz in quad[::-1]], GOLD)
    for y in (-half_w - 0.06, half_w + 0.06):
        lathe(m, [(top_ped - 0.1, 0.06), (top_ped + 3.1, 0.05), (top_ped + 3.25, 0.09), (top_ped + 3.4, 0.01)],
              BRASS, 10, False, back, y)
    for side in (-1, 1):
        lamp_tree(m, 0.45, side * 1.75, top_ped - 0.09, 2.5, 7)
        lamp_tree(m, 3.42, side * 3.35, floor, 1.55, 3)
    wall = D.v("sanctum.width") / 2
    for x, y, dx, dy in ((0.0, -wall, 0, 1), (-2.2, -wall, 0, 1), (0.0, wall, 0, -1), (-2.2, wall, 0, -1),
                         (-wall, -2.2, 1, 0), (-wall, 2.2, 1, 0)):
        cx, cy = x + dx * 0.09, y + dy * 0.09
        lathe(m, [(floor + 2.0, 0.03), (floor + 2.1, 0.09), (floor + 2.12, 0.09)], BRASS, 8, False, cx, cy)
        flame(m, cx, cy, floor + 2.12, 1.1)
    lamps.add(m)

    # the doorway: stepped frames on the face of the inner wall and halfway down the entry
    door = ctx.part("sanctum-doorway", "vimana", "chola", "approximate")
    m = Mesh()
    io = D.v("vimana_walls.inner_wall_outer_width") / 2
    half = D.v("sanctum.entry_width") / 2
    dh = D.v("sanctum.door_height")
    face = placer("east", 0.0, io, floor)
    for side in (-1, 1):
        for u0, u1, d in ((half, half + 0.20, 0.20), (half + 0.20, half + 0.38, 0.13), (half + 0.38, half + 0.50, 0.07)):
            quad_box(m, face, min(side * u0, side * u1), max(side * u0, side * u1), 0.0, d, 0.0, dh, "hall-granite")
    for d, z0, z1, extra in ((0.24, dh, dh + 0.22, 0.58), (0.16, dh + 0.22, dh + 0.36, 0.50), (0.30, dh + 0.36, dh + 0.54, 0.70)):
        quad_box(m, face, -half - extra, half + extra, 0.0, d, z0, z1, "hall-granite")
    for u in (-1.1, 0.0, 1.1):
        kudu.add(m, placer("east", u, io, floor + dh + 0.55), 0.66, 0.58, 0.16, "hall-granite")
    inner = placer("east", 0.0, 5.45, floor)
    for side in (-1, 1):
        quad_box(m, inner, min(side * 1.05, side * 1.2), max(side * 1.05, side * 1.2), 0.0, 0.26, 0.0, dh - 0.4,
                 "hall-granite")
    quad_box(m, inner, -half, half, 0.0, 0.30, dh - 0.4, dh, "hall-granite")
    door.add(m)

    guards = ctx.part("sanctum-guardians", "vimana", "chola", "approximate")
    m = Mesh()
    for side, name in ((-1, "dvarapala_left"), (1, "dvarapala_right")):
        place = placer("east", side * 2.75, io, floor)
        quad_box(m, place, -0.92, 0.92, 0.0, 0.45, 0.0, 0.18, "hall-granite")
        quad_box(m, place, -0.84, 0.84, 0.0, 0.40, 0.18, 0.36, "hall-granite")
        figures.add(m, name, placer("east", side * 2.75, io + 0.02, floor + 0.36), 3.9, "hall-granite")
        guards.col.box(io, io + 0.45, side * 2.75 - 0.84, side * 2.75 + 0.84, floor, floor + 3.6, "granite")
    guards.add(m)
    indoor_stone(ctx)
