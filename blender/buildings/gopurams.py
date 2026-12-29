"""The two Chola gate towers on the axis."""
import math

from lib.geom import Mesh, Solid, circle, rect
from lib.shapes import aedicule, dome

CORNICE = 0.45


def build(ctx):
    one(ctx, "rajarajan")
    one(ctx, "keralantakan")


def one(ctx, key):
    D = ctx.D
    g = f"{key}_gopuram"
    x0, x1 = D.v(f"{g}.x_min"), D.v(f"{g}.x_max")
    y0, y1 = D.v(f"{g}.y_min"), D.v(f"{g}.y_max")
    height, base = D.v(f"{g}.height"), D.v(f"{g}.stone_base_top_z")
    pw, ph = D.v(f"{g}.passage_width") / 2, D.v(f"{g}.passage_height")
    tiers, finials = D.v(f"{g}.tier_heights"), D.v(f"{g}.finials")
    if abs(base + sum(tiers) - height) > 0.01:
        raise ValueError(f"{g}: base and tier heights do not add to the height")
    p = ctx.part(f"{key}-gopuram", f"{key}-gopuram", "chola", "approximate")
    cx = (x0 + x1) / 2

    s = Solid()
    s.add(x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, 0, base - 0.6, "granite")
    s.add(x0, x1, y0, y1, 0, 1.2, "granite")           # plinth, at the full footprint
    s.add(x0, x1, y0, y1, base - 0.6, base, "granite")  # cornice
    # pilasters on both faces and the ends
    y = y0 + 1.0
    while y < y1 - 1.4:
        s.add(x0, x1, y, y + 0.5, 1.2, base - 0.6, "granite")
        y += 2.6
    x = x0 + 1.0
    while x < x1 - 1.4:
        s.add(x, x + 0.5, y0, y1, 1.2, base - 0.6, "granite")
        x += 2.6
    s.cut(x0 - 1, x1 + 1, -pw, pw, 0, ph)
    for a in (x0, x1 - 0.5):  # door frame at each mouth
        s.add(a, a + 0.5, -pw - 0.5, -pw, 0, ph + 0.5, "granite-dark")
        s.add(a, a + 0.5, pw, pw + 0.5, 0, ph + 0.5, "granite-dark")
        s.add(a, a + 0.5, -pw, pw, ph, ph + 0.5, "granite-dark")
    p.solid(s)

    depth = (x1 - x0) / 2
    half_y = (D.v(f"{g}.upper_body_width") / 2) if key == "rajarajan" else (y1 - y0) * 0.4
    top_y = (D.v(f"{g}.roof_length_y") / 2) if key == "keralantakan" else half_y * 0.6
    half_x, top_x = depth * 0.78, depth * 0.36
    m = Mesh()
    z = base
    n = len(tiers)
    for i, h in enumerate(tiers[:-1]):
        f0, f1 = i / (n - 1), (i + 1) / (n - 1)
        hx, hy = half_x + (top_x - half_x) * f0, half_y + (top_y - half_y) * f0
        nx, ny = half_x + (top_x - half_x) * f1, half_y + (top_y - half_y) * f1
        body = z + h * 0.72
        m.box(cx - hx, cx + hx, -hy, hy, z, body, "stucco")
        m.box(cx - hx - CORNICE, cx + hx + CORNICE, -hy - CORNICE, hy + CORNICE, body, body + h * 0.1, "stucco")
        m.box(cx - nx - 0.15, cx + nx + 0.15, -ny - 0.15, ny + 0.15, body + h * 0.1, z + h, "painted")
        count = max(3, int(hy * 2 / 2.6))
        for side in (-1, 1):
            for k in range(count):
                c = -hy + (k + 0.5) * 2 * hy / count
                a, b = sorted((cx + side * hx, cx + side * (hx + 0.35)))
                aedicule(m, a, b, c - 0.7, c + 0.7, z, body, "stucco")
            for k in range(3):
                c = cx - hx + (k + 0.5) * 2 * hx / 3
                a, b = sorted((side * hy, side * (hy + 0.35)))
                aedicule(m, c - 0.7, c + 0.7, a, b, z, body, "stucco")
        z += h
    # last storey: short neck, barrel roof along north-south, finials
    h = tiers[-1]
    neck = h * 0.3
    m.box(cx - top_x, cx + top_x, -top_y, top_y, z, z + neck, "stucco")
    roof_h = h * 0.48
    k = 10
    profile = [(math.cos(math.pi * i / k) * (top_x + 0.5), math.sin(math.pi * i / k) * roof_h) for i in range(k + 1)]
    zr = z + neck
    for (ax, az), (bx, bz) in zip(profile, profile[1:]):
        m.poly([(cx + ax, -top_y, zr + az), (cx + ax, top_y, zr + az), (cx + bx, top_y, zr + bz), (cx + bx, -top_y, zr + bz)], "stucco")
    m.poly([(cx + ax, -top_y, zr + az) for ax, az in profile], "painted")
    m.poly([(cx + ax, top_y, zr + az) for ax, az in profile][::-1], "painted")
    m.poly([(cx - top_x - 0.5, -top_y, zr), (cx - top_x - 0.5, top_y, zr), (cx + top_x + 0.5, top_y, zr), (cx + top_x + 0.5, -top_y, zr)], "stucco")
    crest = zr + roof_h
    for i in range(finials):
        y = -top_y * 0.85 + i * (1.7 * top_y / (finials - 1))
        m.revolve(cx, y, [(crest - 0.1, 0.12), (crest + (height - crest) * 0.45, 0.35), (height, 0.02)], "gilded", n=8)
    p.add(m, col=True)

    if key == "rajarajan":
        guardians(ctx, x1, pw)
        niches = ctx.part("rajarajan-small-shrines", "rajarajan-gopuram", "chola", "approximate")
        s = Solid()
        for side in (-1, 1):
            for z0 in (0.0, 1.2 + 3.5):
                c = side * (y1 - 2.6)
                s.add(x1, x1 + 0.45, c - 1.0, c + 1.0, z0, z0 + 3.0, "granite")
                s.cut(x1 + 0.15, x1 + 0.45, c - 0.55, c + 0.55, z0 + 0.6, z0 + 2.4)
        niches.solid(s)


def guardians(ctx, x, pw):
    D = ctx.D
    h, w = D.v("rajarajan_gopuram.dvarapala_height"), D.v("rajarajan_gopuram.dvarapala_width")
    p = ctx.part("rajarajan-dvarapalas", "dvarapala", "chola", "approximate")
    for side in (-1, 1):
        c = side * (pw + 0.7 + w / 2)
        m = Mesh()
        m.box(x, x + 0.7, c - w / 2, c + w / 2, 0, 0.5, "granite-dark")
        m.box(x, x + 0.5, c - w * 0.3, c + w * 0.3, 0.5, h * 0.55, "granite-dark")
        m.box(x, x + 0.55, c - w * 0.42, c + w * 0.42, h * 0.55, h * 0.8, "granite-dark")
        m.box(x, x + 0.55, c - w * 0.2, c + w * 0.2, h * 0.8, h, "granite-dark")
        p.add(m, col=True)
