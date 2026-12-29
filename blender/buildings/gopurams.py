"""The two Chola gate towers on the axis: Rajarajan (inner) and Keralantakan (outer).

After Wikimedia Commons photos of the east and west faces (reference/downloads/step4/gates/,
reference/downloads/step4/cloister/ye001,ye007,ye008,ye010,entr.jpg).
Layouts, relief panels and figures are approximate; only the sourced sizes in dimensions.json are not.
"""
import math
import random

from buildings.tower import _bump, _mini_kapota_rect, _seated_figure, shrine_sala
from lib.carvings import figures
from lib.geom import Mesh, Solid, circle

VOID = "linga-stone"   # dark window and doorway openings
STUCCO, SHADE, STONE = "gate-stucco", "gate-shade", "gate-stone"
FINIAL = "stucco"      # slightly warmer sunlit stucco for the free-standing ridge pots


def build(ctx):
    one(ctx, "rajarajan")
    one(ctx, "keralantakan")
    fort_wall_join(ctx)


def face(cx, side, u0=0.0, v0=0.0, z0=0.0):
    """place(u, v, z) for a wall facing side = 0 east, 1 north, 2 west, 3 south (u x z = v).

    u runs along the wall from the axis, v outward from the plane v0 away from (cx, 0).
    """
    if side == 0:
        return lambda u, v, z: (cx + v0 + v, u0 + u, z0 + z)
    if side == 1:
        return lambda u, v, z: (cx - u0 - u, v0 + v, z0 + z)
    if side == 2:
        return lambda u, v, z: (cx - v0 - v, -u0 - u, z0 + z)
    return lambda u, v, z: (cx + u0 + u, -v0 - v, z0 + z)


def lbox(m, place, u0, u1, v0, v1, z0, z1, mat):
    lo = [place(u0, v0, z0), place(u1, v0, z0), place(u1, v1, z0), place(u0, v1, z0)]
    hi = [place(u0, v0, z1), place(u1, v0, z1), place(u1, v1, z1), place(u0, v1, z1)]
    m.poly(lo, mat)                                        # u x v points down here
    m.poly(hi[::-1], mat)
    for i in range(4):
        j = (i + 1) % 4
        m.poly([lo[j], lo[i], hi[i], hi[j]], mat)


# --------------------------------------------------------------------------- figures

def standing(m, place, h, mat):
    """A plain standing figure, under 100 triangles."""
    for t in (-1, 1):
        lbox(m, place, t * h * 0.075 - h * 0.05, t * h * 0.075 + h * 0.05, 0.02, h * 0.13, 0.0, h * 0.36, mat)
    _bump(m, place, 0.0, 0.0, h * 0.40, h * 0.16, h * 0.17, h * 0.10, mat, segs=4)
    _bump(m, place, 0.0, 0.0, h * 0.62, h * 0.15, h * 0.17, h * 0.18, mat, segs=4)
    for t in (-1, 1):
        _bump(m, place, t * h * 0.19, 0.0, h * 0.60, h * 0.05, h * 0.11, h * 0.17, mat, segs=3)
    _bump(m, place, 0.0, h * 0.02, h * 0.81, h * 0.085, h * 0.16, h * 0.09, mat, segs=5)
    _bump(m, place, 0.0, 0.0, h * 0.93, h * 0.06, h * 0.12, h * 0.08, mat, segs=4)


def figure(m, place, h, mat, seated=False, prominent=False, slim=False):
    """A stucco or stone figure; uses sculpted meshes when prominent."""
    if slim and "deity_slim" in figures.NAMES:
        figures.add(m, "deity_slim", place, h, mat, detail="far")
        return
    name = "stucco_seated" if seated else "stucco_standing"
    if name in figures.NAMES:
        detail = "far" if name in figures.FAR else "near"
        tris = len((figures.FAR if detail == "far" else figures.MESHES)[name][1])
        if prominent or tris <= 200:
            figures.add(m, name, place, h, mat, detail=detail)
            return
    elif prominent and not seated:
        figures.add(m, "deity_slim", place, h, mat, detail="far")
        return
    if seated:
        _seated_figure(m, place, h, mat)
    else:
        standing(m, place, h, mat)


# --------------------------------------------------------------------------- Chola arches and little shrines

def chola_arch(m, place, w, h, d, mat, style="med", hollow_mat=None):
    """Crisp Chola horseshoe arch (mahanasika / kudu) with recessed dark hollow, scalloped rim and kirtimukha apex.

    Covers u in [-w/2, w/2], v in [0, d] (back buried at 0), z in [0, h].
    style: 'hero' (central spine & tier-1 pavilions), 'med' (gabled shrines), 'small' (cornice & dome kudus).
    """
    k = 14 if style == "hero" else (8 if style == "med" else 6)
    hw = w * 0.50
    cz = h * 0.34
    rx_out, rz_out = hw * 0.90, h * 0.50
    rx_in, rz_in = hw * (0.42 if style != "small" else 0.36), h * (0.29 if style != "small" else 0.23)
    dark = hollow_mat or (SHADE if mat == STUCCO else "granite-dark")

    def arc(rx, rz, a0=206.0, a1=-26.0, scallop=0.0):
        pts = []
        for i in range(k + 1):
            t = i / k
            a = math.radians(a0 + (a1 - a0) * t)
            ca, sa = math.cos(a), math.sin(a)
            ca_s = math.copysign(abs(ca) ** 0.85, ca)
            sa_s = math.copysign(abs(sa) ** 0.90, sa)
            sc = 1.0 + scallop * (1.0 if i % 2 == 1 else -0.45) if (0 < i < k) else 1.0
            pts.append((rx * ca_s * sc, max(0.0, cz + rz * sa_s * sc)))
        return pts

    outer = arc(rx_out, rz_out, scallop=(0.065 if style == "hero" else 0.04))
    mid = arc(rx_in * 1.24, rz_in * 1.24)
    inner = arc(rx_in, rz_in)
    v_rim = d * 0.84
    v_mid = d * 1.00
    v_hol = d * 0.28

    for i in range(k):
        oa, ob = outer[i], outer[i + 1]
        ma, mb = mid[i], mid[i + 1]
        ia, ib = inner[i], inner[i + 1]
        m.poly([place(oa[0], 0.0, oa[1]), place(oa[0], v_rim, oa[1]),
                place(ob[0], v_rim, ob[1]), place(ob[0], 0.0, ob[1])], mat)
        m.poly([place(oa[0], v_rim, oa[1]), place(ma[0], v_mid, ma[1]),
                place(mb[0], v_mid, mb[1]), place(ob[0], v_rim, ob[1])], mat)
        m.poly([place(ma[0], v_mid, ma[1]), place(ia[0], v_rim, ia[1]),
                place(ib[0], v_rim, ib[1]), place(mb[0], v_mid, mb[1])], mat)
        m.poly([place(ia[0], v_rim, ia[1]), place(ia[0], v_hol, ia[1]),
                place(ib[0], v_hol, ib[1]), place(ib[0], v_rim, ib[1])], dark)

    m.poly([place(u, v_hol, z) for u, z in inner][::-1], dark)
    m.poly([place(outer[0][0], 0.0, outer[0][1]), place(outer[-1][0], 0.0, outer[-1][1]),
            place(outer[-1][0], v_rim, outer[-1][1]), place(outer[0][0], v_rim, outer[0][1])], mat)

    top_z = cz + rz_out
    if style == "hero":
        # 11 crisp sculpted flame-scroll petals fanning around the broad arch flange
        nb = 11
        for i in range(nb):
            a = math.radians(192.0 - 204.0 * i / (nb - 1))
            ca, sa = math.cos(a), math.sin(a)
            ca_s = math.copysign(abs(ca) ** 0.85, ca)
            sa_s = math.copysign(abs(sa) ** 0.90, sa)
            bu = (rx_out * 0.72 + rx_in * 0.36) * ca_s
            bz = max(0.06 * h, cz + (rz_out * 0.72 + rz_in * 0.36) * sa_s)
            _bump(m, place, bu, v_rim * 0.96, bz, w * 0.068, d * 0.30, h * 0.068, mat, segs=5)
        for s in (-1, 1):
            _bump(m, place, s * rx_out * 0.92, v_rim * 0.80, h * 0.14, w * 0.095, d * 0.36, h * 0.11, mat, segs=5)
        # bold kirtimukha lion-mask crown with twin eyes, brows, and pointed finial
        _bump(m, place, 0.0, v_rim * 0.80, top_z + h * 0.05, w * 0.21, d * 0.44, h * 0.12, mat, segs=6)
        for s in (-1, 1):
            _bump(m, place, s * w * 0.095, v_rim * 1.00, top_z + h * 0.07, w * 0.062, d * 0.34, h * 0.065, mat, segs=5)
            _bump(m, place, s * w * 0.19, v_rim * 0.76, top_z + h * 0.03, w * 0.055, d * 0.26, h * 0.055, mat, segs=4)
        _bump(m, place, 0.0, v_rim * 0.68, top_z + h * 0.15, w * 0.085, d * 0.30, h * 0.075, mat, segs=5)
    elif style == "med":
        _bump(m, place, 0.0, v_rim * 0.78, top_z + h * 0.05, w * 0.17, d * 0.36, h * 0.11, mat, segs=5)
        for s in (-1, 1):
            _bump(m, place, s * rx_out * 0.88, v_rim * 0.75, h * 0.13, w * 0.08, d * 0.28, h * 0.09, mat, segs=4)
    else:
        _bump(m, place, 0.0, v_rim * 0.72, top_z + h * 0.04, w * 0.14, d * 0.30, h * 0.10, mat, segs=4)


def gabled_shrine(m, place, w, d, h, mat, hero=False):
    """A pillared miniature shrine (panjara) under a curved eave and Chola horseshoe gable."""
    lbox(m, place, -w * 0.50, w * 0.50, -0.04, d, -0.02, h * 0.09, mat)
    lbox(m, place, -w * 0.32, w * 0.32, -0.04, d * 0.42, h * 0.09, h * 0.42, SHADE)
    for s in (-1, 1):
        lbox(m, place, s * w * 0.38 - 0.07, s * w * 0.38 + 0.07, -0.04, d * 0.88, h * 0.09, h * 0.42, mat)
    # curved overhanging kapota eave
    lbox(m, place, -w * 0.58, w * 0.58, -0.04, d * 1.14, h * 0.42, h * 0.51, mat)
    chola_arch(m, lambda u, v, z: place(u, v, z + h * 0.50), w * 1.08, h * 0.54, d * 0.95, mat,
               style="hero" if hero else "med")


def barrel_shrine(m, place, w, d, h, mat):
    """An oblong shrine (sala) seen side-on, under an eave and wagon roof with clear pot finials."""
    hw = w * 0.5
    lbox(m, place, -hw, hw, -0.04, d, -0.02, h * 0.09, mat)
    lbox(m, place, -hw * 0.86, hw * 0.86, -0.04, d * 0.42, h * 0.09, h * 0.42, SHADE)
    for t in (-0.84, -0.30, 0.30, 0.84):
        lbox(m, place, t * hw - 0.055, t * hw + 0.055, -0.04, d * 0.88, h * 0.09, h * 0.42, mat)
    lbox(m, place, -hw * 1.08, hw * 1.08, -0.04, d * 1.16, h * 0.42, h * 0.51, mat)
    prof = [(d * 0.96, 0.51), (d * 1.04, 0.62), (d * 0.84, 0.74), (d * 0.50, 0.81), (d * 0.12, 0.75), (-0.04, 0.60), (-0.04, 0.51)]
    ends = [[place(t * hw, v, z * h - 0.005) for v, z in prof] for t in (-0.95, 0.95)]
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        m.poly([ends[0][i], ends[0][j], ends[1][j], ends[1][i]][::-1], mat)
    m.poly(ends[0], mat)
    m.poly(ends[1][::-1], mat)
    chola_arch(m, lambda u, v, z: place(u, v + d * 0.72, z + h * 0.51), min(w * 0.50, h * 0.46), h * 0.38, d * 0.42, mat, style="small")
    for t in (-0.56, 0.0, 0.56):
        x, y, z = place(t * hw, d * 0.50, h * 0.80)
        m.revolve(x, y, [(z, 0.065), (z + h * 0.07, 0.105), (z + h * 0.13, 0.05), (z + h * 0.21, 0.012)], FINIAL, n=6)


def cornice(m, x0, x1, y0, y1, z0, z1, over, mat, scales=True, beads=True):
    """A deep curved eave round the box x0..x1, y0..y1, with its scale tiles and a beaded lip."""
    h = z1 - z0
    prof = [(0.0, 0.0), (0.74, 0.08), (1.0, 0.24), (0.94, 0.50), (0.72, 0.76), (0.38, 0.93), (0.05, 1.0)]

    def ring(f, t):
        o = f * over
        return [(x0 - o, y0 - o), (x1 + o, y0 - o), (x1 + o, y1 + o), (x0 - o, y1 + o)]

    m.cap(ring(*prof[0]), z0, mat, up=False)
    for a, b in zip(prof, prof[1:]):
        m.loft(ring(*a), z0 + a[1] * h, ring(*b), z0 + b[1] * h, mat)
    m.cap(ring(*prof[-1]), z1, mat)

    def at(t):
        for (fa, ta), (fb, tb) in zip(prof, prof[1:]):
            if t <= tb:
                return (fa + (fb - fa) * (t - ta) / (tb - ta)) * over
        return 0.0

    for (ax, ay), (dx, dy), (nx, ny), length in (((x0, y0), (1, 0), (0, -1), x1 - x0), ((x1, y0), (0, 1), (1, 0), y1 - y0),
                                                ((x1, y1), (-1, 0), (0, 1), x1 - x0), ((x0, y1), (0, -1), (-1, 0), y1 - y0)):
        def pt(u, t, lift):
            o = at(t) + lift
            return (ax + dx * u + nx * o, ay + dy * u + ny * o, z0 + t * h)

        def stud(u, t, du, dt, lift):
            q = [pt(u - du, t, -0.01), pt(u, t - dt, -0.01), pt(u + du, t, -0.01), pt(u, t + dt, -0.01)]
            tip = pt(u, t, lift)
            for i in range(4):
                m.poly([q[i], q[(i + 1) % 4], tip], mat)

        if scales:
            n = max(1, int(length / 0.36))
            for row, t in enumerate((0.40, 0.58, 0.76)):
                for i in range(n - (row % 2)):
                    stud((i + 0.5 + 0.5 * (row % 2)) * length / n, t, 0.15, 0.11, 0.055)
        if beads:
            n = max(1, int(length / 0.45))
            for i in range(n):
                stud((i + 0.5) * length / n, 0.20, 0.07, 0.09, 0.09)

    # Diagonal 45-degree rounded leaf corner drops (properly oriented outward along (sx, sy))
    s2 = 0.70710678
    for sx, x in ((-1, x0), (1, x1)):
        for sy, y in ((-1, y0), (1, y1)):
            cx_k, cy_k = x + sx * over * 0.72, y + sy * over * 0.72
            # u tangent, v diagonal outward (sx*s2, sy*s2); u x z = v -> u = (-sy*s2, sx*s2)
            def diag(u, v, w, cx_=cx_k, cy_=cy_k, sx_=sx, sy_=sy):
                return (cx_ + (-sy_ * u + sx_ * v) * s2, cy_ + (sx_ * u + sy_ * v) * s2, w)
            _bump(m, diag, 0.0, 0.0, z0 + h * 0.38, over * 0.36, over * 0.34, h * 0.36, mat, segs=6)


def corner_tower(m, x, y, z0, w, h, sx, sy):
    """An almost free-standing square domed Chola corner shrine (kuta) with crisp pilasters, curved dome & pot finial."""
    st = STUCCO
    r = w / 2
    # moulded plinth
    m.box(x - r * 1.06, x + r * 1.06, y - r * 1.06, y + r * 1.06, z0 - 0.04, z0 + h * 0.09, st)
    # recessed shaded cell wall surrounded by 4 bold corner pilasters + mid-wall frame
    m.box(x - r * 0.62, x + r * 0.62, y - r * 0.62, y + r * 0.62, z0 + h * 0.09, z0 + h * 0.42, SHADE)
    for a in (-1, 1):
        for b in (-1, 1):
            px, py = x + a * r * 0.66, y + b * r * 0.66
            m.box(px - r * 0.16, px + r * 0.16, py - r * 0.16, py + r * 0.16, z0 + h * 0.09, z0 + h * 0.42, st)
    # small projecting sill + lintel on the two outward faces, framing a niche figure
    for is_x in (True, False):
        if is_x:
            pl = lambda u, v, z: (x + sx * (r * 0.62 + v), y + sx * u, z0 + h * 0.12 + z)
        else:
            pl = lambda u, v, z: (x - sy * u, y + sy * (r * 0.62 + v), z0 + h * 0.12 + z)
        lbox(m, pl, -r * 0.36, r * 0.36, -0.02, r * 0.16, -0.02, h * 0.03, st)
        lbox(m, pl, -r * 0.36, r * 0.36, -0.02, r * 0.18, h * 0.26, h * 0.30, st)
        _seated_figure(m, lambda u, v, z, p=pl: p(u, v + 0.02, z + 0.02), h * 0.22, st)

    # deep curved kapota eave + recessed griva neck
    _mini_kapota_rect(m, x, y, z0 + h * 0.41, z0 + h * 0.52, r * 0.86, r * 0.86, r * 0.36, st)
    m.box(x - r * 0.56, x + r * 0.56, y - r * 0.56, y + r * 0.56, z0 + h * 0.51, z0 + h * 0.59, SHADE)

    # bulbous octagonal-ribbed Chola kuta dome (shikhara)
    prof = [(0.56, 0.58), (0.98, 0.63), (1.02, 0.69), (0.86, 0.76), (0.58, 0.81), (0.26, 0.845)]
    rings = [(circle(x, y, r * a * 1.06, 8, math.pi / 8), z0 + h * t) for a, t in prof]
    m.cap(rings[0][0], rings[0][1], st, up=False)
    for (ra, za), (rb, zb) in zip(rings, rings[1:]):
        m.loft(ra, za, rb, zb, st)
    m.cap(rings[-1][0], rings[-1][1], st)

    # distinct standing pot finial (stupi) crowning the corner dome
    m.revolve(x, y, [
        (z0 + h * 0.835, r * 0.22),
        (z0 + h * 0.865, r * 0.14),
        (z0 + h * 0.905, r * 0.26),
        (z0 + h * 0.945, r * 0.12),
        (z0 + h * 1.00, 0.015),
    ], FINIAL, n=8)

    # crisp Chola kudus on the two outward faces of the dome
    for side in (0 if sx > 0 else 2, 1 if sy > 0 else 3):
        if side % 2 == 0:
            place = lambda u, v, z, s=sx: (x + s * (r * 0.82 + v), y + s * u, z)
        else:
            place = lambda u, v, z, s=sy: (x - s * u, y + s * (r * 0.82 + v), z)
        chola_arch(m, lambda u, v, z, p=place: p(u, v, z + z0 + h * 0.54), w * 0.68, h * 0.30, r * 0.30, st, style="small")


def relief_scene(m, place, u0, u1, z0, z1, rng):
    """A story panel at eye height: two registers, each a little scene of two or three carved figures."""
    st = STONE
    for a, b, c, d in ((u0, u1, z0 - 0.07, z0), (u0, u1, z1, z1 + 0.07),
                       (u0 - 0.07, u0, z0 - 0.07, z1 + 0.07), (u1, u1 + 0.07, z0 - 0.07, z1 + 0.07)):
        lbox(m, place, a, b, -0.03, 0.16, c, d, st)
    rh = (z1 - z0) / 2
    for r in range(2):
        zb = z0 + r * rh
        lbox(m, place, u0 + 0.02, u1 - 0.02, -0.03, 0.13, zb + 0.005, zb + 0.06, st)
        n = 3 if u1 - u0 > 1.25 else 2
        step = (u1 - u0) / n
        for i in range(n):
            u = u0 + (i + 0.5) * step
            seated = i == (r % n)
            h = (rh - 0.09) * (0.80 if seated else 0.98)
            name = "stucco_seated" if seated else "stucco_standing"
            if name in figures.NAMES:
                k = min(1.0, step * 0.98 / (figures.WIDTH[name] * h))
                figures.add(m, name, lambda a, b, c, u=u: place(u + a, b - 0.01, zb + 0.06 + c), h * k, st)
            else:
                figure(m, lambda a, b, c, u=u: place(u + a, b, zb + 0.06 + c), h, st, seated=seated)


# --------------------------------------------------------------------------- stucco storeys

def storey(m, cx, z0, th, hx, hy, rng, low):
    """One storey: a recessed shaded core ringed by free-standing miniature shrines (hara) with deep shadow gaps."""
    st = STUCCO
    # recessed inner core wall (leaves an alindam shadow gap behind the outer ring of shrines!)
    inset_c = 0.62 if low else 0.48
    cx_h = max(1.2, hx - inset_c)
    cy_h = max(1.8, hy - inset_c)
    m.box(cx - cx_h, cx + cx_h, -cy_h, cy_h, z0 - 0.04, z0 + th, SHADE)
    # terrace deck & upper cornice
    m.box(cx - hx - 0.22, cx + hx + 0.22, -hy - 0.22, hy + 0.22, z0 - 0.04, z0 + 0.16, st)
    cornice(m, cx - cx_h, cx + cx_h, -cy_h, cy_h, z0 + th - 0.28, z0 + th + 0.03, 0.38, st, scales=False, beads=low)
    # low recessed cloister rail (harantara) connecting the perimeter shrines with deep upper shadow gaps
    m.box(cx - hx + 0.08, cx + hx - 0.08, -hy + 0.08, hy - 0.08, z0 + 0.14, z0 + th * 0.42, SHADE)

    # almost free-standing corner shrines (kutas) pushed out onto the terrace corners with clear shadow gaps
    kw = min(2.45, th * 0.78) if low else min(1.85, th * 0.66)
    k_off = 0.42 if low else 0.24
    for sx in (-1, 1):
        for sy in (-1, 1):
            corner_tower(m, cx + sx * (hx + k_off), sy * (hy + k_off), z0, kw,
                         th * (1.42 if low else 1.24), sx, sy)

    d = 0.62
    bay = min(2.15, th * 0.56 + 0.30)    # half width of the central bhadra bay
    k_gap = 0.52 if low else 0.34        # explicit shadow gap between corner kuta and next shrine
    for side in (0, 2):
        busy = low or side == 0
        outer_start = bay + 0.25
        outer_end = hy + k_off - kw * 0.5 - k_gap
        run = max(0.8, outer_end - outer_start)
        n = max(1, int(round(run / (th * 0.64))))
        for s in (-1, 1):
            step = run / n
            for i in range(n):
                u = s * (outer_start + (i + 0.5) * step)
                # leave shadow gaps between shrines (shrine width = 62% of step)
                place = face(cx, side, u, hx - 0.10, z0)
                if i % 2 == 0 and busy:
                    (shrine_sala(m, place, step * 0.64, d, th * rng.uniform(0.92, 1.00), st, "simple") if low and side == 0
                     else barrel_shrine(m, place, step * 0.64, d, th * rng.uniform(0.92, 1.00), st))
                else:
                    gabled_shrine(m, place, step * 0.58, d, th * rng.uniform(0.92, 1.02), st)
                if busy:
                    figure(m, face(cx, side, u, hx + d - 0.04, z0 + 0.06), th * 0.30, st, seated=True)
                if i < n - 1:
                    figure(m, face(cx, side, u + s * step * 0.50, hx + 0.06, z0 + 0.12), th * rng.uniform(0.44, 0.52), st,
                           prominent=(side == 0 and low))

        # two bold flanking panjara pavilions standing proud halfway between centre & corner (photo signature!)
        if run > 1.8:
            for s in (-1, 1):
                u = s * (outer_start + run * 0.52)
                w_pav = min(2.55, th * 0.82) if low else min(2.20, th * 0.68)
                gabled_shrine(m, face(cx, side, u, hx + 0.16, z0), w_pav, d + 0.26, th * 1.14, st, hero=low)
                figure(m, face(cx, side, u, hx + d + 0.38, z0 + 0.08), th * 0.40, st, seated=True, prominent=(side == 0))

        # central bhadra bay: projecting frame, dark mullioned window, curved eave, crisp hero horseshoe arch
        v_ctr = hx + 0.22
        place = face(cx, side, 0.0, v_ctr)
        w, h = min(0.58, th * 0.18), th * 0.50
        # projecting bay backing & jambs
        lbox(m, place, -w - 0.48, w + 0.48, -0.45, 0.02, z0, z0 + h + 0.20, SHADE)
        lbox(m, place, -w, w, -0.02, 0.06, z0 + 0.12, z0 + h, VOID)
        # recessed wooden window mullion cross (visible in raj-low.jpg)
        lbox(m, place, -0.035, 0.035, 0.05, 0.11, z0 + 0.12, z0 + h, "gate-wood")
        lbox(m, place, -w, w, 0.05, 0.11, z0 + 0.12 + (h - 0.12) * 0.48, z0 + 0.12 + (h - 0.12) * 0.55, "gate-wood")
        for s in (-1, 1):
            a, b = sorted((s * w, s * (w + 0.24)))
            lbox(m, place, a, b, -0.05, 0.36, z0 + 0.08, z0 + h, st)
            figure(m, face(cx, side, s * (w + 0.62), v_ctr + 0.04, z0 + 0.10), th * 0.58, st, prominent=True)
        # crisp lintel + overhanging kapota eave over the central opening
        lbox(m, place, -w - 0.52, w + 0.52, -0.08, 0.56, z0 + h - 0.02, z0 + h + 0.16, st)
        # crisp horseshoe arch panel up the centre line (sized so upper window stays clear!)
        arch_w = min(2.90, th * 0.96)
        arch_h = th * 0.72
        chola_arch(m, face(cx, side, 0.0, v_ctr + 0.02, z0 + h + 0.15), arch_w, arch_h, 0.58, st, style="hero")
        figure(m, face(cx, side, 0.0, v_ctr + 0.26, z0 + h + 0.26), arch_h * 0.36, st, seated=True, prominent=(side == 0))
        for s in (-1, 1):
            figure(m, face(cx, side, s * (bay - 0.15), hx + 0.08, z0 + 0.10), th * 0.48, st)

    # north and south short faces (with shadow gaps between corner kutas and side shrines)
    for side in (1, 3):
        place = face(cx, side, 0.0, hy - 0.10, z0)
        barrel_shrine(m, place, min(2.4, hx * 0.72), d, th * 0.96, st)
        lbox(m, place, -0.28, 0.28, -0.04, d * 0.58, th * 0.10, th * 0.38, VOID)
        chola_arch(m, face(cx, side, 0.0, hy + d * 0.52, z0 + th * 0.50), min(1.85, hx * 0.62), th * 0.56, 0.36, st, style="med")
        side_run = max(0.4, hx + k_off - kw * 0.5 - k_gap - 1.1)
        if side_run > 0.6:
            for s in (-1, 1):
                u = s * (1.15 + side_run * 0.48)
                gabled_shrine(m, face(cx, side, u, hy - 0.10, z0), min(1.05, side_run * 0.72), 0.45, th * 0.88, st)
                if low:
                    figure(m, face(cx, side, u, hy + 0.36, z0 + 0.06), th * 0.32, st, seated=True)


def barrel_roof(m, col, cx, z0, rx, top_y, rise, height, finials):
    """Wagon-vault crown (sala) with flared horned end-crests rising above the ridge and tall free-standing pot finials."""
    st = STUCCO

    def section(k, r, rz):
        # tighter Chola sala-vault profile: eaves flare gently at bottom, then curve cleanly inward to a high ridge
        pts = []
        for i in range(k + 1):
            t = i / k
            a = math.radians(196.0 - 212.0 * t)
            ca, sa = math.cos(a), math.sin(a)
            # slightly pointed/taut arch near the crown so the front brow does not hide the ridge finials from below
            x = r * math.copysign(abs(ca) ** 0.92, ca)
            z = (sa + math.sin(math.radians(16.0))) * rz / (1.0 + math.sin(math.radians(16.0)))
            pts.append((x, z))
        return pts

    prof = section(16, rx, rise)
    for (ax, az), (bx, bz) in zip(prof, prof[1:]):
        m.poly([(cx + ax, -top_y, z0 + az), (cx + bx, -top_y, z0 + bz),
                (cx + bx, top_y, z0 + bz), (cx + ax, top_y, z0 + az)], st)
    for s in (-1, 1):
        pts = [(cx + x, s * top_y, z0 + z) for x, z in prof]
        m.poly(pts[::-1] if s < 0 else pts, SHADE)
    m.poly([(cx + x, y, z0 + z) for x, z, y in (
        (prof[0][0], prof[0][1], -top_y), (prof[0][0], prof[0][1], top_y),
        (prof[-1][0], prof[-1][1], top_y), (prof[-1][0], prof[-1][1], -top_y))], st)
    col.box(cx - rx, cx + rx, -top_y, top_y, z0, z0 + rise, st)

    # horizontal string-course mouldings + scaled diamond tiles along the vault flanks
    for i in (3, 5, 11, 13):
        x, z = prof[i]
        m.box(cx + x - 0.08, cx + x + 0.08, -top_y + 0.04, top_y - 0.04, z0 + z - 0.04, z0 + z + 0.08, st)
    n_ribs = max(6, int(top_y * 2 / 0.62))
    for j in range(1, n_ribs):
        y = -top_y + j * 2 * top_y / n_ribs
        for a, b in zip(prof[1:7], prof[2:8]):
            for sx in (1, -1):
                p = [(cx + sx * a[0] * 1.02, y - 0.055, z0 + a[1] + 0.015),
                     (cx + sx * b[0] * 1.02, y - 0.055, z0 + b[1] + 0.015),
                     (cx + sx * b[0] * 1.02, y + 0.055, z0 + b[1] + 0.015),
                     (cx + sx * a[0] * 1.02, y + 0.055, z0 + a[1] + 0.015)]
                m.poly(p if sx > 0 else p[::-1], st)

    # moulded ridge beam carrying the finials cleanly above the vault curve
    ridge = z0 + rise
    m.box(cx - 0.34, cx + 0.34, -top_y - 0.05, top_y + 0.05, ridge - 0.14, ridge + 0.14, st)

    # --- ROOF-END CRESTS: grand solid flared horned horseshoe arches (mahanasikas) rising boldly ABOVE the ridge ---
    finial_h = max(0.95, height - (ridge + 0.12))
    crest_h = height - z0 - 0.38                  # relative to z0: the crest's top spike ends level with `height`
    for s in (-1, 1):
        side = 1 if s > 0 else 3
        pl = face(cx, side, 0.0, top_y, z0)       # u along end face, +v outward along +-Y, z up from z0
        k_g = 14
        o_f, o_b, i_f, i_b = [], [], [], []
        for i in range(k_g + 1):
            t = i / k_g
            a = math.radians(202.0 - 224.0 * t)
            ca, sa = math.cos(a), math.sin(a)
            ca_s = math.copysign(abs(ca) ** 0.86, ca)
            # height fraction 0 at springing -> 1 at peak above ridge
            hf = max(0.0, (sa + 0.38) / 1.38)
            # broad swept horn flare curving smoothly outward along +v as it rises above the ridge
            vf = 0.16 + 0.52 * (hf ** 1.35)
            vb = -0.22 + 0.34 * (hf ** 1.35)      # solidly rooted into the barrel vault below, thick crest above
            sc = 1.0 + 0.045 * (1.0 if i % 2 == 1 else -0.45) if (0 < i < k_g) else 1.0
            u_o = rx * 1.16 * ca_s * sc
            z_o = -0.06 + (crest_h + 0.06) * (hf ** 0.92)
            # inner arch frames a deep dark vaulted gable niche below the ridge
            u_i = rx * 0.56 * ca_s
            z_i = 0.12 + (rise * 0.94 - 0.12) * (hf ** 0.92)
            o_f.append(pl(u_o, vf, z_o))
            o_b.append(pl(u_o * 0.96, vb, z_o - 0.02))
            i_f.append(pl(u_i, vf * 0.72, z_i))
            i_b.append(pl(u_i, 0.03, z_i))

        # Closed, watertight swept gable arch (every face verified outward in pl's u x z = +v frame!)
        for i in range(k_g):
            # 1. Front face (+v): seen from side/oblique (kera-front-2, ye001)
            m.poly([o_f[i], i_f[i], i_f[i + 1], o_f[i + 1]], st)
            # 2. Back face (-v): seen across the ridge from opposite slant/roof views
            m.poly([o_b[i], o_b[i + 1], i_b[i + 1], i_b[i]], st)
            # 3. Outer scalloped swept edge: creates the bold flared prow silhouette seen from front!
            m.poly([o_b[i], o_f[i], o_f[i + 1], o_b[i + 1]], st)
            # 4. Inner soffit reveal into the dark shaded gable niche
            m.poly([i_f[i], i_b[i], i_b[i + 1], i_f[i + 1]], SHADE)

        # Close the bottom ends of the horseshoe arch cleanly
        for idx, flip in ((0, False), (k_g, True)):
            q = [o_b[idx], i_b[idx], i_f[idx], o_f[idx]]
            m.poly(q[::-1] if flip else q, st)

        # Shaded recessed gable niche back + seated deity inside (CCW in u,z -> faces +v)
        m.poly(i_b[::-1], SHADE)
        figure(m, face(cx, side, 0.0, top_y + 0.08, z0 + rise * 0.18), rise * 0.44, st, seated=True)

        # Attached scalloped flame-scroll ribs & raised inner collar hugging the flared gable face
        for i in range(1, k_g):
            a = math.radians(202.0 - 224.0 * i / k_g)
            ca, sa = math.cos(a), math.sin(a)
            ca_s = math.copysign(abs(ca) ** 0.86, ca)
            hf = max(0.0, (sa + 0.38) / 1.38)
            vf = 0.16 + 0.52 * (hf ** 1.35)
            # outer flame-petal beads standing proud on the flared face (catches raking light!)
            u_m = rx * 0.92 * ca_s
            z_m = 0.04 + (crest_h * 0.88) * (hf ** 0.92)
            _bump(m, pl, u_m, vf - 0.02, z_m, 0.24, 0.28, 0.22, st, segs=5)
            # raised inner horseshoe rim beads framing the dark vaulted gable niche
            if 1 <= i <= k_g - 1 and i % 2 == 1:
                u_ir = rx * 0.65 * ca_s
                z_ir = 0.14 + (rise * 1.00 - 0.14) * (hf ** 0.92)
                _bump(m, pl, u_ir, vf * 0.86, z_ir, 0.16, 0.22, 0.16, st, segs=5)

        # Bold sculpted kirtimukha lion-mask / horned crest crowning the flared gable apex!
        v_top = 0.16 + 0.52
        _bump(m, pl, 0.0, v_top - 0.10, crest_h - 0.10, rx * 0.36, 0.42, 0.36, st, segs=6)
        for sx in (-1, 1):
            # twin protruding lion eyes + flanking curled horn scrolls
            _bump(m, pl, sx * rx * 0.15, v_top + 0.04, crest_h - 0.06, 0.14, 0.26, 0.14, st, segs=5)
            _bump(m, pl, sx * rx * 0.34, v_top - 0.10, crest_h - 0.16, 0.22, 0.32, 0.24, st, segs=5)
            # twin swept horn tips rising cleanly at the crown corners
            m.revolve(cx + sx * rx * 0.26, s * (top_y + v_top - 0.14), [
                (z0 + crest_h - 0.14, 0.20),
                (z0 + crest_h + 0.08, 0.16),
                (z0 + crest_h + 0.28, 0.03),
            ], st, n=6)
        m.revolve(cx, s * (top_y + v_top - 0.18), [
            (z0 + crest_h - 0.20, 0.34),
            (z0 + crest_h + 0.02, 0.40),
            (z0 + crest_h + 0.20, 0.22),
            (z0 + crest_h + 0.38, 0.03),
        ], st, n=8)

    # central hero horseshoe arch (mahanasika) + twin crisp dormers on both long faces of the barrel vault
    for side in (0, 2):
        w_arch = min(2.75, top_y * 0.50)
        arch_h = rise + 0.52
        chola_arch(m, face(cx, side, 0.0, rx * 0.80, z0 - 0.08), w_arch, arch_h, rx * 0.42, st, style="hero")
        figure(m, face(cx, side, 0.0, rx * 0.96, z0 + 0.26), rise * 0.38, st, seated=True, prominent=True)
        for s in (-1, 1):
            chola_arch(m, face(cx, side, s * top_y * 0.56, rx * 0.90, z0 + rise * 0.16), 1.05, 0.92, 0.36, st, style="small")

    # --- FREE-STANDING RIDGE POT FINIALS (KALASAS): 5 on Rajarajan, 7 on Keralantakan ---
    # Clear moulded pedestal + full round pot + tapered neck + pointed bud in warm stucco, rising to exact `height`!
    base = ridge + 0.12
    h = height - base
    r = min(0.42, h * 0.30)
    span_y = top_y * 0.72
    for i in range(finials):
        y = (-1.0 + 2.0 * i / (finials - 1)) * span_y
        # square lotus pedestal block on the ridge
        m.box(cx - r * 0.78, cx + r * 0.78, y - r * 0.78, y + r * 0.78, base - 0.06, base + h * 0.12, st)
        # crisp revolved kalasa pot standing completely free against the sky
        m.revolve(cx, y, [
            (base + h * 0.10, r * 0.68),
            (base + h * 0.18, r * 0.42),
            (base + h * 0.30, r * 0.96),
            (base + h * 0.44, r * 1.00),
            (base + h * 0.56, r * 0.78),
            (base + h * 0.64, r * 0.34),
            (base + h * 0.72, r * 0.52),
            (base + h * 0.82, r * 0.26),
            (base + h * 0.92, r * 0.12),
            (height, 0.015),
        ], FINIAL, n=10)


# --------------------------------------------------------------------------- stone base

def pilaster(m, place, u, z0, z1):
    """Shaft on a block with a pot and spreading capital, standing 0.3 m proud of the wall."""
    st = STONE
    lbox(m, place, u - 0.29, u + 0.29, -0.05, 0.36, z0, z0 + 0.45, st)
    lbox(m, place, u - 0.21, u + 0.21, -0.05, 0.28, z0 + 0.45, z1 - 0.75, st)
    lbox(m, place, u - 0.28, u + 0.28, -0.05, 0.35, z1 - 0.75, z1 - 0.55, st)
    lbox(m, place, u - 0.18, u + 0.18, -0.05, 0.25, z1 - 0.55, z1 - 0.36, st)
    lbox(m, place, u - 0.33, u + 0.33, -0.05, 0.40, z1 - 0.36, z1 - 0.2, st)
    lbox(m, place, u - 0.48, u + 0.48, -0.05, 0.34, z1 - 0.2, z1 + 0.02, st)


def niche(m, place, u, z0, h, w, sculpted=True, slim=False):
    """A framed stone niche with a sculpted standing deity under a crisp Chola arch."""
    st = STONE
    lbox(m, place, u - w / 2, u + w / 2, -0.03, 0.04, z0, z0 + h, "granite-dark")
    for s in (-1, 1):
        a = u + s * (w / 2 + 0.08)
        lbox(m, place, a - 0.09, a + 0.09, -0.05, 0.30, z0, z0 + h, st)
    lbox(m, place, u - w / 2 - 0.3, u + w / 2 + 0.3, -0.05, 0.40, z0 - 0.2, z0 + 0.01, st)
    lbox(m, place, u - w / 2 - 0.3, u + w / 2 + 0.3, -0.05, 0.40, z0 + h - 0.01, z0 + h + 0.18, st)
    chola_arch(m, lambda a, b, c: place(u + a, b, z0 + h + 0.17 + c), w + 0.32, 0.68, 0.26, st, style="small")
    figure(m, lambda a, b, c: place(u + a, b + 0.03, z0 + c), h * 0.90, st, prominent=sculpted, slim=slim)


def relief_panel(m, place, u0, u1, z0, z1, rng):
    """A framed story panel: rows of tiny figures in low relief."""
    st = STONE
    for a, b, c, d in ((u0, u1, z0 - 0.07, z0), (u0, u1, z1, z1 + 0.07),
                       (u0 - 0.07, u0, z0 - 0.07, z1 + 0.07), (u1, u1 + 0.07, z0 - 0.07, z1 + 0.07)):
        lbox(m, place, a, b, -0.03, 0.09, c, d, st)
    rows = 3
    rh = (z1 - z0) / rows
    for r in range(rows):
        zb = z0 + r * rh
        lbox(m, place, u0 + 0.02, u1 - 0.02, -0.03, 0.06, zb + 0.005, zb + 0.045, st)
        u = u0 + 0.16
        while u < u1 - 0.14:
            h = rh * rng.uniform(0.62, 0.9)
            lean = rng.uniform(-0.05, 0.05)
            z = zb + 0.045

            def slab(pts, v):
                front = [place(a, v, c) for a, c in pts]
                back = [place(a, -0.01, c) for a, c in pts]
                m.poly(front, st)
                for i in range(len(pts)):
                    j = (i + 1) % len(pts)
                    m.poly([front[j], front[i], back[i], back[j]], st)

            slab([(u - 0.07, z), (u + 0.07, z), (u + 0.035 + lean, z + h * 0.45), (u - 0.035 + lean, z + h * 0.45)], 0.075)
            slab([(u - 0.03 + lean, z + h * 0.43), (u + 0.03 + lean, z + h * 0.43),
                  (u + 0.075 + lean, z + h * 0.72), (u - 0.075 + lean, z + h * 0.72)], 0.085)
            t = rng.choice((-1, 1))
            up = rng.uniform(0.42, 0.92)
            arm = [(u + t * 0.05 + lean, z + h * 0.66), (u + t * 0.13 + lean, z + h * up),
                   (u + t * 0.10 + lean, z + h * up + 0.045), (u + t * 0.045 + lean, z + h * 0.72)]
            slab(arm if t > 0 else arm[::-1], 0.06)
            _bump(m, place, u + lean, 0.0, z + h * 0.84, 0.05, 0.085, h * 0.13, st, segs=4)
            u += rng.uniform(0.29, 0.42)


def passage_fittings(m, col, x0, x1, pw, ph, side_w):
    """Side platforms with pillars, ceiling beams, and the inner arched doorway with wooden doors opened flat."""
    st, dk = STONE, "granite-dark"
    door_x = x1 - 4.6
    for a, b in ((x0 + 2.2, door_x - 0.7), (door_x + 1.1, x1 - 1.6)):
        n = max(2, int((b - a) / 2.2) + 1)
        for s in (-1, 1):
            ya, yb = sorted((s * (pw + 0.02), s * (pw + 0.52)))
            for i in range(n):
                x = a + 0.3 + i * (b - a - 0.6) / (n - 1)
                for mesh in (m, col):
                    mesh.box(x - 0.23, x + 0.23, ya, yb, 0.9, side_w[1], st)
                m.box(x - 0.34, x + 0.34, ya - 0.08, yb + 0.08, 0.95, 1.2, st)
                m.box(x - 0.36, x + 0.36, ya - 0.1, yb + 0.1, side_w[1] - 0.45, side_w[1] - 0.2, st)
            m.box(a, b, ya - 0.04, yb + 0.04, side_w[1] - 0.2, side_w[1] + 0.02, st)
    for x in [x0 + 1.6 + i * 2.1 for i in range(int((x1 - x0 - 2.0) / 2.1) + 1)]:
        m.box(x - 0.24, x + 0.24, -pw - 0.01, pw + 0.01, ph - 0.42, ph + 0.02, st)
        for sy in (-1, 1):
            ya, yb = sorted((sy * (pw - 0.45), sy * (pw + 0.01)))
            m.box(x - 0.2, x + 0.2, ya, yb, ph - 0.72, ph - 0.4, st)

    # arched doorway across the passage (clear walk width > 4.0 m)
    spring, crown, k = ph - 2.4, ph - 0.7, 16
    half = pw - 0.12
    for s in (-1, 1):
        ya, yb = sorted((s * half, s * (pw + 0.02)))
        for mesh in (m, col):
            mesh.box(door_x, door_x + 0.6, ya, yb, 0, spring, dk)
    for i in range(k):
        a, b = -(pw + 0.02) + i * 2 * (pw + 0.02) / k, -(pw + 0.02) + (i + 1) * 2 * (pw + 0.02) / k
        za = spring + (crown - spring) * math.sqrt(max(0.0, 1 - (a / half) ** 2))
        zb = spring + (crown - spring) * math.sqrt(max(0.0, 1 - (b / half) ** 2))
        lo = [(door_x, a, za), (door_x + 0.6, a, za), (door_x + 0.6, b, zb), (door_x, b, zb)]
        hi = [(x, y, ph - 0.3) for x, y, _ in lo]
        m.poly(lo[::-1], dk)
        for j in range(4):
            n = (j + 1) % 4
            m.poly([lo[j], lo[n], hi[n], hi[j]], dk)

    # iron grille filling the arch head (matches raj-main-inside.jpg: vertical bars + mid horizontal bar)
    for i in range(1, 14):
        y = -half + i * 2 * half / 14
        top = spring + (crown - spring) * math.sqrt(max(0.0, 1 - (y / half) ** 2))
        m.box(door_x + 0.27, door_x + 0.33, y - 0.02, y + 0.02, spring, top + 0.03, VOID)
    mid_z = spring + (crown - spring) * 0.48
    mid_y = half * math.sqrt(max(0.0, 1 - 0.48 ** 2))
    m.box(door_x + 0.26, door_x + 0.34, -mid_y, mid_y, mid_z - 0.035, mid_z + 0.035, VOID)
    m.box(door_x + 0.25, door_x + 0.35, -half - 0.02, half + 0.02, spring - 0.06, spring + 0.08, VOID)

    # heavy coffered wooden door leaves folded flat against the passage walls (clear of visitor!)
    for s in (-1, 1):
        ya, yb = sorted((s * (pw - 0.13), s * (pw - 0.02)))
        face_y = s * (pw - 0.13)
        fa, fb = sorted((face_y, face_y - s * 0.03))
        m.box(door_x - 2.05, door_x - 0.02, ya, yb, 0.02, spring - 0.08, "gate-wood")
        # vertical stiles & coffered cross-rails matching the gridded timber door in raj-main-inside.jpg
        for rx0, rx1 in ((door_x - 2.04, door_x - 1.90), (door_x - 1.40, door_x - 1.30),
                         (door_x - 0.76, door_x - 0.66), (door_x - 0.16, door_x - 0.03)):
            m.box(rx0, rx1, fa, fb, 0.04, spring - 0.10, "gate-wood")
        z = 0.45
        while z < spring - 0.35:
            m.box(door_x - 2.02, door_x - 0.04, fa, fb, z, z + 0.10, VOID if int(z * 2) % 2 == 0 else "gate-wood")
            z += 0.72


def stone_base(ctx, p, key, x0, x1, wy, by, base, pw, ph, guardian):
    """Plinth with panels, pilastered wall and the great curved cornice. `guardian` = (|y|, half, z0, z1) or None."""
    rng = random.Random(len(key))
    st = STONE
    cx = (x0 + x1) / 2
    inset = 0.85                         # the wall stands this far behind the plinth
    bx0, bx1 = x0 + inset, x1 - inset
    hx = (bx1 - bx0) / 2
    zp = base * 0.28                     # top of the plinth
    zc = base - 0.95                     # underside of the great cornice
    side_y, side_z = pw + 1.9, 4.3       # side bays of the passage
    zm = zp + 0.95                       # top of the mouldings above the relief ledge
    if guardian:
        gy, gw = guardian[0], guardian[1]
        bays = [(pw, gy - gw - 0.1), (gy + gw + 0.1, by - 1.7)]
    else:
        bays = [(pw, pw + 2.6), (by * 0.5, by * 0.8)]

    def proud(u):
        return 0.3 if any(a - 0.05 <= abs(u) <= b + 0.05 for a, b in bays) else 0.0

    s = Solid()
    s.add(x0 + 0.1, x1 - 0.1, -wy + 0.1, wy - 0.1, 0, 0.45, st)
    s.add(x0 + 0.34, x1 - 0.34, -wy + 0.34, wy - 0.34, 0.45, zp - 0.55, st)
    s.add(x0 + 0.2, x1 - 0.2, -wy + 0.2, wy - 0.2, zp - 0.72, zp - 0.12, st)
    # deep mouldings between the relief ledge and the wall
    s.add(bx0 - 0.55, bx1 + 0.55, -by - 0.55, by + 0.55, zp - 0.2, zp + 0.22, st)
    s.add(bx0 - 0.14, bx1 + 0.14, -by - 0.14, by + 0.14, zp + 0.22, zp + 0.75, st)
    s.add(bx0 - 0.42, bx1 + 0.42, -by - 0.42, by + 0.42, zp + 0.75, zm, st)
    s.add(bx0, bx1, -by, by, zm, base - 0.4, st)
    s.add(bx0 - 0.36, bx1 + 0.36, -by - 0.36, by + 0.36, zc - 0.4, zc - 0.12, st)
    s.add(bx0 - 0.16, bx1 + 0.16, -by - 0.16, by + 0.16, zc - 0.12, zc + 0.2, st)
    for a, b in bays:                    # projecting bays, the wall between them standing back
        for sy in (-1, 1):
            ya, yb = sorted((sy * a, sy * b))
            s.add(bx0 - 0.3, bx1 + 0.3, ya, yb, zm, zc - 0.4, st)
    # on Keralantakan north/south sides, add a central projecting bay too (matches kera-front-2.jpg)
    if not guardian:
        s.add(cx - 2.8, cx + 2.8, -by - 0.3, by + 0.3, zm, zc - 0.4, st)
    s.cut(x0 - 1, x1 + 1, -pw, pw, 0, ph)
    for a, b in ((x0 + 2.2, x1 - 6.0), (x1 - 3.4, x1 - 1.6)):
        for sy in (-1, 1):
            ya, yb = sorted((sy * pw, sy * side_y))
            s.cut(a, b, ya, yb, 0, side_z)
            s.add(a, b, ya, yb, 0, 0.95, "granite-dark")
    if guardian:
        gy, gw, g0, g1 = guardian
        for sy in (-1, 1):
            s.cut(bx1 - 0.7, bx1 + 1.0, sy * gy - gw, sy * gy + gw, g0, g1)
    if guardian:
        # Meet the 6.6 m courtyard enclosure wall (x = 178.33..179.83) and cloister (x = 173.33..178.33)
        # cleanly at |y| = wy with ZERO gap and without projecting blank slabs west into the courtyard!
        wall_x = ctx.D.v("enclosure.x_max")
        wall_t = ctx.D.v("enclosure.wall_thickness")
        court_x = ctx.D.v("courtyard.x_max")
        wall_h = ctx.D.v("enclosure.wall_total_height")
        roof_z = ctx.D.v("cloister.cornice_z")
        for sy in (-1, 1):
            ya, yb = sorted((sy * (by - 0.3), sy * (wy + 0.06)))
            # exact-thickness extension of the 6.6 m enclosure wall straight into the gate body
            s.add(wall_x - wall_t, wall_x, ya, yb, 0, wall_h - 0.3, "granite")
            # close the cloister end bay behind the courtyard edge (never sticking west past court_x!)
            s.add(court_x, wall_x - wall_t + 0.05, ya, yb, 0, roof_z + 0.48, st)
    p.solid(s)

    m = Mesh()
    door = pw + 0.55
    if guardian:                         # weathered coping & horizontal bands matching enclosure.py + dark recess backs
        wall_x = ctx.D.v("enclosure.x_max")
        wall_t = ctx.D.v("enclosure.wall_thickness")
        wall_h = ctx.D.v("enclosure.wall_total_height")
        for sy in (-1, 1):
            ya, yb = sorted((sy * (by - 0.3), sy * (wy + 0.02)))
            # exact match to enclosure.py rounded coping (6.2..6.6) and outer cornice/bands
            m.box(wall_x - wall_t - 0.11, wall_x + 0.11, ya, yb, wall_h - 0.32, wall_h - 0.09, "cloister-weathered")
            m.box(wall_x - wall_t + 0.14, wall_x - 0.14, ya, yb, wall_h - 0.09, wall_h - 0.01, "cloister-weathered")
            for z0_m, z1_m, pr in ((5.50, 5.95, 0.26), (4.55, 4.92, 0.18), (2.15, 2.45, 0.16)):
                m.box(wall_x - 0.02, wall_x + pr, ya, yb, z0_m, z1_m, "cloister-weathered" if z0_m > 5 else "granite-base")
            m.box(bx1 - 0.74, bx1 - 0.66, sy * gy - gw + 0.02, sy * gy + gw - 0.02, g0 + 0.02, g1 - 0.02, "granite-dark")

        # Rear (west/courtyard) projecting low shrine bays flanking Rajarajan's passage (matches entr.jpg!)
        for sy in (-1, 1):
            ya, yb = sorted((sy * (pw + 0.65), sy * (pw + 3.55)))
            ym = (ya + yb) / 2
            # stepped base plinth + body + overhanging kapota eave + corner pilasters + framed doorway
            m.box(x0 - 0.72, bx0 + 0.15, ya - 0.14, yb + 0.14, 0.0, 0.68, st)
            m.box(x0 - 0.56, bx0 + 0.15, ya, yb, 0.68, 3.85, st)
            _mini_kapota_rect(m, (x0 - 0.56 + bx0) / 2, ym, 3.82, 4.28, (bx0 - x0 + 0.56) / 2, (yb - ya) / 2, 0.36, st)
            for cs in (-1, 1):
                yc = ym + cs * ((yb - ya) / 2 - 0.22)
                m.box(x0 - 0.68, x0 - 0.52, yc - 0.16, yc + 0.16, 0.68, 3.82, st)
            m.box(x0 - 0.62, x0 - 0.52, ym - 0.48, ym + 0.48, 0.85, 2.75, VOID)
            m.box(x0 - 0.72, x0 - 0.52, ym - 0.68, ym + 0.68, 0.68, 0.88, st)
            for ds in (-1, 1):
                m.box(x0 - 0.70, x0 - 0.52, ym + ds * 0.48 - 0.11, ym + ds * 0.48 + 0.11, 0.85, 2.82, st)
            m.box(x0 - 0.76, x0 - 0.52, ym - 0.72, ym + 0.72, 2.75, 2.98, st)

    # the half-round moulding, broken at the doorway and the recesses
    spans = [(door, gy - gw - 0.3), (gy + gw + 0.3, by)] if guardian else [(door, by)]
    for a, b in spans:
        for sy in (-1, 1):
            ya, yb = sorted((sy * a, sy * b))
            cornice(m, bx0 - 0.14, bx1 + 0.14, ya, yb, zp + 0.26, zp + 0.72, 0.36, st, scales=False, beads=False)
    # plinth cornice with crisp kudus, on each side of the doorway
    for ya, yb in ((-wy + 0.22, -door), (door, wy - 0.22)):
        cy, hw = (ya + yb) / 2, (yb - ya) / 2
        _mini_kapota_rect(m, cx, cy, zp - 0.58, zp - 0.02, (x1 - x0) / 2 - 0.3, hw, 0.34, st)
        for side, v in ((0, (x1 - x0) / 2 - 0.02), (2, (x1 - x0) / 2 - 0.02)):
            u = ya + 0.8
            while u < yb - 0.5:
                chola_arch(m, face(cx, side, u if side == 0 else -u, v, zp - 0.52), 0.62, 0.64, 0.20, st, style="small")
                u += 3.4
    # great cornice with scale tiles, rounded diagonal corners and crisp kudus
    cornice(m, bx0, bx1, -by, by, zc, base + 0.04, 0.82, STUCCO)
    for side in range(4):
        half, v = (by, hx) if side % 2 == 0 else (hx, by)
        n = max(2, int(half * 2 / 3.3))
        for i in range(n):
            u = -half + (i + 0.5) * 2 * half / n
            chola_arch(m, face(cx, side, u, v + 0.68, zc + 0.22), 0.95, 0.98, 0.28, STUCCO, style="small")

    # pilasters and sculpted niches on all faces (NO blocky fallback stickmen at eye level!)
    z0, z1 = zm, zc - 0.4
    for side in (0, 2):
        if guardian:
            gy, gw = guardian[0], guardian[1]
            us = [pw + 0.75, gy - gw - 0.4, gy + gw + 0.4, by - 1.45, by - 0.3]
        else:
            us = [pw + 0.6, pw + 2.0, by * 0.42, by * 0.56, by * 0.74, by * 0.87, by - 0.3]
        if guardian and side == 2:
            us = [pw + 0.6, by * 0.42, by * 0.75, by - 0.3]
            for sy in (-1, 1):
                niche(m, face(cx, side, 0.0, hx + 0.3), sy * (pw + 1.55), z0 + 1.25, 2.0, 0.82, sculpted=True, slim=True)
                niche(m, face(cx, side, 0.0, hx + 0.3), sy * by * 0.585, z0 + 1.15, 2.0, 0.82, sculpted=True, slim=True)
        for u in us:
            for sy in (-1, 1):
                pilaster(m, face(cx, side, 0.0, hx + proud(u)), sy * u, z0, z1 + 0.02)
        for sy in (-1, 1):
            if not guardian:
                niche(m, face(cx, side, 0.0, hx + 0.3), sy * by * 0.65, z0 + 1.3, min(2.4, z1 - z0 - 2.6), 1.0,
                      sculpted=True, slim=True)
                niche(m, face(cx, side, 0.0, hx + 0.3), sy * (pw + 1.55), z0 + 0.6, 1.85, 0.82, sculpted=True, slim=True)

    # north & south stone base faces: paired pilasters + central niche on Keralantakan (matches kera-front-2.jpg)
    for side in (1, 3):
        place = face(cx, side, 0.0, by)
        if not guardian:
            for u in (-hx + 0.4, -hx + 1.6, -2.5, -1.2, 1.2, 2.5, hx - 1.6, hx - 0.4):
                pr = 0.3 if abs(u) <= 2.7 else 0.0
                pilaster(m, face(cx, side, 0.0, by + pr), u, z0, z1 + 0.02)
            niche(m, face(cx, side, 0.0, by + 0.3), 0.0, z0 + 1.2, min(2.4, z1 - z0 - 2.5), 1.0, sculpted=True, slim=True)
            # plinth cornice kudus along Keralantakan north/south sides
            for u in (-hx + 1.5, -hx * 0.35, hx * 0.35, hx - 1.5):
                chola_arch(m, face(cx, side, u, wy - 0.02, zp - 0.52), 0.62, 0.64, 0.20, st, style="small")
        else:
            for u in (-hx + 0.4, -hx * 0.4, hx * 0.4, hx - 0.4):
                pilaster(m, place, u, z0, z1 + 0.02)

    # relief panels low on the east face (plainer ones on the west)
    for side in (0, 2):
        place = face(cx, side, 0.0, (x1 - x0) / 2 - 0.34)
        a, b = door + 0.35, wy - 0.75
        widths = (1.0, 1.9, 1.1, 1.6, 1.2)
        k = (b - a - 0.3 * (len(widths) - 1)) / sum(widths)
        u = a
        for w in widths:
            for sy in (-1, 1):
                ua, ub = sorted((sy * u, sy * (u + w * k)))
                if side == 0 and u < a + 2.5 * k + 0.4:
                    relief_scene(m, place, ua, ub, 0.62, zp - 0.82, rng)
                elif side == 0:
                    relief_panel(m, place, ua, ub, 0.62, zp - 0.82, rng)
                else:
                    lbox(m, place, ua, ub, -0.03, 0.07, 0.62, zp - 0.82, st)
            u += w * k + 0.3

    # door frame: jambs, corbel brackets with lion heads, heavy lintel
    for side, xf in ((0, x1), (2, x0)):
        place = face(cx, side, 0.0, (x1 - x0) / 2)
        for sy in (-1, 1):
            a, b = sorted((sy * pw, sy * (pw + 0.5)))
            lbox(m, place, a, b, -1.0, -0.02, 0, ph + 0.02, st)
            a, b = sorted((sy * (pw - 0.45), sy * (pw + 0.42)))
            lbox(m, place, a, b, -inset - 0.1, -inset + 0.5, ph - 0.75, ph + 0.02, st)
            a, b = sorted((sy * (pw - 0.22), sy * (pw + 0.34)))
            lbox(m, place, a, b, -inset - 0.1, -inset + 0.34, ph - 1.3, ph - 0.73, st)
            a, b = sorted((sy * (pw - 0.62), sy * (pw + 0.5)))
            lbox(m, place, a, b, -inset - 0.1, -inset + 0.62, ph - 0.22, ph + 0.03, st)
            _bump(m, place, sy * (pw - 0.2), -inset + 0.3, ph - 0.55, 0.36, 0.42, 0.36, st, segs=6, two_ring=True)
        lbox(m, place, -pw - 0.7, pw + 0.7, -inset - 0.1, -inset + 0.42, ph, ph + 0.5, st)

    col = Mesh()
    passage_fittings(m, col, x0, x1, pw, ph, (side_y, side_z))
    p.add(m)
    p.add(col, vis=False, col=True)


def fort_wall_join(ctx):
    """Short Maratha fort-wall bridge segments sealing the north/south gaps between Keralantakan and the fort wall."""
    D = ctx.D
    h = D.v("fort_wall.height")
    mh = D.v("fort_wall.merlon_height")
    t = D.v("fort_wall.thickness")
    ky = D.v("keralantakan_gopuram.y_max")
    p = ctx.part("keralantakan-fort-join", "fort-wall", "maratha", "approximate")
    m = Mesh()

    def merlon_row(x_mid, y0, y1):
        length = y1 - y0
        mw, step, thick = 0.475, 1.3, 0.45
        n = max(1, int((length - 0.6) / step))
        for i in range(n):
            yc = y0 + 0.3 + (i + 0.5) * (length - 0.6) / n
            prof = [(-mw, 0.0), (mw, 0.0), (mw, mh * 0.72), (mw * 0.62, mh * 0.93),
                    (0.0, mh), (-mw * 0.62, mh * 0.93), (-mw, mh * 0.72)]
            east = [(x_mid + thick / 2, yc + u, h + v) for u, v in prof]
            west = [(x_mid - thick / 2, yc + u, h + v) for u, v in prof]
            m.poly(east, "cloister-weathered")
            m.poly(west[::-1], "cloister-weathered")
            for k in range(1, len(prof)):
                j = (k + 1) % len(prof)
                m.poly([east[j], east[k], west[k], west[j]], "cloister-weathered")

    # North fort wall corner is at (255.5, 22.1) with x in [254.02, 256.98]; South corner is at (258.0, -20.3)
    # Inset by 0.04 m from fort-wall faces so zero coplanar overlap, and extend inside both gate and fort wall!
    spans = (
        (254.06, 256.94, ky - 1.1, 22.05),      # north join: Keralantakan -> north fort wall
        (254.15, 257.10, -20.35, -(ky - 1.1)),  # south join: Keralantakan -> south fort wall
    )
    for xa, xb, ya, yb in spans:
        m.box(xa, xb, ya, yb, 0.0, h, "fort-stone")
        # merlons along the outer (east) edge, clear of the fort-wall overlap
        my0 = max(ya + 0.2, -18.7) if ya < 0 else ky + 0.1
        my1 = min(yb - 0.2, 20.5) if yb > 0 else -(ky + 0.1)
        if my1 > my0 + 0.8:
            merlon_row(xb - 0.3, my0, my1)
        p.col.box(xa, xb, ya, yb, 0.0, h + mh, "fort-stone")
    p.add(m, col=False)


def one(ctx, key):
    D = ctx.D
    g = f"{key}_gopuram"
    x0, x1 = D.v(f"{g}.x_min"), D.v(f"{g}.x_max")
    wy = D.v(f"{g}.y_max")
    height, base = D.v(f"{g}.height"), D.v(f"{g}.stone_base_top_z")
    pw, ph = D.v(f"{g}.passage_width") / 2, D.v(f"{g}.passage_height")
    tiers, finials = D.v(f"{g}.tier_heights"), D.v(f"{g}.finials")
    if abs(base + sum(tiers) - height) > 0.01:
        raise ValueError(f"{g}: base and tier heights do not add to the height")
    p = ctx.part(f"{key}-gopuram", f"{key}-gopuram", "chola", "approximate")
    cx = (x0 + x1) / 2
    inner = key == "rajarajan"

    # core half sizes of each storey (corner shrines sit further out with shadow gaps)
    if inner:
        by = D.v(f"{g}.upper_body_width") / 2
        half_y, half_x = (9.1, 7.2, 5.7), (4.9, 3.9, 3.1)
        top_y, rx = 5.4, 2.35
        guardian = (5.85, 1.6, base * 0.28 + 0.3, base * 0.28 + 5.9)
    else:
        by = wy - 1.0
        half_y, half_x = (12.4, 10.8, 9.3, 8.0, 6.9), (5.8, 4.9, 4.1, 3.4, 2.8)
        top_y, rx = D.v(f"{g}.roof_length_y") / 2, 2.40
        guardian = None
    stone_base(ctx, p, key, x0, x1, wy, by, base, pw, ph, guardian)

    rng = random.Random(7 if inner else 11)
    m, col = Mesh(), Mesh()
    z = base
    for th, hx, hy in zip(tiers[:-1], half_x, half_y):
        storey(m, cx, z, th, hx, hy, rng, z < base + 0.1)
        col.box(cx - hx, cx + hx, -hy, hy, z, z + th, STUCCO)
        z += th

    # neck under the barrel vault, with its row of seated figures
    neck = 0.44 if inner else 0.52
    nx, ny = rx - 0.35, top_y - 0.30
    m.box(cx - nx, cx + nx, -ny, ny, z - 0.04, z + neck + 0.02, SHADE)
    col.box(cx - nx, cx + nx, -ny, ny, z, z + neck, STUCCO)
    _mini_kapota_rect(m, cx, 0.0, z + neck - 0.18, z + neck + 0.05, nx, ny, 0.42, STUCCO)
    for side in (0, 2):
        n = int(ny * 2 / 1.05)
        for i in range(n):
            u = -ny + (i + 0.5) * 2 * ny / n
            figure(m, face(cx, side, u, nx + 0.04, z + 0.02), neck * 0.95, STUCCO, seated=True)

    # barrel vault rise leaves generous height (~1.50-1.65 m) for free-standing pot finials & flared end crests
    rise = (tiers[-1] - neck) * (0.45 if inner else 0.51)
    barrel_roof(m, col, cx, z + neck, rx, top_y, rise, height, finials)
    p.add(m)
    p.add(col, vis=False, col=True)

    if inner:
        guardians(ctx, x1 - 0.85, guardian)
        small_shrines(ctx, x1, wy, by, base)


def small_shrines(ctx, x1, wy, by, base):
    """Two small shrines at the plinth and two above, near the ends of the east face."""
    p = ctx.part("rajarajan-small-shrines", "rajarajan-gopuram", "chola", "approximate")
    m = Mesh()
    zp = base * 0.28
    for sy in (-1, 1):
        place = face(0.0, 0, sy * (wy - 0.45), x1 - 0.34)
        lbox(m, place, -0.34, 0.34, -0.03, 0.12, 0.62, zp - 0.85, "granite-dark")
        for s in (-1, 1):
            lbox(m, place, s * 0.34 - 0.07, s * 0.34 + 0.07, -0.03, 0.28, 0.5, zp - 0.8, STONE)
        lbox(m, place, -0.46, 0.46, -0.03, 0.32, zp - 0.86, zp - 0.7, STONE)
        figure(m, face(0.0, 0, sy * (wy - 0.45), x1 - 0.22, 0.62), zp - 1.55, STONE, prominent=True, slim=True)
        niche(m, face(0.0, 0, 0.0, x1 - 0.85), sy * (by - 0.87), zp + 1.7, 1.7, 0.55, sculpted=True, slim=True)
    p.add(m)


def guardians(ctx, x, guardian):
    """The two monolithic door guardians in their recesses, their backs on the recess lining at x - 0.66."""
    D = ctx.D
    gy, gw, z0, z1 = guardian
    h = min(D.v("rajarajan_gopuram.dvarapala_height"), z1 - z0 - 0.02)
    p = ctx.part("rajarajan-dvarapalas", "dvarapala", "chola", "approximate")
    for sy, hand in ((-1, "left"), (1, "right")):
        name = f"gate_guardian_{hand}"
        if name not in figures.NAMES:
            name = f"dvarapala_{hand}"
        k = min(1.0, (2 * gw - 0.1) / (figures.WIDTH[name] * h))
        m = Mesh()
        figures.add(m, name, face(0.0, 0, sy * gy, x - 0.66, z0), h * k, "pavilion-granite")
        p.add(m)
        depth = figures.DEPTH[name] * h * k
        p.col.box(x - 0.66, x - 0.66 + depth, sy * gy - gw * 0.8, sy * gy + gw * 0.8, z0, z0 + h * k, "granite")
