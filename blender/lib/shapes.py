"""Shapes shared by several buildings."""
from .geom import Mesh, Solid, circle, rect

GUARD = 0.25  # thickness of a balustrade


def flight(part, x0, x1, y0, y1, axis, za, zb, risers, mat="granite", base=None):
    """A stair: visible treads, collision ramp. za is the height at the low-coordinate end."""
    base = min(za, zb) if base is None else base
    lo, hi = (x0, x1) if axis == "x" else (y0, y1)
    rise = abs(za - zb) / risers
    going = (hi - lo) / risers
    m = Mesh()
    for i in range(risers):
        # tread i counts from the top end
        top = max(za, zb) - (i + 1) * rise
        a = (lo + i * going) if za > zb else (hi - (i + 1) * going)
        if top - base < 1e-3:
            continue
        if axis == "x":
            m.box(a, a + going, y0, y1, base, top, mat)
        else:
            m.box(x0, x1, a, a + going, base, top, mat)
    part.add(m)
    part.col.ramp(x0, x1, y0, y1, axis, za, zb, mat, base=base - 0.12)


def balustrades(part, x0, x1, y0, y1, axis, za, zb, mat="granite", base=None, sides=(True, True), height=0.7):
    """Low walls flanking a flight (outside its clear width), with taller invisible guards."""
    base = min(za, zb) - 0.05 if base is None else base
    for side, on in enumerate(sides):
        if not on:
            continue
        if axis == "x":
            a, b = (y0 - GUARD, y0) if side == 0 else (y1, y1 + GUARD)
            part.vis.ramp(x0, x1, a, b, axis, za + height, zb + height, mat, base=base)
            part.col.ramp(x0, x1, a, b, axis, za + 1.4, zb + 1.4, mat, base=base)
        else:
            a, b = (x0 - GUARD, x0) if side == 0 else (x1, x1 + GUARD)
            part.vis.ramp(a, b, y0, y1, axis, za + height, zb + height, mat, base=base)
            part.col.ramp(a, b, y0, y1, axis, za + 1.4, zb + 1.4, mat, base=base)


def stepped_platform(part, x0, x1, y0, y1, top, mat, steps=3, tread=0.35, strip=None):
    """A low platform with steps all round; collision is one sloping skirt.

    `strip` = (half width, material) paves an east-west band into the top surface itself
    (a separate slab a few millimetres proud would flicker at a distance).
    """
    rise = top / steps
    s = Solid()
    for i in range(steps):
        d = (steps - 1 - i) * tread
        s.add(x0 - d, x1 + d, y0 - d, y1 + d, i * rise, (i + 1) * rise, mat)
        if strip:
            half, strip_mat = strip
            s.add(x0 - d, x1 + d, -half, half, (i + 0.5) * rise, (i + 1) * rise, strip_mat)
    part.solid(s, col=False)
    d = steps * tread
    part.col.prism(rect(x0 - d, x1 + d, y0 - d, y1 + d), -0.02, top, mat, rect(x0, x1, y0, y1))


def nandi(mesh: Mesh, cx, cy, z, length, width, height, heading, mat="granite"):
    """A couchant bull filling exactly length x width x height, head toward heading (+x,-x,+y,-y)."""
    def box(u0, u1, v0, v1, h0, h1):
        # u along the body (1 = nose), v across, h up; all as fractions.
        a, b = (u0 - 0.5) * length, (u1 - 0.5) * length
        c, d = (v0 - 0.5) * width, (v1 - 0.5) * width
        if heading == "+x":
            xs, ys = (a, b), (c, d)
        elif heading == "-x":
            xs, ys = (-b, -a), (c, d)
        elif heading == "+y":
            xs, ys = (c, d), (a, b)
        else:
            xs, ys = (c, d), (-b, -a)
        mesh.box(cx + xs[0], cx + xs[1], cy + ys[0], cy + ys[1], z + h0 * height, z + h1 * height, mat)

    box(0.0, 0.92, 0.0, 1.0, 0.0, 0.12)     # folded legs and base
    box(0.04, 0.72, 0.1, 0.9, 0.12, 0.55)   # body
    box(0.50, 0.68, 0.3, 0.7, 0.55, 0.70)   # hump
    box(0.66, 0.84, 0.25, 0.75, 0.30, 0.80)  # neck
    box(0.76, 1.0, 0.28, 0.72, 0.58, 0.90)  # head
    box(0.78, 0.84, 0.22, 0.34, 0.90, 1.0)  # horns
    box(0.78, 0.84, 0.66, 0.78, 0.90, 1.0)


def dome(mesh: Mesh, cx, cy, z0, r, height, mat, n=8, finial=True):
    """A bulbous temple dome; total height including the finial is `height`."""
    import math
    h = height * (0.8 if finial else 1.0)
    mesh.revolve(cx, cy, [(z0, r * 0.85), (z0 + h * 0.3, r), (z0 + h * 0.65, r * 0.82), (z0 + h, r * 0.15)],
                 mat, n=n, phase=math.pi / n)
    if finial:
        mesh.revolve(cx, cy, [(z0 + h, r * 0.1), (z0 + h + height * 0.08, r * 0.2), (z0 + height, 0.02)], "gilded", n=8)


def aedicule(mesh: Mesh, x0, x1, y0, y1, z0, z1, mat):
    """A miniature shrine used on tower ledges: body and a rounded cap."""
    split = z0 + (z1 - z0) * 0.6
    mesh.box(x0, x1, y0, y1, z0, split, mat)
    cx, cy, dx, dy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    mesh.prism(rect(x0, x1, y0, y1), split, z1, "stucco" if mat == "stucco" else mat,
               rect(cx - dx * 0.35, cx + dx * 0.35, cy - dy * 0.35, cy + dy * 0.35))
