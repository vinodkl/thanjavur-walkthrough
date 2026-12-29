"""Front porch: double-curved ribbed kodungai roof, carved pillars, railing, 17-step front stair & side stairs."""
import math

from lib.geom import Mesh, Solid, rect
from lib.shapes import GUARD, flight

PILLAR = 0.6
PILLARS = [(x, s * y) for s in (-1, 1) for x, y in ((68.7, 2.7), (68.7, 5.4), (70.2, 2.7), (70.2, 5.4), (73.1, 2.7), (73.1, 4.7))]
WING_PILLARS = [(x, s * y) for s in (-1, 1) for x, y in ((68.7, 7.8), (70.2, 7.8))]

STONE = "pavilion-granite"
ROOF_STONE = "granite-base"
WALL_STONE = "granite"
DARK = "granite-dark"
IRON = "mast-bronze"


def _chamfer_box(mesh, x0, x1, y0, y1, z0, z1, mat, c=0.02, cap_bot=True, cap_top=True):
    c = min(c, (x1 - x0) * 0.25, (y1 - y0) * 0.25, (z1 - z0) * 0.3)
    r_in = rect(x0 + c, x1 - c, y0 + c, y1 - c)
    r_out = rect(x0, x1, y0, y1)
    mesh.loft(r_in, z0, r_out, z0 + c, mat)
    mesh.loft(r_out, z0 + c, r_out, z1 - c, mat)
    mesh.loft(r_out, z1 - c, r_in, z1, mat)
    if cap_bot:
        mesh.cap(r_in, z0, mat, up=False)
    if cap_top:
        mesh.cap(r_in, z1, mat, up=True)


def _extrude_arm(mesh, cx, cy, dx, dy, prof, half_w, mat):
    px, py = -dy, dx

    def pt(u, s, z):
        return (cx + dx * u + px * s, cy + dy * u + py * s, z)

    neg = [pt(u, -half_w, z) for u, z in prof]
    pos = [pt(u, +half_w, z) for u, z in prof]
    mesh.poly(neg, mat)
    mesh.poly(pos[::-1], mat)
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        mesh.poly([neg[j], neg[i], pos[i], pos[j]], mat)


def _bracket_arm(mesh, cx, cy, z0, z1, dx, dy, r0, reach, hw, mat):
    """Curved pushpapothikai bracket arm with drooping lotus bud."""
    L = reach - r0
    if L < 0.06:
        return
    h = z1 - z0
    prof = [
        (r0, z0),
        (r0 + L * 0.32, z0 + h * 0.04),
        (r0 + L * 0.62, z0 + h * 0.28),
        (r0 + L * 0.80, z0 + h * 0.16),
        (r0 + L * 0.90, z0 + h * 0.02),
        (r0 + L * 0.98, z0 + h * 0.24),
        (reach, z0 + h * 0.68),
        (reach, z1),
        (r0, z1),
    ]
    _extrude_arm(mesh, cx, cy, dx, dy, prof, hw, mat)


def _carved_pillar(mesh, cx, cy, z0, z_top, dirs, mat, scale=1.0, front_pier=False):
    """Heavy carved porch pillar: stepped plinth, bold square blocks, rounded drums, flared capital & wide brackets."""
    sh = 0.28 * scale
    z_base = z0 + 0.44 * min(scale, 1.25)
    z_brk0 = z_top - 0.48
    z_cap0 = z_brk0 - 0.36

    # Stepped heavy square plinth reaching firmly onto porch floor
    _chamfer_box(mesh, cx - 0.42 * scale, cx + 0.42 * scale, cy - 0.42 * scale, cy + 0.42 * scale,
                 z0, z0 + 0.22, mat, c=0.025, cap_bot=False)
    _chamfer_box(mesh, cx - 0.35 * scale, cx + 0.35 * scale, cy - 0.35 * scale, cy + 0.35 * scale,
                 z0 + 0.22, z_base, mat, c=0.025, cap_bot=False)

    # Alternating bold square saduram blocks and rounded 12-sided kattu drums
    span = z_cap0 - z_base
    z1 = z_base + span * 0.29
    z2 = z_base + span * 0.50
    z3 = z_base + span * 0.69
    z4 = z_base + span * 0.86
    _chamfer_box(mesh, cx - sh, cx + sh, cy - sh, cy + sh, z_base, z1, mat, c=0.018)
    mesh.cylinder(cx, cy, sh * 0.98, z1, z2, mat, n=12, phase=math.pi / 12)
    _chamfer_box(mesh, cx - sh * 1.03, cx + sh * 1.03, cy - sh * 1.03, cy + sh * 1.03, z2, z3, mat, c=0.018)
    mesh.cylinder(cx, cy, sh * 0.98, z3, z4, mat, n=12, phase=math.pi / 12)
    _chamfer_box(mesh, cx - sh * 1.02, cx + sh * 1.02, cy - sh * 1.02, cy + sh * 1.02, z4, z_cap0, mat, c=0.018)

    # Large stair-flanking piers get an attached front/inner carved colonnette buttress (seen in SE & front photos)
    if front_pier:
        in_y = -1.0 if cy > 0 else 1.0
        ay = cy + in_y * (sh + 0.14)
        _chamfer_box(mesh, cx - 0.20, cx + 0.20, ay - 0.15, ay + 0.15, z0, z_base + 0.10, mat, c=0.02, cap_bot=False)
        _chamfer_box(mesh, cx - 0.15, cx + 0.15, ay - 0.12, ay + 0.12, z_base + 0.10, z_cap0, mat, c=0.018)
        _chamfer_box(mesh, cx - 0.22, cx + 0.22, ay - 0.18, ay + 0.18, z_cap0, z_brk0, mat, c=0.02)

    # Rounded cushion capital (kalasa -> kumbha -> idaie) + wide square abacus (palagai)
    ch = z_brk0 - z_cap0
    prof = [
        (z_cap0, sh * 0.98),
        (z_cap0 + ch * 0.22, sh * 0.84),
        (z_cap0 + ch * 0.50, sh * 1.24),
        (z_cap0 + ch * 0.72, sh * 1.06),
    ]
    mesh.revolve(cx, cy, prof, mat, n=12, phase=math.pi / 12)
    ab = 0.42 * scale
    _chamfer_box(mesh, cx - ab, cx + ab, cy - ab, cy + ab, z_cap0 + ch * 0.68, z_brk0, mat, c=0.022)

    # Heavy core & wide pushpapothikai brackets reaching right up to roof beam
    core = 0.26 * min(scale, 1.25)
    mesh.box(cx - core, cx + core, cy - core, cy + core, z_brk0, z_top, mat)
    bw = 0.15 * min(scale, 1.25)
    for dx, dy, reach in dirs:
        _bracket_arm(mesh, cx, cy, z_brk0, z_top, dx, dy, core, reach, bw, mat)


def _kodungai_profile(z_top, z_lip, proj):
    """Heavy carved old-stone kodungai: swelling upper roll turning down into a thick (~0.20 m) drooping lip."""
    dz = z_top - z_lip
    top = [
        (0.00 * proj, z_top),
        (0.22 * proj, z_top + 0.04),         # subtle convex upper swell
        (0.44 * proj, z_top - 0.10 * dz),
        (0.62 * proj, z_top - 0.36 * dz),
        (0.78 * proj, z_top - 0.68 * dz),
        (0.90 * proj, z_top - 0.88 * dz),
        (0.97 * proj, z_top - 0.97 * dz),
        (1.00 * proj, z_lip),
    ]
    # Thick old granite slab: ~0.42 m at root tapering to ~0.20 m thick at the drooping lower lip!
    thick = (0.42, 0.40, 0.35, 0.31, 0.28, 0.26, 0.25, 0.24)
    bot = [(u, z - t) for (u, z), t in zip(top, thick)]
    return top, bot


def _unevenness(x, y):
    """A gentle 3-4 cm wander of the old stone's edge, the same for both slabs meeting at a corner."""
    return 0.013 * math.sin((x + y) * 5.1) + 0.006 * math.sin((x - y) * 7.3 + 1.0)


def _kodungai_strip(mesh, p0, p1, n0, n1, top_prof, bot_prof, mat, rib_mat, rib_step=0.35):
    """Mitred double-curved stone eave: a closed thick slab with low ribs on its back."""
    n_st = len(top_prof)
    seg_len = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n_seg = max(2, round(seg_len / rib_step))
    dx, dy = (p1[0] - p0[0]) / seg_len, (p1[1] - p0[1]) / seg_len

    top_grid, bot_grid = [], []
    for k in range(n_seg + 1):
        t = k / n_seg
        bx = p0[0] + (p1[0] - p0[0]) * t
        by = p0[1] + (p1[1] - p0[1]) * t
        nx = n0[0] * (1.0 - t) + n1[0] * t
        ny = n0[1] * (1.0 - t) + n1[1] * t
        wave = _unevenness(bx, by)
        col_t, col_b = [], []
        for i, ((u, zt), (_, zb)) in enumerate(zip(top_prof, bot_prof)):
            dz = wave * max(0.0, (i - (n_st - 4)) / 3.0)
            col_t.append((bx + nx * u, by + ny * u, zt + dz))
            col_b.append((bx + nx * u, by + ny * u, zb + dz))
        top_grid.append(col_t)
        bot_grid.append(col_b)

    faces_t, faces_b = [], []
    for k in range(n_seg):
        for i in range(n_st - 1):
            a, b = k * n_st + i, k * n_st + i + 1
            c, d = (k + 1) * n_st + i + 1, (k + 1) * n_st + i
            faces_t.append((a, b, c, d))
            faces_b.append((a, d, c, b))
    mesh.indexed([pt for col in top_grid for pt in col], faces_t, mat, smooth=True)
    mesh.indexed([pt for col in bot_grid for pt in col], faces_b, rib_mat, smooth=True)

    # the edge all round: the thick front lip and both ends
    for k in range(n_seg):
        mesh.poly([bot_grid[k][-1], bot_grid[k + 1][-1], top_grid[k + 1][-1], top_grid[k][-1]], mat)
    mesh.poly(bot_grid[0] + top_grid[0][::-1], mat)
    mesh.poly(top_grid[-1] + bot_grid[-1][::-1], mat)

    # low ribs on the back, dying out well before the lip so that the outline stays smooth
    last = n_st - 3
    for k in range(1, n_seg):
        for i in range(last):
            p_a, p_b = top_grid[k][i], top_grid[k][i + 1]
            h0 = 0.035
            h1 = 0.035 if i + 1 < last else 0.0

            def rib(p, w, h, side):
                return (p[0] + side * dx * w, p[1] + side * dy * w, p[2] + h)

            q0, q1 = rib(p_a, 0.042, h0, -1), rib(p_a, 0.042, h0, 1)
            q3, q2 = rib(p_b, 0.042, h1, -1), rib(p_b, 0.042, h1, 1)
            b0, b1 = rib(p_a, 0.072, -0.015, -1), rib(p_a, 0.072, -0.015, 1)
            b3, b2 = rib(p_b, 0.072, -0.015, -1), rib(p_b, 0.072, -0.015, 1)
            mesh.poly([q0, q3, q2, q1], rib_mat)
            mesh.poly([b0, b3, q3, q0], rib_mat)
            mesh.poly([b1, q1, q2, b2], rib_mat)


def _carved_frieze_band(mesh, x0, x1, y0, y1, z0, z1, sides, mat):
    """Fine carved dentil/rafter entablature row above the kodungai: fillet, recessed frieze with fine teeth, coping."""
    h = z1 - z0
    mesh.box(x0, x1, y0, y1, z0, z0 + h * 0.24, mat)
    mesh.box(x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, z0 + h * 0.24, z0 + h * 0.72, DARK)
    mesh.box(x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, z0 + h * 0.72, z1, mat)
    step = 0.28
    za, zb = z0 + h * 0.28, z0 + h * 0.68
    if "E" in sides:
        y = y0 + 0.22
        while y < y1 - 0.18:
            mesh.box(x1 - 0.04, x1 + 0.05, y - 0.07, y + 0.07, za, zb, mat)
            y += step
    for s, yy in (("S", y0), ("N", y1)):
        if s not in sides:
            continue
        x = x0 + 0.22
        while x < x1 - 0.18:
            a, b = sorted((yy, yy + (-0.05 if s == "S" else 0.05)))
            mesh.box(x - 0.07, x + 0.07, a, b, za, zb, mat)
            x += step


def _extrude_yz_profile(mesh, y0, y1, xz_pts, mat):
    """Extrude a closed 2D (x, z) polygon in CCW order across y in [y0, y1]."""
    s_neg = [(x, y0, z) for x, z in xz_pts]
    s_pos = [(x, y1, z) for x, z in xz_pts]
    mesh.poly(s_neg, mat)
    mesh.poly(s_pos[::-1], mat)
    n = len(xz_pts)
    for i in range(n):
        j = (i + 1) % n
        mesh.poly([s_neg[j], s_neg[i], s_pos[i], s_pos[j]], mat)


def _ellipsoid(mesh, centre, radii, mat, pitch=0.0, n=10, rings=5):
    """A smooth ellipsoid, its long axis tipped up towards +x by `pitch` radians."""
    cp, sp = math.cos(pitch), math.sin(pitch)

    def at(a, b, c):
        return (centre[0] + a * cp - c * sp, centre[1] + b, centre[2] + a * sp + c * cp)

    verts = [at(0, 0, -radii[2])]
    for j in range(1, rings):
        lat = math.pi * (j / rings - 0.5)
        for i in range(n):
            lon = 2 * math.pi * i / n
            verts.append(at(radii[0] * math.cos(lat) * math.cos(lon), radii[1] * math.cos(lat) * math.sin(lon),
                            radii[2] * math.sin(lat)))
    verts.append(at(0, 0, radii[2]))
    top = len(verts) - 1
    faces = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for j in range(rings - 2):
        a, b = 1 + j * n, 1 + (j + 1) * n
        faces += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    faces += [(top, top - n + i, top - n + (i + 1) % n) for i in range(n)]
    mesh.indexed(verts, faces, mat, smooth=True)


def _outward(mesh, verts, faces, inside, mat, smooth=True):
    """Adds a surface, turning each face away from `inside(centroid)`."""
    out = []
    for f in faces:
        a, b, c = (verts[i] for i in f[:3])
        p, q = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
        n = (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])
        mid = [sum(verts[i][k] for i in f) / len(f) for k in range(3)]
        core = inside(mid)
        out.append(f if sum(n[k] * (mid[k] - core[k]) for k in range(3)) > 0 else f[::-1])
    mesh.indexed(verts, out, mat, smooth=smooth)


def _curl(mesh, centre, normal, R, r, mat, n=7):
    """One ringed curl of a stone mane: a small ring with a boss in the middle, facing `normal`."""
    size = math.sqrt(sum(v * v for v in normal))
    nz = [v / size for v in normal]
    a = (-nz[1], nz[0], 0.0) if abs(nz[2]) < 0.9 else (1.0, 0.0, 0.0)
    la = math.sqrt(sum(v * v for v in a))
    a = [v / la for v in a]
    b = [nz[1] * a[2] - nz[2] * a[1], nz[2] * a[0] - nz[0] * a[2], nz[0] * a[1] - nz[1] * a[0]]

    def ring(t, rad, lift):
        return tuple(centre[k] + rad * (math.cos(t) * a[k] + math.sin(t) * b[k]) + lift * nz[k] for k in range(3))

    verts = [ring(2 * math.pi * i / n, R + dr, lift) for i in range(n) for dr, lift in ((r, 0.0), (0.0, r), (-r, 0.0))]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        for k in (0, 1):
            faces.append((3 * i + k, 3 * j + k, 3 * j + k + 1, 3 * i + k + 1))

    def tube_axis(m):
        d = [m[k] - centre[k] for k in range(3)]
        flat = [d[k] - nz[k] * sum(d[x] * nz[x] for x in range(3)) for k in range(3)]
        length = math.sqrt(sum(v * v for v in flat)) or 1.0
        return [centre[k] + flat[k] * R / length for k in range(3)]

    _outward(mesh, verts, faces, tube_axis, mat)
    boss = [ring(2 * math.pi * i / 6, R * 0.42, 0.0) for i in range(6)] + [tuple(centre[k] + nz[k] * r for k in range(3))]
    _outward(mesh, boss, [(i, (i + 1) % 6, 6) for i in range(6)], lambda m: [centre[k] - nz[k] * R for k in range(3)], mat)


def _spike(mesh, base, tip, w, mat):
    """A tooth or claw: a four-sided point."""
    x, y, z = base
    verts = [(x - w, y - w, z), (x + w, y - w, z), (x + w, y + w, z), (x - w, y + w, z), tip]
    mid = [(base[k] * 2 + tip[k]) / 3 for k in range(3)]
    _outward(mesh, verts, [(i, (i + 1) % 4, 4) for i in range(4)], lambda m: mid, mat, smooth=False)


def _tail(mesh, path, radii, mat, n=6):
    """A tapering tube along a path lying in one x-z plane."""
    verts = []
    for i, (p, r) in enumerate(zip(path, radii)):
        q, o = path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]
        tx, tz = q[0] - o[0], q[2] - o[2]
        length = math.hypot(tx, tz) or 1.0
        ux, uz = -tz / length, tx / length
        for k in range(n):
            t = 2 * math.pi * k / n
            verts.append((p[0] + ux * r * math.cos(t), p[1] + r * math.sin(t), p[2] + uz * r * math.cos(t)))
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)
             for i in range(len(path) - 1) for k in range(n)]

    def axis(m):
        best = None
        for a, b in zip(path, path[1:]):
            d = [b[k] - a[k] for k in range(3)]
            t = max(0.0, min(1.0, sum((m[k] - a[k]) * d[k] for k in range(3)) / sum(v * v for v in d)))
            c = [a[k] + d[k] * t for k in range(3)]
            if best is None or math.dist(c, m) < math.dist(best, m):
                best = c
        return best

    _outward(mesh, verts, faces, axis, mat)


def _sculpted_lion_shoulder(mesh, lx0, lx1, ly0, ly1, lz0, mat):
    """A low couchant Chola/Nayaka stone lion on the upper front-stair wall, facing east."""
    yc = 0.5 * (ly0 + ly1)
    _chamfer_box(mesh, lx0, lx1, ly0, ly1, lz0, lz0 + 0.10, mat, c=0.02)
    z = lz0 + 0.09

    def at(x, y, h):
        return (lx0 + x, yc + y, z + h)

    def ball(x, y, h, rx, ry, rz, pitch=0.0, n=10, rings=5, m=mat):
        _ellipsoid(mesh, at(x, y, h), (rx, ry, rz), m, pitch, n, rings)

    def block(x0, x1, half, h0, h1, y=0.0, c=0.02, m=mat):
        _chamfer_box(mesh, lx0 + x0, lx0 + x1, yc + y - half, yc + y + half, z + h0, z + h1, m, c=c)

    # low body, broad chest, folded haunches
    ball(0.50, 0.0, 0.19, 0.44, 0.19, 0.18, 0.10, 12, 6)
    ball(0.86, 0.0, 0.25, 0.21, 0.245, 0.25, 0.0, 12, 6)
    for side in (-1, 1):
        ball(0.27, side * 0.16, 0.19, 0.23, 0.10, 0.20, 0.45)
        block(0.30, 0.56, 0.055, -0.01, 0.09, side * 0.20)
        # forelegs stretched out in front, ending in toed paws with claws
        ball(0.92, side * 0.17, 0.16, 0.095, 0.075, 0.18, -0.30, 8, 5)
        ball(1.06, side * 0.17, 0.075, 0.22, 0.068, 0.072, 0.0, 8, 5)
        block(1.17, 1.31, 0.082, -0.01, 0.10, side * 0.17, c=0.03)
        for toe in (-0.052, 0.0, 0.052):
            ball(1.31, side * 0.17 + toe, 0.035, 0.038, 0.027, 0.042, 0.0, 6, 3)
            _spike(mesh, at(1.34, side * 0.17 + toe, 0.02), at(1.385, side * 0.17 + toe, -0.005), 0.012, mat)
        ball(0.50, side * 0.20, 0.04, 0.05, 0.055, 0.045, 0.0, 6, 3)
    # mane mass, skull
    ball(0.93, 0.0, 0.46, 0.14, 0.255, 0.24, 0.0, 12, 6)
    ball(1.04, 0.0, 0.53, 0.15, 0.175, 0.165, 0.0, 12, 6)
    ball(0.91, 0.0, 0.52, 0.12, 0.235, 0.21, 0.0, 6, 3)    # neck, closing the gap behind the mane
    # square muzzle above a dropped jaw: an open, grinning mouth
    block(1.10, 1.33, 0.135, 0.485, 0.585, c=0.022)
    block(1.09, 1.28, 0.115, 0.355, 0.400, c=0.014)
    block(1.09, 1.17, 0.110, 0.400, 0.485, m=DARK)
    ball(1.23, 0.0, 0.412, 0.095, 0.052, 0.018, -0.15, 8, 4)               # tongue
    ball(1.325, 0.0, 0.587, 0.032, 0.088, 0.034, 0.0, 8, 4)                # flat broad nose
    for side in (-1, 1):
        ball(1.20, side * 0.138, 0.468, 0.050, 0.030, 0.032, 0.6, 6, 3)    # upturned lip corner
        for y, drop, w in ((0.108, 0.075, 0.020), (0.064, 0.038, 0.014), (0.022, 0.034, 0.014)):
            _spike(mesh, at(1.312, side * y, 0.488), at(1.318, side * y, 0.488 - drop), w, mat)
        for y, rise, w in ((0.092, 0.062, 0.017), (0.052, 0.030, 0.012), (0.018, 0.028, 0.012)):
            _spike(mesh, at(1.262, side * y, 0.397), at(1.268, side * y, 0.397 + rise), w, mat)
        _spike(mesh, at(1.22, side * 0.122, 0.488), at(1.225, side * 0.122, 0.447), 0.014, mat)
        # bulging eyes under a heavy brow
        ball(1.165, side * 0.092, 0.625, 0.052, 0.055, 0.050, 0.0, 8, 5)
        ball(1.215, side * 0.092, 0.625, 0.014, 0.022, 0.022, 0.0, 6, 3, DARK)
        ball(1.165, side * 0.098, 0.684, 0.065, 0.085, 0.028, 0.25, 8, 5)
        ball(1.20, side * 0.035, 0.668, 0.040, 0.040, 0.024, 0.0, 6, 3)
    # mane of ringed curls: two rows round the face, then a bib down the chest
    for x, ry, rz, hz, span, count, forward in ((1.060, 0.225, 0.180, 0.515, 138, 11, 0.9),
                                                (0.945, 0.275, 0.235, 0.485, 125, 9, 0.2)):
        for i in range(count):
            t = math.radians(-span + 2 * span * i / (count - 1))
            _curl(mesh, at(x, ry * math.sin(t), hz + rz * math.cos(t)), (forward, math.sin(t), math.cos(t)),
                  0.040, 0.020, mat)
    for x, y, h in ((1.085, -0.062, 0.300), (1.085, 0.062, 0.300), (1.095, 0.0, 0.215), (1.055, -0.085, 0.215),
                    (1.055, 0.085, 0.215), (1.06, 0.0, 0.130)):
        _curl(mesh, at(x, y, h), (1.0, y * 2, 0.0), 0.032, 0.017, mat)
    # tail lifted from the rump and curled forward over the back
    path = [at(x, 0.0, h) for x, h in ((0.12, 0.10), (0.035, 0.24), (0.05, 0.38), (0.17, 0.47), (0.34, 0.48),
                                       (0.47, 0.44), (0.54, 0.40))]
    _tail(mesh, path, (0.050, 0.045, 0.040, 0.036, 0.032, 0.030, 0.028), mat)
    ball(0.57, 0.0, 0.385, 0.070, 0.055, 0.058, -0.5, 8, 5)
    _curl(mesh, at(0.57, 0.062, 0.385), (0.0, 1.0, 0.0), 0.030, 0.013, mat)
    _curl(mesh, at(0.57, -0.062, 0.385), (0.0, -1.0, 0.0), 0.030, 0.013, mat)


def _front_stair_balustrade(mesh, top_x, bot_x, y_inner, side, floor_z, z0, mat):
    """Solid sloping front-stair balustrade with carved stone surul volute foot, crouching lion shoulder & side arch."""
    thick = 0.58
    y0, y1 = sorted((y_inner, y_inner + side * thick))
    h_wall = 0.84
    x_sh = top_x + 1.48
    z_sh = floor_z + h_wall
    z_foot = z0 + 0.74

    # Main solid sloping side wall
    body = [
        (top_x, 0.0),
        (bot_x + 0.30, 0.0),
        (bot_x + 0.30, z_foot),
        (x_sh, z_sh),
        (top_x, z_sh),
    ]
    _extrude_yz_profile(mesh, y0, y1, body, mat)

    # Bold chamfered coping band capping the sloping wall
    yc0, yc1 = y0 - 0.04, y1 + 0.04
    cop = [
        (top_x - 0.04, z_sh - 0.02),
        (x_sh, z_sh - 0.02),
        (bot_x + 0.36, z_foot - 0.02),
        (bot_x + 0.36, z_foot + 0.14),
        (x_sh + 0.04, z_sh + 0.14),
        (top_x - 0.04, z_sh + 0.14),
    ]
    _extrude_yz_profile(mesh, yc0, yc1, cop, STONE)

    # Sculpted stone coiled surul volute scroll curving down & forward at the bottom foot (all matching stone, no dark tire!)
    cx, cz = bot_x + 0.78, z0 + 0.46
    r_out = 0.46
    neck = [
        (bot_x + 0.18, z0 + 0.06),
        (cx, z0 + 0.06),
        (cx + 0.24, cz + 0.34),
        (bot_x + 0.36, z_foot + 0.14),
        (bot_x + 0.18, z_foot + 0.10),
    ]
    _extrude_yz_profile(mesh, y0 + 0.02, y1 - 0.02, neck, mat)
    scroll_pts = [(cx + r_out * math.cos(2 * math.pi * i / 16), cz + r_out * math.sin(2 * math.pi * i / 16)) for i in range(16)]
    _extrude_yz_profile(mesh, y0 - 0.02, y1 + 0.02, scroll_pts, mat)
    # Stepped carved stone spiral relief bosses on BOTH cheeks (subtle stone-on-stone shadow relief)
    for r_ring, out_pad, m_ring in ((0.32, 0.045, STONE), (0.17, 0.085, WALL_STONE)):
        r_pts = [(cx + r_ring * math.cos(2 * math.pi * i / 12), cz + r_ring * math.sin(2 * math.pi * i / 12)) for i in range(12)]
        _extrude_yz_profile(mesh, y0 - out_pad, y0 + 0.02, r_pts, m_ring)
        _extrude_yz_profile(mesh, y1 - 0.02, y1 + out_pad, r_pts, m_ring)
    mesh.box(bot_x + 0.14, bot_x + 1.28, y0 - 0.04, y1 + 0.04, 0.0, z0 + 0.16, mat)

    # 3D sculpted crouching lion/yali perched on upper shoulder facing east (+X)
    _sculpted_lion_shoulder(mesh, top_x + 0.08, top_x + 1.44, y0 + 0.03, y1 - 0.03, z_sh + 0.12, STONE)

    # Recessed arched dark vault opening at west base of stair cheek wall (clears porch-base lower mouldings cleanly!)
    ax0, ax1 = top_x + 1.02, top_x + 2.18
    az0, az1 = z0, z0 + 1.24
    if side < 0:
        ay0, ay1 = y0 - 0.03, y0 + 0.06
        fy0, fy1 = y0 - 0.06, y0 + 0.02
    else:
        ay0, ay1 = y1 - 0.06, y1 + 0.03
        fy0, fy1 = y1 - 0.02, y1 + 0.06
    acx = 0.5 * (ax0 + ax1)
    ar = 0.5 * (ax1 - ax0)
    arch_pts = [(ax0, az0), (ax1, az0)]
    for i in range(11):
        ang = math.pi * i / 10.0
        arch_pts.append((acx + ar * math.cos(ang), az1 - ar * 0.50 + ar * 0.55 * math.sin(ang)))
    _extrude_yz_profile(mesh, ay0, ay1, arch_pts, DARK)
    mesh.box(ax0 - 0.09, ax0, fy0, fy1, az0, az1 - ar * 0.45, STONE)
    mesh.box(ax1, ax1 + 0.09, fy0, fy1, az0, az1 - ar * 0.45, STONE)


def build(ctx):
    D = ctx.D
    floor = D.v("mukhamandapa_porch.floor_z")
    hall = D.v("mahamandapa.floor_z")
    wx0, wx1 = D.v("mukhamandapa_porch.west_part.x_min"), D.v("mukhamandapa_porch.west_part.x_max")
    ex1 = D.v("mukhamandapa_porch.east_part.x_max")
    wy, ey = D.v("mukhamandapa_porch.west_part.y_max"), D.v("mukhamandapa_porch.east_part.y_max")
    ph, roof = D.v("mukhamandapa_porch.pillar_height"), D.v("mukhamandapa_porch.roof_top_z")

    # ---- 1. Porch pavilion ----
    p = ctx.part("porch-pavilion", "porch", "unknown", "approximate")
    s_col = Solid()
    for x, y in PILLARS:
        h = PILLAR / 2
        s_col.add(x - h, x + h, y - h, y + h, floor, floor + ph, "granite")
        s_col.add(x - h * 1.5, x + h * 1.5, y - h * 1.5, y + h * 1.5, floor + ph - 0.35, floor + ph, "granite")
    s_col.add(wx0, wx1, -wy, wy, floor + ph, roof, "granite")
    s_col.add(wx1, ex1, -ey, ey, floor + ph, roof, "granite")
    p.solid(s_col, vis=False, col=True)

    m = Mesh()
    z_beam_bot = floor + ph  # 8.50
    for x, y in PILLARS:
        if x > 72.0 and abs(y) < 3.5:
            # Two large heavy pillars flanking the front stair
            dirs = [(-1, 0, 1.05), (1, 0, 0.80), (0, -1, 1.05), (0, 1, 1.05)]
            _carved_pillar(m, x, y, floor, z_beam_bot, dirs, STONE, scale=1.36, front_pier=True)
        elif x > 72.0:
            # Front outer corner pillars
            dirs = [(-1, 0, 0.92), (1, 0, 0.72), (0, -1, 0.92), (0, 1, 0.92)]
            _carved_pillar(m, x, y, floor, z_beam_bot, dirs, STONE, scale=1.14)
        else:
            # Slimmer inner/back pillars further back
            dirs = [(-1, 0, 0.82), (1, 0, 0.82), (0, -1, 0.82), (0, 1, 0.82)]
            _carved_pillar(m, x, y, floor, z_beam_bot, dirs, STONE, scale=0.88)
    for x, y in WING_PILLARS:
        dirs = [(-1, 0, 0.76), (1, 0, 0.64), (0, -1 if y > 0 else 1, 0.82)]
        _carved_pillar(m, x, y, floor, z_beam_bot - 0.22, dirs, STONE, scale=0.90)

    # Beams & roof slabs (compact crest 9.42 + 0.42 fine dentil frieze = 9.84 m keeps sightline to ardhamandapa open!)
    z_main_crest = roof - 0.18  # 9.42
    z_wing_crest = roof - 0.60  # 9.00
    m.box(wx0, ex1, -ey, ey, z_beam_bot, z_main_crest, STONE)
    for side in (-1, 1):
        ya, yb = sorted((side * (ey - 0.15), side * wy))
        m.box(wx0, wx1, ya, yb, z_beam_bot - 0.22, z_wing_crest, STONE)
    # Recessed interior ceiling beams
    for y in (-4.7, -2.7, 2.7, 4.7):
        m.box(wx0, ex1, y - 0.26, y + 0.26, z_beam_bot - 0.16, z_beam_bot + 0.02, DARK)
    for x in (68.7, 70.2, 73.1):
        m.box(x - 0.26, x + 0.26, -ey + 0.1, ey - 0.1, z_beam_bot - 0.16, z_beam_bot + 0.02, DARK)

    # Heavy thick old-stone kodungai overhang (swelling upper roll, 6.2 cm broad ribs ~0.35 m apart, ~0.20 m thick uneven lip)
    main_top, main_bot = _kodungai_profile(z_main_crest, z_beam_bot - 0.42, 1.66)
    _kodungai_strip(m, (ex1, -ey), (ex1, ey), (1.0, -1.0), (1.0, 1.0), main_top, main_bot, STONE, WALL_STONE, rib_step=0.35)
    _kodungai_strip(m, (wx0, -ey), (ex1, -ey), (0.0, -1.0), (1.0, -1.0), main_top, main_bot, STONE, WALL_STONE, rib_step=0.35)
    _kodungai_strip(m, (ex1, ey), (wx0, ey), (1.0, 1.0), (0.0, 1.0), main_top, main_bot, STONE, WALL_STONE, rib_step=0.35)

    # Lower flanking wing kodungai eaves (tucked cleanly under main eave at |y| = ey - 0.20 so zero gap!)
    wing_top, wing_bot = _kodungai_profile(z_wing_crest, z_beam_bot - 0.68, 1.32)
    _kodungai_strip(m, (wx1, -wy), (wx1, -(ey - 0.20)), (1.0, -1.0), (1.0, 0.0), wing_top, wing_bot, STONE, WALL_STONE, rib_step=0.35)
    _kodungai_strip(m, (wx0, -wy), (wx1, -wy), (0.0, -1.0), (1.0, -1.0), wing_top, wing_bot, STONE, WALL_STONE, rib_step=0.35)
    _kodungai_strip(m, (wx1, ey - 0.20), (wx1, wy), (1.0, 0.0), (1.0, 1.0), wing_top, wing_bot, STONE, WALL_STONE, rib_step=0.35)
    _kodungai_strip(m, (wx1, wy), (wx0, wy), (1.0, 1.0), (0.0, 1.0), wing_top, wing_bot, STONE, WALL_STONE, rib_step=0.35)

    # Fine carved dentil entablature row above main kodungai (9.42..9.84) & lower wings (9.00..9.36)
    _carved_frieze_band(m, wx0, ex1, -ey, ey, z_main_crest, z_main_crest + 0.42, ("E", "S", "N"), STONE)
    for side, s_tag in ((-1, "S"), (1, "N")):
        ya, yb = sorted((side * (ey + 0.02), side * wy))
        _carved_frieze_band(m, wx0, wx1, ya, yb, z_wing_crest, z_wing_crest + 0.36, ("E", s_tag), STONE)

    p.add(m, vis=True, col=False)

    # ---- 2. Inner steps from porch into hall (exact baseline collision, dark shadowed stone in vis) ----
    q = ctx.part("porch-inner-steps", "porch", "unknown", "approximate")
    half = D.v("mahamandapa.east_door_width") / 2 + 0.4
    flight(q, wx0, wx0 + 1.2, -half, half, "x", hall, floor, 3, mat=DARK, base=floor)

    # ---- 3. Front stair: 17 visible steps + sculpted balustrades (exact baseline collision!) ----
    st = "mukhamandapa_porch.front_stair"
    top, bottom = D.v(f"{st}.x_top"), D.v(f"{st}.x_bottom")
    w = D.v(f"{st}.width") / 2
    z0 = D.v(f"{st}.z_bottom")
    f = ctx.part("porch-front-stair", "porch-front-stair", "unknown", "approximate")

    f.col.ramp(top, bottom, -w, w, "x", floor, z0, "granite", base=0.0 - 0.12)
    for side in (-1, 1):
        a, b = (-w - GUARD, -w) if side < 0 else (w, w + GUARD)
        f.col.ramp(top, bottom, a, b, "x", floor + 1.4, z0 + 1.4, "granite", base=0.0)

    fm = Mesh()
    n_vis = 17
    rise = (floor - z0) / n_vis
    going = (bottom - top) / n_vis
    for i in range(n_vis):
        t_top = floor - i * rise
        x_a = top + i * going
        x_b = x_a + going
        fm.box(x_a, x_b, -w, w, 0.0, t_top, ROOF_STONE)
        fm.box(x_b - 0.015, x_b + 0.028, -w, w, t_top - 0.05, t_top, STONE)
        if i < n_vis - 1:
            fm.box(x_b - 0.01, x_b + 0.015, -w, w, t_top - rise, t_top - 0.05, DARK)
    for side in (-1, 1):
        _front_stair_balustrade(fm, top, bottom, side * w, side, floor, z0, ROOF_STONE)
    f.add(fm, vis=True, col=False)

    # ---- 4. Porch side stairs (exact baseline collision; light open iron stair on south, rough open stone steps on north) ----
    ss = "mukhamandapa_porch.side_stairs"
    cx, sw = D.v(f"{ss}.x_centre"), D.v(f"{ss}.width") / 2
    y0, y1 = D.v(f"{ss}.y_run")
    ns = D.v(f"{ss}.risers")
    g = ctx.part("porch-side-stairs", "porch-side-stair", "unknown", "approximate")
    gm = Mesh()
    for side in (-1, 1):
        lo, hi = sorted((side * y0, side * y1))
        za, zb = (0, floor) if side < 0 else (floor, 0)
        # Keep exact baseline collision ramps!
        g.col.ramp(cx - sw, cx + sw, lo, hi, "y", za, zb, "granite", base=-0.12)
        for a, b in ((cx - sw - GUARD, cx - sw), (cx + sw, cx + sw + GUARD)):
            g.col.ramp(a, b, lo, hi, "y", za + 1.4, zb + 1.4, "granite", base=0.0)
        # The viewer stands a visitor on the highest of its foot probes, 0.15 m up the slope, so the
        # steps are drawn there; 0.1 m risers keep every step within 0.05 m of the feet.
        ns_vis = math.ceil(floor / 0.098)
        r_s = floor / ns_vis
        g_s = (hi - lo) / ns_vis
        lift = 0.15 * floor / (hi - lo)
        tops = []
        for i in range(ns_vis + 4):
            top = min(floor, floor - (i + 0.5) * r_s + lift)
            if top > 0.03:
                tops.append((i, top))
        if side < 0:
            # SOUTH: light open modern iron steps + slim stringers & thin iron railing (moulded porch-base stays visible behind!)
            # Two slim sloping iron stringers along outer edges (clamped cleanly at z >= 0.0!)
            for sx in (cx - sw + 0.04, cx + sw - 0.04):
                s_prof = [
                    (lo, 0.0), (lo + 0.22, 0.0),
                    (hi, zb - 0.10), (hi, zb - 0.02), (hi - lift / floor * (hi - lo), zb - 0.02), (lo, 0.14),
                ]
                s_neg = [(sx - 0.035, yy, zz) for yy, zz in s_prof]
                s_pos = [(sx + 0.035, yy, zz) for yy, zz in s_prof]
                gm.poly(s_neg[::-1], IRON)
                gm.poly(s_pos, IRON)
                for ii in range(len(s_prof)):
                    jj = (ii + 1) % len(s_prof)
                    gm.poly([s_neg[ii], s_neg[jj], s_pos[jj], s_pos[ii]], IRON)
            # Thin open treads (leaving open air beneath!)
            for i, t_top in tops:
                ya = hi - (i + 1) * g_s
                gm.box(cx - sw, cx + sw, ya, ya + g_s, max(0.0, t_top - 0.055), t_top, DARK)
            # Two light vertical support struts under mid-span
            for sx in (cx - sw + 0.06, cx + sw - 0.06):
                ym = 0.5 * (lo + hi)
                zm = 0.5 * (za + zb)
                gm.box(sx - 0.035, sx + 0.035, ym - 0.035, ym + 0.035, 0.0, zm - 0.06, IRON)
            # Thin open iron handrail + mid-rail + slim posts on both sides
            for sx in (cx - sw + 0.02, cx + sw - 0.02):
                for h_rail in (0.58, 1.08):
                    r_prof = [
                        (lo, za + h_rail - 0.02), (hi, zb + h_rail - 0.02),
                        (hi, zb + h_rail + 0.025), (lo, za + h_rail + 0.025),
                    ]
                    rn = [(sx - 0.02, yy, zz) for yy, zz in r_prof]
                    rp = [(sx + 0.02, yy, zz) for yy, zz in r_prof]
                    gm.poly(rn[::-1], IRON)
                    gm.poly(rp, IRON)
                    for ii in range(4):
                        jj = (ii + 1) % 4
                        gm.poly([rn[ii], rn[jj], rp[jj], rp[ii]], IRON)
                for k_p in range(6):
                    t_p = k_p / 5.0
                    yp = lo + (hi - lo) * t_p
                    zp = za + (zb - za) * t_p
                    gm.box(sx - 0.018, sx + 0.018, yp - 0.018, yp + 0.018, zp, zp + 1.10, IRON)
        else:
            # NORTH: rough open-sided stone steps without huge solid triangular cheek walls (moulded porch-base stays visible!)
            for i, t_top in tops:
                ya = lo + i * g_s
                # Stepped stone slab (about 0.45 m thick under the step rather than solid wall to the ground)
                gm.box(cx - sw, cx + sw, ya, ya + g_s, max(0.0, t_top - 0.45), t_top, WALL_STONE)
            # Compact rough stone pier under middle of flight
            ym = 0.5 * (lo + hi)
            zm = 0.5 * (za + zb)
            gm.box(cx - sw + 0.15, cx + sw - 0.15, ym - 0.35, ym + 0.35, 0.0, zm - 0.20, WALL_STONE)
            # Thin iron safety rail on outer edges
            for sx in (cx - sw + 0.02, cx + sw - 0.02):
                r_prof = [
                    (lo, za + 1.04), (hi, zb + 1.04),
                    (hi, zb + 1.09), (lo, za + 1.09),
                ]
                rn = [(sx - 0.02, yy, zz) for yy, zz in r_prof]
                rp = [(sx + 0.02, yy, zz) for yy, zz in r_prof]
                gm.poly(rn[::-1], IRON)
                gm.poly(rp, IRON)
                for ii in range(4):
                    jj = (ii + 1) % 4
                    gm.poly([rn[ii], rn[jj], rp[jj], rp[ii]], IRON)
                for k_p in range(5):
                    t_p = k_p / 4.0
                    yp = lo + (hi - lo) * t_p
                    zp = za + (zb - za) * t_p
                    gm.box(sx - 0.018, sx + 0.018, yp - 0.018, yp + 0.018, zp, zp + 1.08, IRON)
    g.add(gm, vis=True, col=False)

    # ---- 5. Porch edge railings (exact baseline bounds, open iron-grille railings in vis) ----
    r = ctx.part("porch-guards", "porch", "unknown", "approximate")
    t = GUARD
    rm = Mesh()

    def _railing_run(ax0, ax1, ay0, ay1):
        rm.box(ax0, ax1, ay0, ay1, floor, floor + 0.20, STONE)
        long_x = (ax1 - ax0) >= (ay1 - ay0)
        if long_x:
            yc = 0.5 * (ay0 + ay1)
            for rz in (floor + 0.52, floor + 0.88, floor + 1.24):
                rm.box(ax0, ax1, yc - 0.022, yc + 0.022, rz, rz + 0.036, IRON)
            x = ax0 + 0.12
            while x < ax1 - 0.05:
                rm.box(x - 0.014, x + 0.014, yc - 0.014, yc + 0.014, floor + 0.20, floor + 1.26, IRON)
                x += 0.24
        else:
            xc = 0.5 * (ax0 + ax1)
            for rz in (floor + 0.52, floor + 0.88, floor + 1.24):
                rm.box(xc - 0.022, xc + 0.022, ay0, ay1, rz, rz + 0.036, IRON)
            y = ay0 + 0.12
            while y < ay1 - 0.05:
                rm.box(xc - 0.014, xc + 0.014, y - 0.014, y + 0.014, floor + 0.20, floor + 1.26, IRON)
                y += 0.24

    for side in (-1, 1):
        for a, b in ((wx0, cx - sw), (cx + sw, wx1)):
            lo, hi = sorted((side * (wy - t), side * wy))
            _railing_run(a, b, lo, hi)
            r.rail(a, b, lo, hi, floor)
        lo, hi = sorted((side * ey, side * wy))
        _railing_run(wx1 - t, wx1, lo, hi)
        r.rail(wx1 - t, wx1, lo, hi, floor)
        lo, hi = sorted((side * (ey - t), side * ey))
        _railing_run(wx1, ex1, lo, hi)
        r.rail(wx1, ex1, lo, hi, floor)
        lo, hi = sorted((side * (w + t), side * (ey - t)))
        _railing_run(ex1 - t, ex1, lo, hi)
        r.rail(ex1 - t, ex1, lo, hi, floor)
    r.add(rm, vis=True, col=False)
