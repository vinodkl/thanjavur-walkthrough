"""The thirteen-tier tower (hollow), capstone, corner Nandis, neck, dome and finial."""
import math

from lib.geom import Mesh, circle
from lib.shapes import aedicule, nandi

N = 32          # points round each ring
LEDGE = 0.7     # vertical spacing of the inner corbel ledges
CORNICE_AT = 0.68


def square(h):
    pts = []
    for i in range(N):
        t = 2 * math.pi * i / N - math.pi  # start at a fixed angle so rings line up
        c, s = math.cos(t), math.sin(t)
        k = h / max(abs(c), abs(s))
        pts.append((c * k, s * k))
    return pts


def rounded(h, blend):
    out = []
    for i, (x, y) in enumerate(square(h)):
        r = math.hypot(x, y)
        k = 1 + blend * (h / r - 1)
        out.append((x * k, y * k))
    return out


def interp(table, z):
    for (z0, w0), (z1, w1) in zip(table, table[1:]):
        if z <= z1:
            return w0 + (w1 - w0) * max(0.0, z - z0) / (z1 - z0)
    return table[-1][1]


def build(ctx):
    D = ctx.D
    t = "vimana_tower"
    total = D.v(f"{t}.total_height")  # the one height parameter
    base = D.v("vimana_walls.wall_top_z")
    finial_h = D.v(f"{t}.finial.height")
    neck_h, dome_h = D.v(f"{t}.neck.height"), D.v(f"{t}.dome.height")
    cap_top = total - finial_h - dome_h - neck_h
    tiers = D.v(f"{t}.tiers")
    scale = (cap_top - base) / sum(x["height"] for x in tiers)
    cap_half = D.v(f"{t}.capstone_width") / 2
    profile = D.v(f"{t}.hollow.profile_z_width")
    hollow_top = D.v(f"{t}.hollow.top_z")
    circle_from = D.v(f"{t}.hollow.circle_from_z")

    # outer outline as steps: (z0, z1, half width, material)
    outer, tier_info, z = [], [], base
    for i, tier in enumerate(tiers):
        h, half = tier["height"] * scale, tier["width"] / 2
        body = z + h * CORNICE_AT
        outer.append((z, body, half - 0.45, "granite"))
        outer.append((body, body + h * 0.14, half, "granite"))
        outer.append((body + h * 0.14, z + h, half - 0.65, "granite-dark"))
        tier_info.append((z, h, half))
        z += h
    # the capstone occupies the top of the last tier
    cap_z = hollow_top - (D.v(f"{t}.capstone_top_z") - cap_top)
    outer = [(a, min(b, cap_z), h, m) for a, b, h, m in outer if a < cap_z - 0.02]
    outer.append((cap_z, cap_top, cap_half, "granite"))

    p = ctx.part("vimana-tower", "vimana-tower", "chola", "approximate")
    m = Mesh()
    prev = None
    for a, b, h, mat in outer:
        ring = square(h)
        m.loft(ring, a, ring, b, mat)
        if prev is None:
            annulus(m, square(rounded_half(profile, base)), ring, a, mat, up=False)
        else:
            step_face(m, prev[0], prev[1], ring, h, a, mat)
        prev = (ring, h)
    m.cap(prev[0], cap_top, "granite")

    # inner corbelled shaft
    zs = []
    z = base
    while z < cap_z - 0.05:
        zs.append((z, min(z + LEDGE, cap_z)))
        z += LEDGE
    last = None
    for a, b in zs:
        half = interp(profile, a) / 2
        blend = min(1.0, max(0.0, (a - (circle_from - 7)) / 7))
        ring = rounded(half, blend)
        m.loft(ring, a, ring, b, "granite", inward=True)
        if last is not None:  # underside of the next corbel
            annulus(m, ring, last, a, "granite", up=False)
        last = ring
    m.cap(last, cap_z, "granite-dark", up=False)
    p.add(m, col=True)

    # miniature shrines standing on each ledge
    deco = ctx.part("vimana-tower-shrines", "vimana-tower", "chola", "approximate")
    m = Mesh()
    for i, (z, h, half) in enumerate(tier_info):
        top = z + h * CORNICE_AT
        if top > cap_z - 0.3:
            break
        face = half - 0.45
        size = min(1.6, half * 0.17)
        spots = [-face + size / 2 + 0.05, -face * 0.48, face * 0.48, face - size / 2 - 0.05]
        for side in (-1, 1):
            a, b = sorted((side * face, side * (face + 0.4)))
            for c in spots:
                aedicule(m, c - size / 2, c + size / 2, a, b, z, top, "granite")
                aedicule(m, a, b, c - size / 2, c + size / 2, z, top, "granite")
            w = size * 1.5
            a, b = sorted((side * face, side * (face + 0.55)))
            aedicule(m, -w / 2, w / 2, a, b, z, z + h * 0.98, "granite")
            aedicule(m, a, b, -w / 2, w / 2, z, z + h * 0.98, "granite")
    deco.add(m)

    bulls = ctx.part("vimana-capstone-nandis", "vimana-tower", "chola", "approximate")
    n = D.v(f"{t}.corner_nandis")
    length, width, height = n["length"], n["width"], n["height"]
    m = Mesh()
    a, b = cap_half - length / 2 - 1.3, cap_half - width / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            nandi(m, sx * a, sy * b, cap_top, length, width, height, "+x" if sx > 0 else "-x")
            nandi(m, sx * b, sy * a, cap_top, length, width, height, "+y" if sy > 0 else "-y")
    bulls.add(m)

    crown = ctx.part("vimana-crown", "vimana-crown", "chola", "approximate")
    m = Mesh()
    phase = math.pi / 8
    flat = 1 / math.cos(phase)  # widths are measured across the flats
    nw = D.v(f"{t}.neck.width") / 2 * flat
    m.cylinder(0, 0, nw, cap_top, cap_top + neck_h, "granite", n=8, phase=phase)
    z = cap_top + neck_h
    r = D.v(f"{t}.dome.width") / 2 * flat
    m.revolve(0, 0, [(z, r * 0.9), (z + dome_h * 0.18, r), (z + dome_h * 0.45, r * 0.93),
                     (z + dome_h * 0.72, r * 0.7), (z + dome_h * 0.92, r * 0.36), (z + dome_h, r * 0.13)],
              "granite", n=8, phase=phase)
    w = D.v(f"{t}.dome.width") / 2
    for face in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # the four nasi gables
        cx, cy = face[0] * w, face[1] * w
        dx, dy = (0.35, 1.3) if face[0] else (1.3, 0.35)
        m.box(cx - dx, cx + dx, cy - dy, cy + dy, z + 0.1, z + 1.7, "granite-dark")
        ex, ey = (0.35, 0.1) if face[0] else (0.1, 0.35)
        m.prism([(cx - dx, cy - dy), (cx + dx, cy - dy), (cx + dx, cy + dy), (cx - dx, cy + dy)], z + 1.7, z + 2.7, "granite",
                [(cx - ex, cy - ey), (cx + ex, cy - ey), (cx + ex, cy + ey), (cx - ex, cy + ey)])
    crown.add(m, col=True)

    finial = ctx.part("vimana-finial", "vimana-finial", "chola", D.conf(f"{t}.total_height", f"{t}.finial"))
    m = Mesh()
    z = total - finial_h
    d = D.v(f"{t}.finial.max_diameter") / 2
    k = finial_h
    m.revolve(0, 0, [(z, d * 0.8), (z + k * 0.08, d * 0.45), (z + k * 0.2, d), (z + k * 0.36, d * 0.95),
                     (z + k * 0.46, d * 0.3), (z + k * 0.58, d * 0.7), (z + k * 0.7, d * 0.25),
                     (z + k * 0.8, d * 0.4), (total, 0.01)], "gilded", n=12)
    finial.add(m)


def rounded_half(profile, z):
    return interp(profile, z) / 2


def annulus(m, inner, outer, z, mat, up):
    for i in range(N):
        j = (i + 1) % N
        q = [(*inner[i], z), (*outer[i], z), (*outer[j], z), (*inner[j], z)]
        m.poly(q if up else q[::-1], mat)


def step_face(m, low_ring, low_half, ring, half, z, mat):
    """The horizontal ledge where the outer outline changes width."""
    if half < low_half:
        annulus(m, ring, low_ring, z, mat, up=True)
    elif half > low_half:
        annulus(m, low_ring, ring, z, mat, up=False)
