"""The thirteen-tier pyramidal tower (hollow) and capstone of the Brihadeeswarar vimana."""
import math

from buildings.tower_crown import cap_top_z
from lib.carvings import figures
from lib.geom import Mesh, rect

N = 32          # points round each ring (matches inner corbelled shaft & collision)
LEDGE = 0.7     # vertical spacing of the inner corbel ledges
CORNICE_AT = 0.68

STONE = "granite"
DARK = "granite-dark"
SHUKA_WALL = "pavilion-granite"   # matches ardhamandapa.py inner front below it
SHUKA_TRIM = "granite-tier"       # warm weathered carved relief tone matching ardhamandapa trim

# Shrine rhythm across one face (corner -> corner), from docs/research/tower-front.md section 3:
# K = corner square domed kuta (shared between adjacent faces), K_s = small inline kuta,
# S = side-on barrel-vaulted sala, P = end-on horseshoe-fronted panjara,
# B_HATCH = Tier 1 central dark hatch + flanking wings, B_MAHA = Tier 2 giant mahanasika,
# B = projecting central bhadra sala.
TIER_PATTERNS = [
    ["K", "P", "B_HATCH", "P", "K"],                      # Tier 1
    ["K", "S", "K_s", "B_MAHA", "K_s", "S", "K"],         # Tier 2
    ["K", "S", "K_s", "B", "K_s", "S", "K"],              # Tier 3
    ["K", "K_s", "P", "B", "P", "K_s", "K"],              # Tier 4
    ["K", "S", "P", "B", "P", "S", "K"],                  # Tier 5
    ["K", "P", "P", "B", "P", "P", "K"],                  # Tier 6
    ["K", "S", "P", "B", "P", "S", "K"],                  # Tier 7
    ["K", "P", "P", "B", "P", "P", "K"],                  # Tier 8
    ["K", "S", "B", "S", "K"],                            # Tier 9
    ["K", "S", "B", "S", "K"],                            # Tier 10
    ["K", "S", "B", "S", "K"],                            # Tier 11
    ["K", "S", "B", "S", "K"],                            # Tier 12
    ["K", "S", "B", "S", "K"],                            # Tier 13
]

SLOT_WEIGHT = {
    "K": 1.00,
    "K_s": 0.76,
    "S": 1.18,
    "P": 0.96,
    "B": 1.38,
    "B_HATCH": 2.38,
    "B_MAHA": 1.94,
}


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
    for x, y in square(h):
        r = math.hypot(x, y)
        k = 1 + blend * (h / r - 1)
        out.append((x * k, y * k))
    return out


def interp(table, z):
    for (z0, w0), (z1, w1) in zip(table, table[1:]):
        if z <= z1:
            return w0 + (w1 - w0) * max(0.0, z - z0) / (z1 - z0)
    return table[-1][1]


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


# ---------------------------------------------------------------------------
# Wall-local coordinate helpers (u right, v outward, z up; u x z = v)
# ---------------------------------------------------------------------------

def _face_place(face_idx, u0, v0, z0):
    """Return place(u, v, z) -> (x, y, z) for one of the 4 cardinal faces:
      0 = East  (+X): out=(+1,0), right=(0,+1)
      1 = North (+Y): out=(0,+1), right=(-1,0)
      2 = West  (-X): out=(-1,0), right=(0,-1)
      3 = South (-Y): out=(0,-1), right=(+1,0)
    """
    if face_idx == 0:
        def place(u, v, z):
            return (v0 + v, u0 + u, z0 + z)
    elif face_idx == 1:
        def place(u, v, z):
            return (-(u0 + u), v0 + v, z0 + z)
    elif face_idx == 2:
        def place(u, v, z):
            return (-(v0 + v), -(u0 + u), z0 + z)
    else:
        def place(u, v, z):
            return (u0 + u, -(v0 + v), z0 + z)
    return place


def _local_box(mesh, place, u0, u1, v0, v1, z0, z1, mat, skip_back=False, skip_bot=False, skip_top=False):
    """Axis-aligned box in wall-local (u, v, z) coordinates with outward CCW faces."""
    p000 = place(u0, v0, z0)
    p100 = place(u1, v0, z0)
    p110 = place(u1, v1, z0)
    p010 = place(u0, v1, z0)
    p001 = place(u0, v0, z1)
    p101 = place(u1, v0, z1)
    p111 = place(u1, v1, z1)
    p011 = place(u0, v1, z1)
    mesh.poly([p010, p110, p111, p011], mat)
    if not skip_back:
        mesh.poly([p100, p000, p001, p101], mat)
    mesh.poly([p110, p100, p101, p111], mat)
    mesh.poly([p000, p010, p011, p001], mat)
    if not skip_top:
        mesh.poly([p011, p111, p101, p001], mat)
    if not skip_bot:
        mesh.poly([p000, p100, p110, p010], mat)


def _local_extrude_u(mesh, place, u0, u1, profile_vz, mat, cap_ends=True):
    """Extrude closed 2D (v, z) profile along u from u0 to u1 (CCW viewed from +u)."""
    n = len(profile_vz)
    ring0 = [place(u0, v, z) for v, z in profile_vz]
    ring1 = [place(u1, v, z) for v, z in profile_vz]
    for i in range(n):
        j = (i + 1) % n
        mesh.poly([ring0[i], ring1[i], ring1[j], ring0[j]], mat)
    if cap_ends:
        mesh.poly(ring1, mat)
        mesh.poly(ring0[::-1], mat)


def _local_extrude_v(mesh, place, v0, v1, profile_uz, mat, cap_front=True, cap_back=False):
    """Extrude closed 2D (u, z) profile along v from v0 (back) to v1 (front), CCW from +v."""
    n = len(profile_uz)
    back = [place(u, v0, z) for u, z in profile_uz]
    front = [place(u, v1, z) for u, z in profile_uz]
    for i in range(n):
        j = (i + 1) % n
        mesh.poly([front[i], back[i], back[j], front[j]], mat)
    if cap_front:
        mesh.poly(front, mat)
    if cap_back:
        mesh.poly(back[::-1], mat)


def _bump(mesh, place, uc, vc, zc, ru, rv, rz, mat, segs=6, two_ring=False):
    """Smooth convex rounded dome/leaf-bump protruding along +v (no back cap -> zero coplanar overlap)."""
    verts = [place(uc, vc + rv, zc)]
    if two_ring:
        for rf, vf in ((0.68, rv * 0.62), (1.0, 0.0)):
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                verts.append(place(uc + ru * rf * math.cos(a), vc + vf, zc + rz * rf * math.sin(a)))
        faces = []
        for i in range(segs):
            j = (i + 1) % segs
            faces.append((0, 1 + i, 1 + j))
            faces.append((1 + i, 1 + segs + i, 1 + segs + j, 1 + j))
    else:
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            verts.append(place(uc + ru * math.cos(a), vc, zc + rz * math.sin(a)))
        faces = [(0, 1 + i, 1 + (i + 1) % segs) for i in range(segs)]
    mesh.indexed(verts, faces, mat, smooth=True)


# ---------------------------------------------------------------------------
# SOLID PEACOCK-TAIL / KIDNEY FAN (Chola kudu / mahanasika)
# Wide and low (w / h_fan ~ 1.95-2.0), broad rounded kidney shoulders, flat
# lower edge curling inward at both ends, SOLID face covered in concentric rows
# of small round leaf bumps around a small central boss, scalloped edge, and
# a lion face (kirtimukha) with two big round eyes perched on top.
# ---------------------------------------------------------------------------

def _box_open_z(mesh, x0, x1, y0, y1, z0, z1, mat, skip_bot=True, skip_top=True):
    """World-axis box with optional open top/bottom so corner pilasters & bases seal watertight without coplanar caps."""
    p000, p100, p110, p010 = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    p001, p101, p111, p011 = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    mesh.poly([p000, p100, p101, p001], mat)  # -Y
    mesh.poly([p100, p110, p111, p101], mat)  # +X
    mesh.poly([p110, p010, p011, p111], mat)  # +Y
    mesh.poly([p010, p000, p001, p011], mat)  # -X
    if not skip_top:
        mesh.poly([p001, p101, p111, p011], mat)
    if not skip_bot:
        mesh.poly([p010, p110, p100, p000], mat)


def _arch_ring(mesh, place, rx, rz, cz, rad_f, band_half, v_base, v_peak, mat, segs=8):
    """Shallow raised semicircular rib ring across a simple upper-tier fan face (zero back faces)."""
    r_in = max(0.05, rad_f - band_half)
    r_out = rad_f + band_half
    verts = []
    for k in range(segs + 1):
        a = math.radians(12.0 + 156.0 * k / segs)
        ca, sa = math.cos(a), math.sin(a)
        cu = math.copysign(abs(ca) ** 0.88, ca)
        su = sa ** 0.85
        verts.append(place(cu * rx * r_in, v_base, cz + su * rz * r_in))
        verts.append(place(cu * rx * rad_f, v_peak, cz + su * rz * rad_f))
        verts.append(place(cu * rx * r_out, v_base, cz + su * rz * r_out))
    faces = []
    for k in range(segs):
        b0 = 3 * k
        b1 = 3 * (k + 1)
        # Increasing a goes right->top->left, so outward +v winding puts inner->peak->outer CCW
        faces.append((b0 + 0, b0 + 1, b1 + 1, b1 + 0))
        faces.append((b0 + 1, b0 + 2, b1 + 2, b1 + 1))
    mesh.indexed(verts, faces, mat, smooth=True)


def _peacock_fan(mesh, place, w, d, mat, lod="rich", aspect=1.96):
    """Solid kidney / open peacock-tail fan sitting on top of a pavilion roof.
    NO opening, NO dark hole, NO separate arch inside.
    """
    h_fan = w / aspect
    hw = w * 0.5
    cz = h_fan * 0.28
    rx = hw * 0.98
    rz = h_fan * 0.72

    if lod == "hero":
        n_scallops = 17
    elif lod == "rich":
        n_scallops = 13
    elif lod == "med":
        n_scallops = 9
    else:
        n_scallops = 7

    # Broad kidney / peacock-tail perimeter (CCW viewed from +v):
    # Flat lower base across u in [-0.66*hw, +0.66*hw], curling inward/up at outer ends,
    # flaring into broad rounded superellipse shoulders with a scalloped outer rim!
    n_arc = n_scallops * 2
    perim = [(-hw * 0.64, 0.0), (0.0, 0.0), (hw * 0.64, 0.0)]
    for k in range(n_arc + 1):
        t = k / n_arc
        a = math.radians(-22.0 + 224.0 * t)
        ca, sa = math.cos(a), math.sin(a)
        cu_s = math.copysign(abs(ca) ** 0.86, ca)
        su_s = math.copysign(abs(sa) ** 0.82, sa)
        pinch = 0.82 if (k == 0 or k == n_arc) else (0.94 if (k == 1 or k == n_arc - 1) else 1.0)
        if 0 < k < n_arc:
            scallop = 1.055 if (k % 2 == 1) else 0.955
        else:
            scallop = 1.0
        u = cu_s * rx * pinch * scallop
        z = max(0.015 * h_fan, cz + su_s * rz * scallop)
        perim.append((u, z))

    np_len = len(perim)
    v_back = -0.025
    v_rim = d * 0.56
    v_mid = d * 0.84
    v_ctr = d * 0.92
    cu, cz_dom = 0.0, h_fan * 0.30

    verts = []
    for u, z in perim:
        verts.append(place(u, v_back, z))
    for u, z in perim:
        verts.append(place(u, v_rim, z))
    for u, z in perim:
        verts.append(place(cu + (u - cu) * 0.58, v_mid, cz_dom + (z - cz_dom) * 0.58))
    c_idx = 3 * np_len
    verts.append(place(cu, v_ctr, cz_dom))

    faces = []
    for i in range(np_len):
        j = (i + 1) % np_len
        faces.append((i, j, np_len + j, np_len + i))
        faces.append((np_len + i, np_len + j, 2 * np_len + j, 2 * np_len + i))
        faces.append((2 * np_len + i, 2 * np_len + j, c_idx))
    mesh.indexed(verts, faces, mat, smooth=(lod != "simple"))

    # Small central round boss near lower-center + continuous inward-curling lower scroll rim!
    boss_z = h_fan * 0.22
    if lod == "hero":
        _bump(mesh, place, 0.0, d * 0.82, boss_z, hw * 0.125, d * 0.58, h_fan * 0.155, mat, segs=8, two_ring=True)
        for sx in (-1, 1):
            for u_f, z_f, r_f in ((0.74, 0.16, 0.105), (0.60, 0.09, 0.10), (0.42, 0.09, 0.095), (0.24, 0.13, 0.088)):
                _bump(mesh, place, sx * hw * u_f, d * 0.76, h_fan * z_f, hw * r_f, d * 0.44, h_fan * r_f * 0.95, mat, segs=6)
    elif lod == "rich":
        _bump(mesh, place, 0.0, d * 0.82, boss_z, hw * 0.14, d * 0.56, h_fan * 0.16, mat, segs=6)
        for sx in (-1, 1):
            for u_f, z_f, r_f in ((0.72, 0.15, 0.115), (0.46, 0.10, 0.105), (0.25, 0.13, 0.095)):
                _bump(mesh, place, sx * hw * u_f, d * 0.76, h_fan * z_f, hw * r_f, d * 0.44, h_fan * r_f * 0.95, mat, segs=5)
    elif lod == "med":
        _bump(mesh, place, 0.0, d * 0.82, boss_z, hw * 0.15, d * 0.54, h_fan * 0.16, mat, segs=5)
        for sx in (-1, 1):
            _bump(mesh, place, sx * hw * 0.68, d * 0.74, h_fan * 0.14, hw * 0.14, d * 0.44, h_fan * 0.12, mat, segs=5)
            _bump(mesh, place, sx * hw * 0.36, d * 0.78, h_fan * 0.10, hw * 0.13, d * 0.40, h_fan * 0.10, mat, segs=5)
    else:
        _bump(mesh, place, 0.0, d * 0.82, boss_z, hw * 0.16, d * 0.50, h_fan * 0.16, mat, segs=4)

    # Concentric semicircular rows of crisp leaf bumps (Tiers 1-8) or two shallow raised rings (Tiers 9-13)!
    if lod == "hero":
        rows = (
            (0.35, 9, 0.072, 0.48, 6, False),
            (0.58, 13, 0.070, 0.48, 6, False),
            (0.81, 17, 0.067, 0.44, 6, False),
        )
    elif lod == "rich":
        # Tiers 1-4: 3 crisp concentric rows of leaf bumps (bold relief so they never read as smooth pillows!)
        rows = (
            (0.36, 7, 0.084, 0.54, 5, False),
            (0.60, 11, 0.082, 0.54, 5, False),
            (0.82, 15, 0.078, 0.50, 5, False),
        )
    elif lod == "med":
        # Tiers 5-8: 2 coarser, deeply relieved concentric rows of leaf bumps (reads clearly from Nandi!)
        rows = (
            (0.45, 6, 0.114, 0.62, 5, False),
            (0.76, 10, 0.108, 0.58, 5, False),
        )
    else:
        rows = ()
        # Tiers 9-13: scalloped edge + two shallow concentric raised rings across the solid face!
        rz_ring = (h_fan - boss_z) * 0.94
        _arch_ring(mesh, place, rx, rz_ring, boss_z, 0.48, 0.10, d * 0.78, d * 1.18, mat, segs=7)
        _arch_ring(mesh, place, rx, rz_ring, boss_z, 0.78, 0.10, d * 0.68, d * 1.10, mat, segs=7)

    for rad_f, count, sz_f, rv_f, segs, two_r in rows:
        ru = hw * sz_f
        rz_b = h_fan * sz_f * 1.18
        rv_b = d * rv_f
        for k in range(count):
            a = math.radians(8.0 + 164.0 * k / max(1, count - 1))
            ca, sa = math.cos(a), math.sin(a)
            bu = math.copysign(abs(ca) ** 0.88, ca) * rx * rad_f
            bz = boss_z + (sa ** 0.85) * (h_fan - boss_z) * rad_f * 0.96
            bv = d * (0.82 - 0.16 * rad_f)
            _bump(mesh, place, bu, bv, bz, ru, rv_b, rz_b, mat, segs=segs, two_ring=two_r)

    # Lion face (kirtimukha) with TWO BIG ROUND EYES perched on top of the fan!
    z_l = h_fan * 0.95
    if lod == "hero":
        _bump(mesh, place, -w * 0.112, d * 0.44, z_l + h_fan * 0.14, w * 0.095, d * 0.74, h_fan * 0.175, mat, segs=8, two_ring=True)
        _bump(mesh, place, +w * 0.112, d * 0.44, z_l + h_fan * 0.14, w * 0.095, d * 0.74, h_fan * 0.175, mat, segs=8, two_ring=True)
        _bump(mesh, place, 0.0, d * 0.48, z_l + h_fan * 0.03, w * 0.105, d * 0.56, h_fan * 0.11, mat, segs=6)
        _bump(mesh, place, -w * 0.23, d * 0.28, z_l + h_fan * 0.12, w * 0.062, d * 0.40, h_fan * 0.10, mat, segs=6)
        _bump(mesh, place, +w * 0.23, d * 0.28, z_l + h_fan * 0.12, w * 0.062, d * 0.40, h_fan * 0.10, mat, segs=6)
        _bump(mesh, place, 0.0, d * 0.36, z_l + h_fan * 0.31, w * 0.082, d * 0.48, h_fan * 0.11, mat, segs=6)
    elif lod == "rich":
        _bump(mesh, place, -w * 0.115, d * 0.40, z_l + h_fan * 0.15, w * 0.098, d * 0.76, h_fan * 0.18, mat, segs=6)
        _bump(mesh, place, +w * 0.115, d * 0.40, z_l + h_fan * 0.15, w * 0.098, d * 0.76, h_fan * 0.18, mat, segs=6)
        _bump(mesh, place, 0.0, d * 0.42, z_l + h_fan * 0.03, w * 0.10, d * 0.52, h_fan * 0.10, mat, segs=5)
        _bump(mesh, place, 0.0, d * 0.34, z_l + h_fan * 0.30, w * 0.082, d * 0.44, h_fan * 0.11, mat, segs=5)
    elif lod == "med":
        _bump(mesh, place, -w * 0.115, d * 0.38, z_l + h_fan * 0.14, w * 0.098, d * 0.72, h_fan * 0.175, mat, segs=5)
        _bump(mesh, place, +w * 0.115, d * 0.38, z_l + h_fan * 0.14, w * 0.098, d * 0.72, h_fan * 0.175, mat, segs=5)
        _bump(mesh, place, 0.0, d * 0.36, z_l + h_fan * 0.04, w * 0.095, d * 0.48, h_fan * 0.10, mat, segs=4)
        _bump(mesh, place, 0.0, d * 0.32, z_l + h_fan * 0.28, w * 0.084, d * 0.42, h_fan * 0.10, mat, segs=4)
    else:
        _bump(mesh, place, -w * 0.112, d * 0.34, z_l + h_fan * 0.13, w * 0.096, d * 0.62, h_fan * 0.16, mat, segs=4)
        _bump(mesh, place, +w * 0.112, d * 0.34, z_l + h_fan * 0.13, w * 0.096, d * 0.62, h_fan * 0.16, mat, segs=4)


def _seated_figure(mesh, place, h, mat, arms_up=False, rich=False):
    """Simple sculpted seated Chola figure (gana / seated deity, ~70-130 tris).
    Feet/seat at z = 0, centered on u = 0, back near v = 0, facing +v.
    """
    segs = 8 if rich else 6
    w = h * 0.68
    d = h * 0.38

    _bump(mesh, place, 0.0, 0.0, h * 0.15, w * 0.52, d * 0.96, h * 0.16, mat, segs=segs)
    _bump(mesh, place, -w * 0.34, d * 0.12, h * 0.17, w * 0.22, d * 0.72, h * 0.14, mat, segs=5)
    _bump(mesh, place, +w * 0.34, d * 0.12, h * 0.17, w * 0.22, d * 0.72, h * 0.14, mat, segs=5)
    _bump(mesh, place, 0.0, 0.0, h * 0.42, w * 0.34, d * 0.86, h * 0.24, mat, segs=segs, two_ring=rich)
    for sx in (-1, 1):
        _bump(mesh, place, sx * w * 0.30, d * 0.04, h * 0.52, w * 0.15, d * 0.58, h * 0.12, mat, segs=5)
        if arms_up:
            _bump(mesh, place, sx * w * 0.40, d * 0.10, h * 0.66, w * 0.11, d * 0.46, h * 0.16, mat, segs=5)
        else:
            _bump(mesh, place, sx * w * 0.34, d * 0.14, h * 0.36, w * 0.12, d * 0.48, h * 0.13, mat, segs=5)
    _bump(mesh, place, 0.0, d * 0.06, h * 0.70, w * 0.18, d * 0.72, h * 0.13, mat, segs=segs)
    _bump(mesh, place, 0.0, d * 0.04, h * 0.89, w * 0.13, d * 0.54, h * 0.14, mat, segs=5)
    if rich:
        for sx in (-1, 1):
            _bump(mesh, place, sx * w * 0.46, d * 0.02, h * 0.66, w * 0.13, d * 0.46, h * 0.15, mat, segs=5)


def _sweeping_leaf_scroll(mesh, place, side_sign, v_base, v_front, z0, z1, width_u, mat):
    """Organic upturned feathered leaf scroll flaring gently outward along side_sign (+u or -u)."""
    h = z1 - z0
    s = 1.0 if side_sign > 0 else -1.0
    # Loft 5 curved cross-sections sweeping upward and flaring gently outward!
    steps = (
        (0.00, 0.00, v_base, v_front + 0.06, width_u),
        (0.24, 0.06, v_base, v_front + 0.14, width_u * 1.06),
        (0.52, 0.15, v_base + (v_front - v_base) * 0.08, v_front + 0.08, width_u * 1.00),
        (0.80, 0.24, v_base + (v_front - v_base) * 0.18, v_base + (v_front - v_base) * 0.78, width_u * 0.84),
        (1.00, 0.30, v_base + (v_front - v_base) * 0.26, v_base + (v_front - v_base) * 0.56, width_u * 0.48),
    )
    rings = []
    for zf, u_flare, vb, vf, wu in steps:
        zc = z0 + h * zf
        uc = s * u_flare
        u_in = uc - s * wu * 0.55
        u_out = uc + s * wu * 0.45
        ua, ub = sorted((u_in, u_out))
        rings.append([
            place(ua, vb, zc),
            place(ua, vf, zc),
            place(ub, vf, zc),
            place(ub, vb, zc),
        ])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(4):
            kn = (k + 1) % 4
            mesh.poly([ra[k], ra[kn], rb[kn], rb[k]], mat)
    mesh.poly(rings[-1][::-1], mat)
    mesh.poly(rings[0], mat)

    # Scalloped curved leaf-tips stepping along the sweeping outer front crest
    for zf, u_flare, vf_f, r_f in ((0.20, 0.05, 1.04, 0.16), (0.44, 0.13, 0.96, 0.15),
                                   (0.68, 0.21, 0.80, 0.14), (0.90, 0.28, 0.56, 0.12)):
        zp = z0 + h * zf
        up = s * u_flare
        vp = v_base + (v_front - v_base) * vf_f
        _bump(mesh, place, up, vp, zp, width_u * 0.62, 0.17, h * r_f * 0.68, mat, segs=5)


def _mini_kapota_rect(mesh, cx, cy, z0, z1, hx, hy, over, mat):
    """Curved miniature overhanging eave (kapota) wrapping all 4 sides in natural granite (solid soffit!)."""
    h = z1 - z0
    r0 = rect(cx - hx, cx + hx, cy - hy, cy + hy)
    r1 = rect(cx - hx - over * 0.70, cx + hx + over * 0.70, cy - hy - over * 0.70, cy + hy + over * 0.70)
    r2 = rect(cx - hx - over, cx + hx + over, cy - hy - over, cy + hy + over)
    r3 = rect(cx - hx - over * 0.84, cx + hx + over * 0.84, cy - hy - over * 0.84, cy + hy + over * 0.84)
    mesh.cap(r0, z0, mat, up=False)
    mesh.loft(r0, z0, r1, z0 + h * 0.18, mat)
    mesh.loft(r1, z0 + h * 0.18, r2, z0 + h * 0.48, mat)
    mesh.loft(r2, z0 + h * 0.48, r3, z1, mat)
    mesh.cap(r3, z1, mat, up=True)


def _local_kapota(mesh, place, hw, v_back, v_front, z0, z1, over, mat):
    """Curved miniature overhanging eave in wall-local coords (solid soffit!)."""
    h = z1 - z0
    rings = [
        (hw, v_front, z0),
        (hw + over * 0.70, v_front + over * 0.70, z0 + h * 0.18),
        (hw + over, v_front + over, z0 + h * 0.48),
        (hw + over * 0.84, v_front + over * 0.84, z1),
    ]

    def ring_pts(w_i, vf_i, zi):
        return [
            place(-w_i, v_back, zi),
            place(-w_i, vf_i, zi),
            place(w_i, vf_i, zi),
            place(w_i, v_back, zi),
        ]

    pts_list = [ring_pts(*r) for r in rings]
    bot = pts_list[0]
    mesh.poly([bot[0], bot[3], bot[2], bot[1]], mat)
    for a, b in zip(pts_list, pts_list[1:]):
        for k in range(3):
            mesh.poly([a[k], a[k + 1], b[k + 1], b[k]], mat)
    top = pts_list[-1]
    mesh.poly([top[1], top[2], top[3], top[0]], mat)


def _stupi(mesh, x, y, z0, h, r, mat, n=6):
    """Small shrine roof finial (stupi), embedded 2 cm cleanly into dome/vault (no coplanar base cap!)."""
    z_start = z0 - 0.02
    zh = h + 0.02
    prof = [
        (z_start, r * 0.90),
        (z_start + zh * 0.38, r),
        (z_start + zh * 0.74, r * 0.50),
        (z_start + zh, max(0.012, r * 0.12)),
    ]
    phase = math.pi / n
    rings = [([(x + rad * math.cos(phase + 2 * math.pi * i / n),
                y + rad * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)], z)
             for z, rad in prof]
    for (ra, za), (rb, zb) in zip(rings, rings[1:]):
        mesh.loft(ra, za, rb, zb, mat)
    mesh.cap(rings[-1][0], rings[-1][1], mat, up=True)


# ---------------------------------------------------------------------------
# THE FIVE REUSABLE SHRINE TYPES: K, K_s, S, P, B (+ Tier 1-2 hero B_HATCH, B_MAHA)
# ---------------------------------------------------------------------------

def shrine_kuta(mesh, cx, cy, z0, w, h, mat, lod, exposed_faces, is_tier1_corner=False):
    """K: corner square domed kuta (approved bulbous corner silhouette kept crisp).
    Topped on its upper roof dome with the wide low solid peacock-tail fan tucked cleanly into the dome!
    """
    hw = w * 0.5
    z_base = z0 + h * 0.08
    z_body = z0 + h * 0.37
    z_eave = z0 + h * 0.50
    z_neck = z0 + h * 0.56
    z_dome = z0 + h * 0.89
    z_top = z0 + h

    # Seal base solidly down into tier plinth (-0.04 m, closed bottom -> zero sky slits & zero coplanar overlap!)
    _box_open_z(mesh, cx - hw * 1.02, cx + hw * 1.02, cy - hw * 1.02, cy + hw * 1.02,
                z0 - 0.04, z_base, mat, skip_bot=False, skip_top=False)
    if lod in ("rich", "med"):
        in_w = hw * 0.80
        _box_open_z(mesh, cx - in_w, cx + in_w, cy - in_w, cy + in_w, z_base, z_body, mat, skip_bot=True, skip_top=True)
        pw = hw * 0.25
        for sx in (-1, 1):
            for sy in (-1, 1):
                px0 = cx + sx * (hw - pw) - (pw if sx < 0 else 0.0)
                px1 = px0 + pw
                py0 = cy + sy * (hw - pw) - (pw if sy < 0 else 0.0)
                py1 = py0 + pw
                # Span full z_base..z_body with open top/bot -> eliminates bright sky slits under corner eaves!
                _box_open_z(mesh, px0, px1, py0, py1, z_base, z_body, mat, skip_bot=True, skip_top=True)
    else:
        _box_open_z(mesh, cx - hw * 0.92, cx + hw * 0.92, cy - hw * 0.92, cy + hw * 0.92,
                    z_base, z_body, mat, skip_bot=True, skip_top=True)

    _mini_kapota_rect(mesh, cx, cy, z_body, z_eave, hw * 0.92, hw * 0.92, hw * 0.28, mat)

    nw = hw * 0.78
    _box_open_z(mesh, cx - nw, cx + nw, cy - nw, cy + nw, z_eave, z_neck, mat, skip_bot=True, skip_top=True)

    # Bulbous curved 4-sided Chola sikhara dome
    dh = z_dome - z_neck
    swell = 1.08 if (is_tier1_corner or lod == "simple") else 1.04
    dome_prof = [
        (z_neck, hw * 0.86),
        (z_neck + dh * 0.22, hw * swell),
        (z_neck + dh * 0.50, hw * (swell - 0.12)),
        (z_neck + dh * 0.78, hw * 0.56),
        (z_dome, hw * 0.16),
    ] if lod != "simple" else [
        (z_neck, hw * 0.88),
        (z_neck + dh * 0.28, hw * swell),
        (z_neck + dh * 0.72, hw * 0.60),
        (z_dome, hw * 0.18),
    ]
    rings = [(rect(cx - r, cx + r, cy - r, cy + r), z) for z, r in dome_prof]
    mesh.cap(rings[0][0], rings[0][1], mat, up=False)
    for (ra, za), (rb, zb) in zip(rings, rings[1:]):
        mesh.loft(ra, za, rb, zb, mat)
    mesh.cap(rings[-1][0], rings[-1][1], mat, up=True)

    # Wide, low solid peacock-tail fan tucked cleanly onto the upper dome shoulder (no side-profile spikes!)
    fan_w = w * 0.72
    fan_d = max(0.08, hw * 0.18)
    z_fan = z_neck + 0.018
    v_off = hw * 0.84
    for fi in exposed_faces:
        if fi == 0:
            p = lambda u, v, z, _cx=cx, _cy=cy: (_cx + v_off + v, _cy + u, z_fan + z)
        elif fi == 1:
            p = lambda u, v, z, _cx=cx, _cy=cy: (_cx - u, _cy + v_off + v, z_fan + z)
        elif fi == 2:
            p = lambda u, v, z, _cx=cx, _cy=cy: (_cx - v_off - v, _cy - u, z_fan + z)
        else:
            p = lambda u, v, z, _cx=cx, _cy=cy: (_cx + u, _cy - v_off - v, z_fan + z)
        _peacock_fan(mesh, p, fan_w, fan_d, mat, lod=lod)

    _stupi(mesh, cx, cy, z_dome, z_top - z_dome, max(0.05, hw * 0.22), mat, n=6 if lod != "simple" else 4)


def shrine_kuta_inline(mesh, place, w, d, h, mat, lod):
    """K_s: inline square domed kuta built with open back embedded into the tier core (zero coplanar overlaps!),
    topped on its roof with the wide low solid peacock-tail fan!
    """
    hw = w * 0.5
    z_base = h * 0.08
    z_body = h * 0.36
    z_eave = h * 0.49
    z_neck = h * 0.55
    z_dome = h * 0.83
    z_top = h

    _local_box(mesh, place, -hw * 1.02, hw * 1.02, 0.0, d * 1.02, -0.04, z_base, mat, skip_back=True, skip_bot=True)
    if lod in ("rich", "med"):
        _local_box(mesh, place, -hw * 0.82, hw * 0.82, 0.0, d * 0.76, z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)
        pw = hw * 0.30
        for su in (-hw + pw * 0.5, hw - pw * 0.5):
            _local_box(mesh, place, su - pw * 0.5, su + pw * 0.5, d * 0.74, d * 0.98,
                       z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)
    else:
        _local_box(mesh, place, -hw * 0.82, hw * 0.82, 0.0, d * 0.92, z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)

    _local_kapota(mesh, place, hw * 0.94, 0.0, d * 0.92, z_body, z_eave, d * 0.28, mat)
    _local_box(mesh, place, -hw * 0.72, hw * 0.72, 0.0, d * 0.78, z_eave, z_neck, mat, skip_back=True, skip_bot=True, skip_top=True)

    # Curved square pavilion roof behind the peacock fan
    dh = z_dome - z_neck
    vm = d * 0.46
    vr = d * 0.52
    prof_vz = [
        (vm + vr * 0.90, z_neck),
        (0.0, z_neck),
        (0.0, z_neck + dh * 0.76),
        (vm - vr * 0.16, z_dome),
        (vm + vr * 0.22, z_dome),
        (vm + vr * 0.82, z_neck + dh * 0.72),
        (vm + vr * 1.02, z_neck + dh * 0.30),
    ]
    _local_extrude_u(mesh, place, -hw * 0.90, hw * 0.90, prof_vz, mat, cap_ends=True)

    fan_w = min(w * 0.94, h * 0.96)
    fan_d = max(0.11, d * 0.32)
    z_fan = z_eave + 0.025 + h * 0.02
    _peacock_fan(mesh, lambda du, dv, dz: place(du, vm + vr * 0.82 + dv, z_fan + dz), fan_w, fan_d, mat, lod=lod)

    pt = place(0.0, vm, z_dome)
    _stupi(mesh, pt[0], pt[1], pt[2], max(0.10, z_top - z_dome), max(0.04, hw * 0.20), mat, n=6 if lod != "simple" else 4)


def shrine_sala(mesh, place, w, d, h, mat, lod):
    """S: oblong barrel-vaulted sala seen side-on — recessed body, bold eave, curved roof,
    topped ON THE ROOF with a wide low solid peacock-tail fan!
    """
    hw = w * 0.5
    z_base = h * 0.08
    z_body = h * 0.36
    z_eave = h * 0.49
    z_neck = h * 0.54
    z_vault = h * 0.82
    z_top = h

    _local_box(mesh, place, -hw * 1.02, hw * 1.02, 0.0, d * 1.02, -0.04, z_base, mat, skip_back=True, skip_bot=True)
    if lod in ("rich", "med"):
        _local_box(mesh, place, -hw * 0.94, hw * 0.94, 0.0, d * 0.76, z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)
        pw = w * 0.095
        for f in (-0.40, -0.15, 0.15, 0.40):
            _local_box(mesh, place, f * w - pw * 0.5, f * w + pw * 0.5, d * 0.74, d * 0.98,
                       z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)
    else:
        _local_box(mesh, place, -hw * 0.94, hw * 0.94, 0.0, d * 0.92, z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)

    _local_kapota(mesh, place, hw * 0.94, 0.0, d * 0.92, z_body, z_eave, d * 0.28, mat)
    _local_box(mesh, place, -hw * 0.86, hw * 0.86, 0.0, d * 0.78, z_eave, z_neck, mat, skip_back=True, skip_bot=True, skip_top=True)

    vh = z_vault - z_neck
    vm = d * 0.44
    vr = d * 0.56
    if lod != "simple":
        prof_vz = [
            (vm + vr * 0.88, z_neck),
            (0.0, z_neck),
            (0.0, z_neck + vh * 0.74),
            (vm - vr * 0.24, z_vault),
            (vm + vr * 0.22, z_vault),
            (vm + vr * 0.76, z_neck + vh * 0.76),
            (vm + vr * 1.02, z_neck + vh * 0.32),
        ]
    else:
        prof_vz = [
            (vm + vr * 0.90, z_neck),
            (0.0, z_neck),
            (0.0, z_neck + vh * 0.80),
            (vm + vr * 0.18, z_vault),
            (vm + vr * 0.82, z_neck + vh * 0.68),
            (vm + vr * 1.00, z_neck + vh * 0.26),
        ]
    _local_extrude_u(mesh, place, -hw * 0.94, hw * 0.94, prof_vz, mat, cap_ends=True)

    # Wide, low solid peacock-tail fan sitting ON TOP OF THE PAVILION ROOF (never on its wall!)
    fan_w = min(w * 0.88, h * 1.06)
    fan_d = max(0.11, d * 0.34)
    z_fan = z_eave + 0.025 + h * 0.04
    _peacock_fan(mesh, lambda du, dv, dz: place(du, vm + vr * 0.82 + dv, z_fan + dz), fan_w, fan_d, mat, lod=lod)

    fin_h = max(0.12, z_top - z_vault)
    if lod in ("rich", "med"):
        for fu in (-0.34 * w, 0.34 * w):
            pt = place(fu, vm, z_vault)
            _stupi(mesh, pt[0], pt[1], pt[2], fin_h * 0.78, max(0.036, d * 0.11), mat, n=6)


def shrine_panjara(mesh, place, w, d, h, mat, lod, hero=False):
    """P: end-on apsidal panjara topped on its roof with a bold wide, low solid peacock-tail fan."""
    hw = w * 0.5
    nw = hw * 0.70
    z_base = h * 0.08
    z_body = h * 0.36
    z_eave = h * 0.47
    z_vault = h * 0.80

    _local_box(mesh, place, -nw * 1.06, nw * 1.06, 0.0, d * 1.00, -0.04, z_base, mat, skip_back=True, skip_bot=True)
    if lod in ("rich", "med"):
        _local_box(mesh, place, -nw + 0.018, nw - 0.018, 0.0, d * 0.74, z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)
        pw = nw * 0.40
        _local_box(mesh, place, -nw, -nw + pw, d * 0.72, d * 0.96, z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)
        _local_box(mesh, place, nw - pw, nw, d * 0.72, d * 0.96, z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)
    else:
        _local_box(mesh, place, -nw, nw, 0.0, d * 0.92, z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)

    _local_kapota(mesh, place, nw * 1.08, 0.0, d * 0.90, z_body, z_eave, d * 0.26, mat)

    vh = z_vault - z_eave
    arch_uz = [
        (-hw * 0.76, z_eave),
        (hw * 0.76, z_eave),
        (hw * 0.84, z_eave + vh * 0.40),
        (hw * 0.62, z_eave + vh * 0.78),
        (hw * 0.24, z_vault),
        (-hw * 0.24, z_vault),
        (-hw * 0.62, z_eave + vh * 0.78),
        (-hw * 0.84, z_eave + vh * 0.40),
    ]
    _local_extrude_v(mesh, place, 0.0, d * 0.94, arch_uz, mat, cap_front=True, cap_back=False)

    fan_w = min(w * 0.98, h * (1.28 if hero else 1.14))
    fan_d = max(0.14, d * (0.42 if hero else 0.34))
    z_fan = z_eave + 0.025
    _peacock_fan(mesh, lambda du, dv, dz: place(du, d * 0.94 + dv, z_fan + dz),
                 fan_w, fan_d, mat, lod="hero" if hero else lod)


def shrine_bhadra(mesh, place, w, d, h, tier_w, mat, lod):
    """B: wider, proudly projecting central bhadra pavilion forming the tower's central spine.
    Topped on its roof with a wide low solid peacock-tail fan (never wider than its pavilion, <= 1/4 tier width).
    """
    hw = w * 0.5
    z_base = h * 0.08
    z_body = h * 0.37
    z_eave = h * 0.50
    z_neck = h * 0.56
    z_vault = h * 0.84
    z_top = h * 1.04

    _local_box(mesh, place, -hw * 1.03, hw * 1.03, 0.0, d * 1.04, -0.04, z_base, mat, skip_back=True, skip_bot=True)
    if lod in ("rich", "med"):
        _local_box(mesh, place, -hw * 0.96, hw * 0.96, 0.0, d * 0.70, z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)
        pw = w * 0.10
        for f in (-0.41, -0.19, 0.19, 0.41):
            _local_box(mesh, place, f * w - pw * 0.5, f * w + pw * 0.5, d * 0.68, d * 1.00,
                       z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)
    else:
        _local_box(mesh, place, -hw * 0.96, hw * 0.96, 0.0, d * 0.94, z_base, z_body, mat, skip_back=True, skip_bot=True, skip_top=True)

    _local_kapota(mesh, place, hw * 0.96, 0.0, d * 0.96, z_body, z_eave, d * 0.30, mat)
    _local_box(mesh, place, -hw * 0.88, hw * 0.88, 0.0, d * 0.80, z_eave, z_neck, mat, skip_back=True, skip_bot=True, skip_top=True)

    vh = z_vault - z_neck
    vm = d * 0.46
    vr = d * 0.58
    prof_vz = [
        (vm + vr * 0.88, z_neck),
        (0.0, z_neck),
        (0.0, z_neck + vh * 0.74),
        (vm - vr * 0.22, z_vault),
        (vm + vr * 0.22, z_vault),
        (vm + vr * 0.76, z_neck + vh * 0.74),
        (vm + vr * 1.02, z_neck + vh * 0.32),
    ]
    _local_extrude_u(mesh, place, -hw * 0.95, hw * 0.95, prof_vz, mat, cap_ends=True)

    fan_w = min(w * 0.92, tier_w * 0.25, h * 1.16)
    fan_d = max(0.14, d * 0.38)
    z_fan = z_eave + 0.025 + h * 0.03
    _peacock_fan(mesh, lambda du, dv, dz: place(du, vm + vr * 0.84 + dv, z_fan + dz), fan_w, fan_d, mat, lod=lod)

    fin_h = max(0.12, z_top - z_vault)
    if lod in ("rich", "med"):
        for fu in (-0.36 * w, 0.36 * w):
            pt = place(fu, vm, z_vault)
            _stupi(mesh, pt[0], pt[1], pt[2], fin_h * 0.72, max(0.038, d * 0.11), mat, n=6)


def shrine_tier1_hatch(mesh, place, w, d, h, mat, dark_mat):
    """Tier 1 central bhadra hero (tower-tier.jpg):
    - Uniform dark rectangular central window/hatch framed by monumental pilasters & bold projecting cornice hood
    - Left & right: sloping tiled roofs covered in overlapping raised diamond/scale tiles,
      wide low peacock-tail relief on each roof, large outward-sweeping feathered leaf scrolls at outer ends,
      and small seated figures both under the eave and perched above the sloping roof!
    """
    hw = w * 0.5
    hatch_hw = 0.58
    z_sill = 0.42
    z_h_top = 2.06
    z_frame_top = 2.74
    z_corn_top = 3.48

    _local_box(mesh, place, -hw, hw, 0.0, d * 1.14, -0.04, z_sill, mat, skip_back=True, skip_bot=True)

    # Uniformly dark recessed hatch cavity (dark back + thin dark floor lining so sun doesn't brighten lower half!)
    v_frame = d * 1.08
    v_recess = d * 0.12
    _local_box(mesh, place, -hatch_hw + 0.015, hatch_hw - 0.015, 0.0, v_recess, z_sill + 0.015, z_h_top - 0.015, dark_mat, skip_back=True)
    _local_box(mesh, place, -hatch_hw + 0.018, hatch_hw - 0.018, v_recess + 0.015, v_frame - 0.12,
               z_sill + 0.015, z_sill + 0.045, dark_mat, skip_back=True, skip_bot=True)
    # Thick flanking jamb piers + lintel
    _local_box(mesh, place, -1.40, -hatch_hw, 0.0, v_frame, z_sill, z_frame_top, mat, skip_back=True, skip_bot=True)
    _local_box(mesh, place, hatch_hw, 1.40, 0.0, v_frame, z_sill, z_frame_top, mat, skip_back=True, skip_bot=True)
    _local_box(mesh, place, -hatch_hw + 0.015, hatch_hw - 0.015, 0.0, v_frame - 0.02, z_h_top, z_frame_top, mat, skip_back=True)

    # Projecting square pilasters + stepped bracket capitals flanking the hatch
    for sx in (-1, 1):
        pu = sx * 1.04
        _local_box(mesh, place, pu - 0.22, pu + 0.22, v_frame - 0.02, v_frame + 0.24, z_sill + 0.02, z_frame_top - 0.36, mat, skip_back=True)
        _local_box(mesh, place, pu - 0.42, pu + 0.42, v_frame - 0.02, v_frame + 0.36, z_frame_top - 0.36, z_frame_top - 0.015, mat, skip_back=True)

    # Bold projecting central cornice hood over the hatch + two small wide low peacock fans on its lip
    _local_kapota(mesh, place, 1.66, 0.0, v_frame + 0.16, z_frame_top, z_corn_top, 0.46, mat)
    _local_box(mesh, place, -1.62, 1.62, 0.0, v_frame + 0.18, z_corn_top, h, mat, skip_back=True, skip_bot=True)
    for sx in (-1, 1):
        _peacock_fan(mesh, lambda du, dv, dz, _sx=sx: place(_sx * 1.06 + du, v_frame + 0.56 + dv, z_frame_top + 0.20 + dz),
                     0.98, 0.20, mat, lod="med")

    # Flanking Tier 1-2 side wings beside the window (tower-tier.jpg)
    wing_w = hw - 1.44
    if wing_w > 0.6:
        for sx in (-1, 1):
            u_in = sx * 1.44
            u_out = sx * hw
            ua, ub = sorted((u_in, u_out))
            um = 0.5 * (ua + ub)
            _local_box(mesh, place, ua, ub, 0.0, d * 0.78, z_sill, 1.84, mat, skip_back=True, skip_bot=True, skip_top=True)

            # Small seated figure under the sloping roof eave + smaller companion beside it
            fig_u = u_out - sx * min(0.58, wing_w * 0.28)
            _seated_figure(mesh, lambda du, dv, dz, _fu=fig_u: place(_fu + du, d * 0.78 + dv, z_sill + 0.04 + dz),
                           1.36, mat, arms_up=True, rich=False)
            comp_u = u_in + sx * min(0.62, wing_w * 0.26)
            _seated_figure(mesh, lambda du, dv, dz, _cu=comp_u: place(_cu + du, d * 0.78 + dv, z_sill + 0.06 + dz),
                           0.92, mat, arms_up=False, rich=False)

            # Sloping roof left/right of the central cornice (z = 1.84..3.04)
            v_top_slope = d * 0.26
            v_bot_slope = d * 1.28
            z_bot_slope = 1.84
            z_top_slope = 3.04
            prof_vz = [
                (v_bot_slope, z_bot_slope),
                (0.0, z_bot_slope),
                (0.0, z_top_slope),
                (v_top_slope, z_top_slope),
            ]
            _local_extrude_u(mesh, place, ua, ub, prof_vz, mat, cap_ends=True)

            # Snugly overlapping shallow raised diamond/scale tile pattern across the sloping roof!
            dv_sl = v_bot_slope - v_top_slope
            dz_sl = z_bot_slope - z_top_slope
            sl_len = math.hypot(dv_sl, dz_sl)
            nv, nz = -dz_sl / sl_len, dv_sl / sl_len
            n_rows, n_cols = 5, 7
            u_pad = 0.14
            u_span = max(0.4, (ub - ua) - 2.0 * u_pad)
            du_cell = u_span / n_cols
            dt_row = 0.84 / n_rows
            for r_i in range(n_rows):
                tm = 0.10 + (r_i + 0.5) * dt_row
                t0 = max(0.04, tm - dt_row * 0.62)
                t1 = min(0.96, tm + dt_row * 0.62)
                stagger = 0.5 if (r_i % 2 == 1) else 0.0
                for c_i in range(n_cols - (1 if stagger > 0 else 0)):
                    uc = ua + u_pad + (c_i + 0.5 + stagger) * du_cell
                    vc0 = v_top_slope + dv_sl * t0 + nv * 0.014
                    zc0 = z_top_slope + dz_sl * t0 + nz * 0.014
                    vc1 = v_top_slope + dv_sl * t1 + nv * 0.014
                    zc1 = z_top_slope + dz_sl * t1 + nz * 0.014
                    vcm = v_top_slope + dv_sl * tm + nv * 0.014
                    zcm = z_top_slope + dz_sl * tm + nz * 0.014
                    vpk = v_top_slope + dv_sl * tm + nv * 0.048
                    zpk = z_top_slope + dz_sl * tm + nz * 0.048
                    hu = du_cell * 0.54
                    p_top = place(uc, vc0, zc0)
                    p_bot = place(uc, vc1, zc1)
                    p_lft = place(uc - hu, vcm, zcm)
                    p_rgt = place(uc + hu, vcm, zcm)
                    p_pk = place(uc, vpk, zpk)
                    mesh.indexed([p_pk, p_bot, p_rgt, p_top, p_lft],
                                 [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)], mat, smooth=False)

            # Wide low solid peacock-tail fan motif nestled on the lower edge of the sloping wing roof
            wing_fan_w = min(1.56, wing_w * 0.74)
            _peacock_fan(mesh, lambda du, dv, dz, _um=um: place(_um + du, v_bot_slope - 0.14 + dv, z_bot_slope + 0.06 + dz),
                         wing_fan_w, 0.26, mat, lod="rich")

            # Large organic outward-sweeping feathered leaf scroll at the outer end of the sloping roof!
            scroll_u = u_out - sx * 0.06
            _sweeping_leaf_scroll(
                mesh,
                lambda du, dv, dz, _su=scroll_u: place(_su + du, dv, dz),
                sx, d * 0.34, v_bot_slope + 0.06, 1.86, 3.68, 0.36, mat,
            )

            # Small seated figure perched ABOVE the sloping roof flanking the central projecting cornice!
            top_fig_u = um - sx * 0.18
            _seated_figure(mesh, lambda du, dv, dz, _tfu=top_fig_u: place(_tfu + du, d * 0.36 + dv, z_top_slope + 0.02 + dz),
                           1.14, mat, arms_up=False, rich=False)


def shrine_tier2_mahanasika(mesh, place, w, d, h, tier_w, mat):
    """Tier 2 central bhadra hero (tower-tier.jpg, S/W/N faces):
    Pavilion roof topped with ONE SOLID wide, low kidney / peacock-tail fan (~1.96:1, ~1/4 of tier width,
    NOT wider than its own pavilion), covered in concentric rows of small round leaf bumps around a small
    central boss + twin-eyed lion face on top. NO hole and NO separate arch inside!
    """
    hw = w * 0.5
    z_ped = h * 0.24
    z_corn = h * 0.38

    _local_box(mesh, place, -hw * 0.90, hw * 0.90, 0.0, d * 0.96, -0.04, z_ped, mat, skip_back=True, skip_bot=True, skip_top=True)
    _local_kapota(mesh, place, hw * 0.92, 0.0, d * 0.96, z_ped, z_corn, d * 0.28, mat)

    # Strictly <= pavilion width and ~1/4 of tier width (~4.65 m on Tier 2's 21.74 m face)
    fan_w = min(w * 0.96, tier_w * 0.235)
    h_fan = fan_w / 1.96
    fan_d = max(0.56, d * 0.54)

    # Solid curved barrel backing directly behind the fan (starts at z_corn, fan starts 3 cm higher -> 0 coplanar!)
    fhw = fan_w * 0.5
    hood_uz = [
        (-fhw * 0.72, z_corn),
        (fhw * 0.72, z_corn),
        (fhw * 0.82, z_corn + h_fan * 0.34),
        (fhw * 0.64, z_corn + h_fan * 0.74),
        (fhw * 0.24, z_corn + h_fan * 0.94),
        (-fhw * 0.24, z_corn + h_fan * 0.94),
        (-fhw * 0.64, z_corn + h_fan * 0.74),
        (-fhw * 0.82, z_corn + h_fan * 0.34),
    ]
    _local_extrude_v(mesh, place, 0.0, d * 1.06, hood_uz, mat, cap_front=True, cap_back=False)

    # Flanking scrolled cheek fins tucked neatly beside the lower cornice
    for sx in (-1, 1):
        _sweeping_leaf_scroll(
            mesh,
            lambda du, dv, dz, _sx=sx: place(_sx * (hw * 0.94) + du, dv, dz),
            sx, d * 0.26, d * 1.02, 0.02, z_corn + h_fan * 0.48, 0.26, mat,
        )

    # Hero SOLID wide low peacock-tail fan sitting cleanly 3 cm above cornice ledge!
    _peacock_fan(
        mesh,
        lambda du, dv, dz: place(du, d * 1.06 + dv, z_corn + 0.032 + dz),
        fan_w, fan_d, mat, lod="hero", aspect=1.96,
    )


def _tier1_harantara_nandi(mesh, place, u, v, z, mat):
    """Compact couchant Nandi silhouette perched on Tier 1 harantara between K and P."""
    _local_box(mesh, place, u - 0.36, u + 0.36, v, v + 0.46, z, z + 0.36, mat, skip_bot=True)
    _local_box(mesh, place, u - 0.16, u + 0.16, v + 0.10, v + 0.38, z + 0.36, z + 0.52, mat, skip_bot=True)
    _local_box(mesh, place, u - 0.14, u + 0.14, v + 0.38, v + 0.62, z + 0.26, z + 0.60, mat)


# ---------------------------------------------------------------------------
# SPECIAL EAST FACE (Tiers 2-4): ONE SWELLING PLASTERED GABLE MASS
# Seen from Nandi right above the orange ardhamandapa shukanasa (z = 27.11):
#   - Curved domed swelling plastered mass (shoulders slope smoothly down from
#     the central deity shrine toward the outer corners, matching east_tiers_crop.png!)
#   - Very large solid peacock-tail horseshoe arch at center + outward-sweeping leaf scrolls
#   - Framed central shrine with a large seated deity + 2 standing attendants directly above
#   - Two horizontal rows of crisp full-body standing figures on both plastered shoulders
# ---------------------------------------------------------------------------

def _build_east_tiers23_gable(mesh, tier_info):
    """Build the East (+X) Tiers 2-4 swelling plastered gable mass (east-front-nandi-view-tiers.jpg)."""
    z_t2, h_t2, half_t2 = tier_info[1]   # 24.42..27.42, half=10.87
    z_t3, h_t3, half_t3 = tier_info[2]   # 27.42..30.12, half=10.10
    z_t4, h_t4, half_t4 = tier_info[3]   # 30.12..32.62, half=9.40

    z_a = 27.14  # 3 cm clear above ardhamandapa upper roof (z = 27.11)
    z_c = 32.56  # right below Tier 5 (z = 32.62)

    def gable_z_top(y):
        """Curved dome-gable upper silhouette: peaks at center (z=32.56), slopes down smoothly at flanks!"""
        s = min(1.0, abs(y) / 8.35)
        if s < 0.26:
            return z_c
        u = (s - 0.26) / 0.74
        return z_c - 3.35 * (u ** 1.45)

    def swell_x(y, z):
        """Front X coordinate of the swelling plastered gable mass at (y, z)."""
        t = max(0.0, min(1.0, (z - z_a) / (z_c - z_a)))
        w_half = 8.40 * (1.0 - t) + 6.40 * t
        s = min(1.0, abs(y) / max(0.1, w_half))
        x_edge = (half_t2 + 0.08) * (1.0 - t) + (half_t4 + 0.04) * t
        belly = (3.85 * (1.0 - 0.72 * t)) * math.cos(s * math.pi * 0.5) ** 0.80
        return x_edge + belly

    # 1. Curved dome-shouldered swelling plastered gable mass (NO flat trapezoidal shelf!)
    n_u = 18
    n_v = 6
    rings = []
    for iv in range(n_v):
        fv = iv / (n_v - 1)
        xb = half_t2 - 0.55 - 0.90 * fv
        wh = 8.35 - 0.55 * fv
        ring = []
        for k in range(n_u + 1):
            y = -wh + (2.0 * wh) * k / n_u
            zt = gable_z_top(y)
            zl = z_a + (zt - z_a) * fv
            ring.append((swell_x(y, zl), y, zl))
        # Back corners at same elevation as ends
        z_end = z_a + (gable_z_top(wh) - z_a) * fv
        ring.append((xb, wh, z_end))
        ring.append((xb, -wh, z_end))
        rings.append(ring)

    ring_len = len(rings[0])
    m_verts = [pt for r in rings for pt in r]
    m_faces = []
    for r_i in range(len(rings) - 1):
        b0 = r_i * ring_len
        b1 = (r_i + 1) * ring_len
        for k in range(ring_len):
            kn = (k + 1) % ring_len
            m_faces.append((b0 + k, b0 + kn, b1 + kn, b1 + k))
    mesh.indexed(m_verts, m_faces, SHUKA_WALL, smooth=True)
    mesh.poly(rings[-1], SHUKA_WALL)
    mesh.poly(rings[0][::-1], SHUKA_WALL)

    # Curved upper shoulder coping ridge (gives crisp shadow & sculpted edge along the sloping dome flanks!)
    for k in range(n_u):
        y0 = -7.80 + 15.60 * k / n_u
        y1 = -7.80 + 15.60 * (k + 1) / n_u
        z0 = gable_z_top(y0)
        z1 = gable_z_top(y1)
        x0 = swell_x(y0, z0)
        x1 = swell_x(y1, z1)
        mesh.poly([(x0 - 0.05, y0, z0 - 0.16), (x1 - 0.05, y1, z1 - 0.16),
                   (x1 + 0.24, y1, z1 + 0.04), (x0 + 0.24, y0, z0 + 0.04)], SHUKA_TRIM)

    # Outer Tier 2 plastered shoulder skirts on south & north flanks (|y| = 5.96..8.45, z = 24.45..27.12)
    for sy in (-1, 1):
        ya, yb = sorted((sy * 5.96, sy * 8.45))
        mesh.box(half_t2 - 0.50, half_t2 + 1.02, ya, yb, z_t2 + 0.03, z_a - 0.02, SHUKA_WALL)
        for ky in (sy * 6.55, sy * 7.65):
            _seated_figure(mesh, lambda du, dv, dz, _ky=ky: (half_t2 + 1.04 + dv, _ky + du, z_t2 + 0.85 + dz),
                           1.18, SHUKA_TRIM, arms_up=False, rich=False)

    # Horizontal plastered band mouldings at lower ledge (z=27.5) and mid-belt (z=30.0) across flanks
    for z_band, y_lim in ((z_a + 0.36, 8.15), (29.96, 6.20)):
        n_b = 14
        for k in range(n_b):
            y0 = -y_lim + (2.0 * y_lim) * k / n_b
            y1 = -y_lim + (2.0 * y_lim) * (k + 1) / n_b
            x0 = swell_x(y0, z_band)
            x1 = swell_x(y1, z_band)
            mesh.poly([(x0 - 0.05, y0, z_band - 0.18), (x1 - 0.05, y1, z_band - 0.18),
                       (x1 + 0.32, y1, z_band + 0.06), (x0 + 0.32, y0, z_band + 0.06)], SHUKA_TRIM)

    # 2. VERY LARGE SOLID PEACOCK-TAIL HORSESHOE ARCH at center (z = 27.42 .. 30.05)
    x_arch = swell_x(0.0, 28.4)
    arch_w = 4.70
    arch_d = 0.88
    _peacock_fan(
        mesh,
        lambda du, dv, dz: (x_arch - 0.10 + dv, du, 27.42 + dz),
        arch_w, arch_d, SHUKA_TRIM, lod="hero", aspect=1.90,
    )
    # Graceful outward-flaring makara/leaf scroll wings flanking the giant East arch!
    for sy in (-1, 1):
        _sweeping_leaf_scroll(
            mesh,
            lambda du, dv, dz, _sy=sy: (x_arch - 0.88 + dv, _sy * 2.46 + du, dz),
            sy, 0.0, 0.96, 27.32, 29.55, 0.44, SHUKA_TRIM,
        )
    # Small seated figure right at the foot of the giant arch (visible above the orange window!)
    _seated_figure(
        mesh,
        lambda du, dv, dz: (x_arch + 0.56 + dv, du, 27.20 + dz),
        1.22, SHUKA_TRIM, arms_up=False, rich=False,
    )

    # 3. FRAMED CENTRAL SHRINE WITH LARGE SEATED DEITY DIRECTLY ABOVE THE ARCH (z = 30.08 .. 33.25)
    x_shrine = swell_x(0.0, 31.1)
    sh_place = _face_place(0, 0.0, x_shrine - 0.55, 30.05)
    frame_uz = [
        (-2.15, 0.0),
        (2.15, 0.0),
        (2.18, 1.65),
        (1.78, 2.38),
        (1.12, 2.86),
        (0.45, 3.08),
        (0.0, 3.24),
        (-0.45, 3.08),
        (-1.12, 2.86),
        (-1.78, 2.38),
        (-2.18, 1.65),
    ]
    _local_extrude_v(mesh, sh_place, 0.0, 0.78, frame_uz, SHUKA_TRIM, cap_front=True, cap_back=False)
    for k in range(11):
        a = math.radians(15.0 + 150.0 * k / 10.0)
        bu = math.cos(a) * 1.98
        bz = 1.42 + math.sin(a) * 1.68
        _bump(mesh, sh_place, bu, 0.76, bz, 0.20, 0.28, 0.20, SHUKA_TRIM, segs=6)
    _bump(mesh, sh_place, -0.26, 0.74, 3.16, 0.22, 0.34, 0.22, SHUKA_TRIM, segs=6)
    _bump(mesh, sh_place, +0.26, 0.74, 3.16, 0.22, 0.34, 0.22, SHUKA_TRIM, segs=6)
    for su in (-1.92, -0.96, 0.96, 1.92):
        _local_box(mesh, sh_place, su - 0.14, su + 0.14, 0.74, 1.08, 0.08, 2.15, SHUKA_TRIM, skip_back=True)

    # LARGE SEATED CENTRAL DEITY inside the framed shrine
    _seated_figure(
        mesh,
        lambda du, dv, dz: sh_place(du, 0.80 + dv, 0.12 + dz),
        2.48, SHUKA_TRIM, arms_up=False, rich=True,
    )
    # Two small standing attendants inside the flanking sub-niches
    for su in (-1.44, 1.44):
        figures.add(
            mesh, "deity_slim",
            lambda du, dv, dz, _su=su: sh_place(_su + du, 0.82 + dv, 0.14 + dz),
            1.48, SHUKA_TRIM, detail="far",
        )

    # 4. TWO HORIZONTAL ROWS OF FULL-BODY STANDING FIGURES ON BOTH CURVED PLASTERED SHOULDERS!
    lower_ys = (-6.85, -5.70, -4.55, -3.45, 3.45, 4.55, 5.70, 6.85)
    for idx, fy in enumerate(lower_ys):
        xf_feet = swell_x(fy, 27.55)
        fig_name = "deity_four_arm" if (idx % 2 == 1) else "deity_slim"
        fig_h = 2.02 if abs(fy) < 5.2 else 1.78
        p_fig = _face_place(0, fy, xf_feet + 0.10, 27.56)
        _local_box(mesh, p_fig, -0.36, 0.36, -0.55, 0.42, -0.22, 0.0, SHUKA_TRIM, skip_back=True)
        figures.add(mesh, fig_name, p_fig, fig_h, SHUKA_TRIM, detail="far")

    upper_ys = (-4.95, -3.92, -2.90, 2.90, 3.92, 4.95)
    for idx, fy in enumerate(upper_ys):
        xf_feet = swell_x(fy, 30.08)
        fig_name = "deity_slim" if (idx % 2 == 0) else "deity_four_arm"
        fig_h = 1.62 if abs(fy) < 4.4 else 1.40
        p_fig = _face_place(0, fy, xf_feet + 0.12, 30.08)
        _local_box(mesh, p_fig, -0.32, 0.32, -0.50, 0.38, -0.18, 0.0, SHUKA_TRIM, skip_back=True)
        figures.add(mesh, fig_name, p_fig, fig_h, SHUKA_TRIM, detail="far")


# ---------------------------------------------------------------------------
# CORE BUILD
# ---------------------------------------------------------------------------

def _build_hollow_shaft(m, profile, base, cap_z, circle_from):
    """Exact inner corbelled hollow shaft — shared verbatim by both vis and col."""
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
        m.loft(ring, a, ring, b, STONE, inward=True)
        if last is not None:
            annulus(m, ring, last, a, STONE, up=False)
        last = ring
    m.cap(last, cap_z, DARK, up=False)


def _build_collision_mesh(outer, profile, base, cap_z, cap_top, circle_from):
    """Exact original simple stepped collision mesh + hollow shaft (unchanged contract!)."""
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
    m.cap(prev[0], cap_top, STONE)
    _build_hollow_shaft(m, profile, base, cap_z, circle_from)
    return m


def _build_tier_core_vis(m, tier_info, profile, base, cap_z, cap_top, cap_half, circle_from):
    """Detailed watertight visible core of the 13 tiers in natural carved granite:
    recessed harantara parapet, recessed inner pilastered wall, and curved overhanging kapota cornice.
    """
    rings_seq = []
    pilaster_specs = []

    t0_half = tier_info[0][2]
    rings_seq.append((base, t0_half, STONE))

    for i, (z0, h, half) in enumerate(tier_info):
        z1 = z0 + h
        next_half = tier_info[i + 1][2] if i + 1 < len(tier_info) else cap_half
        setback = max(0.38, half - next_half)

        if z0 >= cap_z - 0.02:
            break

        z_plinth = z0 + min(0.16, h * 0.07)
        hara_h = max(next_half + 0.05, half - min(0.72, setback * 0.68))
        z_hara = z0 + h * 0.30
        wall_h = max(next_half - 0.16, half - setback * 0.96)
        z_kap0 = z0 + h * 0.72
        z_kap1 = z0 + h * 0.79
        z_kap2 = z0 + h * 0.87
        z_kap3 = z0 + h * 0.92
        corn_over = min(0.36, setback * 0.46)
        corn_h = next_half + corn_over

        def push(z_val, hw_val, mat_val):
            rings_seq.append((min(z_val, cap_z), hw_val, mat_val))

        push(z0, half, STONE)
        push(z_plinth, half, STONE)
        push(z_plinth, hara_h, STONE)
        push(z_hara, hara_h, STONE)
        push(z_hara, wall_h, STONE)
        push(z_kap0, wall_h, STONE)
        push(z_kap1, wall_h + (corn_h - wall_h) * 0.68, STONE)
        push(z_kap2, corn_h, STONE)
        push(z_kap3, corn_h - 0.05, STONE)
        push(z_kap3, next_half + 0.03, STONE)
        push(z1, next_half + 0.03, STONE)

        if z_kap0 < cap_z - 0.15:
            n_pil = 8 if i < 4 else (6 if i < 8 else 4)
            pilaster_specs.append((z_hara + 0.02, min(z_kap0 - 0.02, cap_z - 0.05), wall_h, n_pil, i))

    # Capstone slab (cap_z .. cap_top, exact measured cap_half = 3.885 m)
    rings_seq.append((cap_z, cap_half - 0.14, STONE))
    rings_seq.append((cap_z + (cap_top - cap_z) * 0.35, cap_half, STONE))
    rings_seq.append((cap_top, cap_half, STONE))

    first_z, first_h, _ = rings_seq[0]
    first_ring = square(first_h)
    annulus(m, square(rounded_half(profile, base)), first_ring, base, STONE, up=False)

    prev_z, prev_h, prev_ring = first_z, first_h, first_ring
    for z_cur, h_cur, mat_cur in rings_seq[1:]:
        if abs(z_cur - prev_z) < 1e-4 and abs(h_cur - prev_h) < 1e-4:
            continue
        ring = square(h_cur)
        if abs(z_cur - prev_z) < 1e-4:
            step_face(m, prev_ring, prev_h, ring, h_cur, z_cur, mat_cur)
        else:
            m.loft(prev_ring, prev_z, ring, z_cur, mat_cur)
        prev_z, prev_h, prev_ring = z_cur, h_cur, ring

    m.cap(prev_ring, cap_top, STONE)

    # Short wall pilasters on each tier's recessed inner wall
    for za, zb, wall_h, n_pil, ti in pilaster_specs:
        if zb - za < 0.18:
            continue
        pw = 0.24 if ti < 4 else (0.18 if ti < 8 else 0.14)
        pd = 0.12 if ti < 8 else 0.09
        span = wall_h * 0.74
        for fi in range(4):
            if fi == 0 and ti < 4:
                continue
            place = _face_place(fi, 0.0, wall_h, za)
            for k in range(n_pil):
                u = -span + (2.0 * span) * (k + 0.5) / n_pil
                _local_box(m, place, u - pw * 0.5, u + pw * 0.5, 0.0, pd, 0.0, zb - za, STONE, skip_back=True)

    _build_hollow_shaft(m, profile, base, cap_z, circle_from)


def _build_all_shrines(m, tier_info, cap_z):
    """Build the full hara shrine strings on all 13 tiers + special East Tiers 2-4 plastered gable mass."""
    for i, (z0, h, half) in enumerate(tier_info):
        if z0 + h * 0.55 > cap_z - 0.10:
            break
        lod = "rich" if i < 4 else ("med" if i < 8 else "simple")
        pattern = TIER_PATTERNS[i]
        next_half = tier_info[i + 1][2] if i + 1 < len(tier_info) else 3.885
        setback = max(0.38, half - next_half)
        tier_w = half * 2.0

        z_sh = z0 + min(0.16, h * 0.07)
        sh_h = h * (0.98 if i == 0 else (0.95 if i < 8 else 0.92))
        if z_sh + sh_h > cap_z + 0.22:
            sh_h = max(0.6, cap_z + 0.18 - z_sh)

        # Corner Kuta (K): sits cleanly flush on the tier plinth (no overhanging sky slits!)
        k_w = max(1.16, min(3.12, half * (0.260 if i == 0 else (0.224 if i < 8 else 0.272))))
        k_outer = half + (0.04 if i == 0 else 0.02)
        k_center = k_outer - k_w * 0.50

        corners = [
            (k_center, k_center, (0, 1)),
            (-k_center, k_center, (1, 2)),
            (-k_center, -k_center, (2, 3)),
            (k_center, -k_center, (3, 0)),
        ]
        for cx_k, cy_k, exp in corners:
            shrine_kuta(m, cx_k, cy_k, z_sh, k_w, sh_h, STONE, lod, exp, is_tier1_corner=(i == 0))

        inner_pat = pattern[1:-1]
        u_avail = 2.0 * (k_center - k_w * 0.50)
        gap_frac = 0.08 if i < 4 else (0.065 if i < 8 else 0.075)
        weights = [SLOT_WEIGHT[kind] for kind in inner_pat]
        total_w = sum(weights)
        n_slots = len(inner_pat)
        gap_u = (u_avail * gap_frac) / (n_slots + 1)
        usable_u = u_avail - gap_u * (n_slots + 1)

        cursor = -u_avail * 0.5 + gap_u
        slots = []
        for kind, wt in zip(inner_pat, weights):
            sw = usable_u * (wt / total_w)
            slots.append((cursor + sw * 0.5, sw, kind))
            cursor += sw + gap_u

        base_depth = max(0.50, min(1.18, setback * 0.88 + 0.18))
        v_back = half - base_depth

        for fi in range(4):
            if fi == 0 and i < 4:
                continue

            for su, sw, kind in slots:
                if kind == "K_s":
                    ks_w = min(sw, sh_h * 0.84)
                    place = _face_place(fi, su, v_back, z_sh)
                    shrine_kuta_inline(m, place, ks_w, base_depth, sh_h * 0.94, STONE, lod)
                elif kind == "S":
                    place = _face_place(fi, su, v_back, z_sh)
                    shrine_sala(m, place, sw, base_depth, sh_h * 0.96, STONE, lod)
                elif kind == "P":
                    place = _face_place(fi, su, v_back, z_sh)
                    p_h = sh_h * (1.04 if i == 0 else 1.00)
                    shrine_panjara(m, place, sw, base_depth * 1.08, p_h, STONE, lod, hero=(i == 0))
                elif kind == "B":
                    b_proj = 0.30 if i < 4 else (0.22 if i < 9 else 0.16)
                    place = _face_place(fi, su, v_back, z_sh)
                    shrine_bhadra(m, place, sw, base_depth + b_proj, sh_h, tier_w, STONE, lod)
                elif kind == "B_HATCH":
                    place = _face_place(fi, su, v_back, z_sh)
                    shrine_tier1_hatch(m, place, sw, base_depth + 0.36, h * 0.94, STONE, DARK)
                elif kind == "B_MAHA":
                    place = _face_place(fi, su, v_back, z_sh)
                    shrine_tier2_mahanasika(m, place, sw, base_depth + 0.44, h * 1.02, tier_w, STONE)

            if i == 0 and len(slots) >= 3:
                p_left_u, p_left_w, _ = slots[0]
                p_right_u, p_right_w, _ = slots[-1]
                k_inner = k_center - k_w * 0.50
                u_l = 0.5 * (-k_inner + (p_left_u - p_left_w * 0.5))
                u_r = 0.5 * (k_inner + (p_right_u + p_right_w * 0.5))
                n_place = _face_place(fi, 0.0, half - 0.80, z0 + h * 0.30 + 0.015)
                _tier1_harantara_nandi(m, n_place, u_l, 0.0, 0.0, STONE)
                _tier1_harantara_nandi(m, n_place, u_r, 0.0, 0.0, STONE)

    _build_east_tiers23_gable(m, tier_info)


def build(ctx):
    D = ctx.D
    t = "vimana_tower"
    base = D.v("vimana_walls.wall_top_z")
    cap_top = cap_top_z(D)
    tiers = D.v(f"{t}.tiers")
    scale = (cap_top - base) / sum(x["height"] for x in tiers)
    cap_half = D.v(f"{t}.capstone_width") / 2
    profile = D.v(f"{t}.hollow.profile_z_width")
    hollow_top = D.v(f"{t}.hollow.top_z")
    circle_from = D.v(f"{t}.hollow.circle_from_z")

    # Original simple stepped outline (preserved verbatim for Part.col!)
    outer, tier_info, z = [], [], base
    for tier in tiers:
        h, half = tier["height"] * scale, tier["width"] / 2
        body = z + h * CORNICE_AT
        outer.append((z, body, half - 0.45, STONE))
        outer.append((body, body + h * 0.14, half, STONE))
        outer.append((body + h * 0.14, z + h, half - 0.65, DARK))
        tier_info.append((z, h, half))
        z += h
    cap_z = hollow_top - (D.v(f"{t}.capstone_top_z") - cap_top)
    outer = [(a, min(b, cap_z), h, m) for a, b, h, m in outer if a < cap_z - 0.02]
    outer.append((cap_z, cap_top, cap_half, STONE))

    p = ctx.part("vimana-tower", "vimana-tower", "chola", "approximate")
    vis_core = Mesh()
    _build_tier_core_vis(vis_core, tier_info, profile, base, cap_z, cap_top, cap_half, circle_from)
    p.vis.extend(vis_core)
    p.col.extend(_build_collision_mesh(outer, profile, base, cap_z, cap_top, circle_from))

    deco = ctx.part("vimana-tower-shrines", "vimana-tower", "chola", "approximate")
    shrines = Mesh()
    _build_all_shrines(shrines, tier_info, cap_z)
    deco.add(shrines, col=False)
