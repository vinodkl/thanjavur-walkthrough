"""Chola kudu (solid cornice/shrine plaque arch) carving module."""
import math


def _add_bead(verts, faces, pt, cu, cz, ang, r_rad, r_tan, v_base, v_peak, sides=6, two_ring=False):
    """Append a plump rounded bead or sculpted leaf medallion onto the solid plaque face."""
    ca, sa = math.cos(ang), math.sin(ang)
    base_idx = len(verts)
    verts.append(pt(cu + 0.08 * r_rad * ca, v_peak, cz + 0.08 * r_rad * sa))

    if two_ring:
        v_mid = v_base + 0.72 * (v_peak - v_base)
        for k in range(sides):
            phi = 2.0 * math.pi * k / sides
            cphi, sphi = math.cos(phi), math.sin(phi)
            dr = 0.58 * r_rad * (1.12 if cphi > 0 else 0.92) * cphi
            dt = 0.58 * r_tan * sphi
            verts.append(pt(cu + dr * ca - dt * sa, v_mid, cz + dr * sa + dt * ca))
        for k in range(sides):
            phi = 2.0 * math.pi * k / sides
            cphi, sphi = math.cos(phi), math.sin(phi)
            dr = r_rad * (1.15 if cphi > 0 else 0.90) * cphi
            dt = r_tan * sphi
            verts.append(pt(cu + dr * ca - dt * sa, v_base, cz + dr * sa + dt * ca))
        for k in range(sides):
            kn = (k + 1) % sides
            m0, m1 = base_idx + 1 + k, base_idx + 1 + kn
            b0, b1 = base_idx + 1 + sides + k, base_idx + 1 + sides + kn
            faces.append((base_idx, m0, m1))
            faces.append((m0, b0, b1, m1))
    else:
        for k in range(sides):
            phi = 2.0 * math.pi * k / sides
            cphi, sphi = math.cos(phi), math.sin(phi)
            dr = r_rad * (1.10 if cphi > 0 else 0.95) * cphi
            dt = r_tan * sphi
            verts.append(pt(cu + dr * ca - dt * sa, v_base, cz + dr * sa + dt * ca))
        for k in range(sides):
            kn = (k + 1) % sides
            faces.append((base_idx, base_idx + 1 + k, base_idx + 1 + kn))


def add(mesh, place, w, h, d, mat):
    """Append one symmetric solid kudu plaque within u in [-w/2, w/2], v in [0, d], z in [0, h]."""
    def pt(nu, nv, nz):
        return place(nu * w, nv * d, nz * h)

    is_large = w > 1.5

    # 1. Solid broad round-topped stone plaque (13 stations: 6 left + apex + 6 right).
    #    At z=0 (i=0, i=12), v varies smoothly (no sawtooth groove across bottom sill).
    #    6 profile rings per station:
    #      0: outer wall contact (v=0.00)
    #      1: solid plaque outer shoulder swelling out of cornice (v=0.68..0.72)
    #      2: raised rim ridge (v=0.86; rounded beads sit proudly on top)
    #      3: shallow inner groove (v=0.68)
    #      4: shallow inner concentric ring (v=0.80)
    #      5: shallow inner dish edge (v=0.66)
    cz_arc = 0.25 if is_large else 0.30
    half_rings = []

    # i=0: smooth convex solid sill resting flush on cornice (z=0)
    if is_large:
        half_rings.append([
            (-0.400, 0.00, 0.000), (-0.340, 0.66, 0.000), (-0.225, 0.72, 0.000),
            (-0.170, 0.71, 0.000), (-0.130, 0.70, 0.000), (-0.092, 0.68, 0.000),
        ])
    else:
        half_rings.append([
            (-0.500, 0.00, 0.000), (-0.430, 0.66, 0.000), (-0.340, 0.71, 0.000),
            (-0.255, 0.70, 0.000), (-0.195, 0.69, 0.000), (-0.135, 0.67, 0.000),
        ])

    # i=1..6: broad round-topped plaque shoulders (ca**0.68 keeps top wide and rounded)
    for idx in range(1, 7):
        t = (idx - 1) / 5.0
        deg = 184.0 + t * (90.0 - 184.0)
        ang = math.radians(deg)
        ca, sa = math.cos(ang), math.sin(ang)
        ca_full = math.copysign(abs(ca) ** 0.68, ca)
        sa_full = math.copysign(abs(sa) ** 0.90, sa)

        if is_large:
            u_ow = 0.500 * ca_full
            z_ow = max(0.03, cz_arc + 0.620 * sa_full)
            u_sh, z_sh = 0.455 * ca_full, max(0.05, cz_arc + 0.565 * sa_full)
            u_rm, z_rm = 0.215 * ca, max(0.05, cz_arc + 0.225 * sa)
            u_gr, z_gr = 0.170 * ca, max(0.04, cz_arc + 0.180 * sa)
            u_ir, z_ir = 0.132 * ca, max(0.03, cz_arc + 0.142 * sa)
            u_ds, z_ds = 0.095 * ca, max(0.02, cz_arc + 0.105 * sa)
            v_sh, v_rm = 0.72, 0.88
        else:
            u_ow = 0.500 * ca_full
            z_ow = max(0.03, cz_arc + 0.560 * sa_full)
            u_sh, z_sh = 0.435 * ca_full, max(0.05, cz_arc + 0.505 * sa_full)
            u_rm, z_rm = 0.335 * ca_full, max(0.06, cz_arc + 0.415 * sa_full)
            u_gr, z_gr = 0.250 * ca_full, max(0.05, cz_arc + 0.325 * sa_full)
            u_ir, z_ir = 0.190 * ca_full, max(0.04, cz_arc + 0.255 * sa_full)
            u_ds, z_ds = 0.132 * ca_full, max(0.03, cz_arc + 0.185 * sa_full)
            v_sh, v_rm = 0.70, 0.85

        half_rings.append([
            (u_ow, 0.00, z_ow),
            (u_sh, v_sh, z_sh),
            (u_rm, v_rm, z_rm),
            (u_gr, 0.67, z_gr),
            (u_ir, 0.80, z_ir),
            (u_ds, 0.66, z_ds),
        ])

    # Mirror left stations (0..5) to right (12..7)
    stations = list(half_rings)
    for st in reversed(half_rings[:-1]):
        stations.append([(-nu, nv, nz) for nu, nv, nz in st])

    # 1a. Solid plaque outer bevel (ring 0 -> ring 1)
    plaque_verts = []
    for st in stations:
        plaque_verts.append(pt(*st[0]))
        plaque_verts.append(pt(*st[1]))
    plaque_faces = []
    for i in range(len(stations) - 1):
        a0, b0 = 2 * i, 2 * i + 1
        a1, b1 = 2 * (i + 1), 2 * (i + 1) + 1
        plaque_faces.append((a0, b0, b1, a1))
    mesh.indexed(plaque_verts, plaque_faces, mat, smooth=True)

    # 1b. Shallow front relief rings (ring 1 -> ring 5)
    relief_verts = []
    for st in stations:
        for r in range(1, 6):
            relief_verts.append(pt(*st[r]))
    relief_faces = []
    for i in range(len(stations) - 1):
        for s in range(4):
            a0 = 5 * i + s
            b0 = 5 * i + s + 1
            a1 = 5 * (i + 1) + s
            b1 = 5 * (i + 1) + s + 1
            relief_faces.append((a0, b0, b1, a1))
    mesh.indexed(relief_verts, relief_faces, mat, smooth=True)

    # 2. Solid bottom cap at z=0 (facing -z)
    n_st = len(stations)
    bot_verts = [pt(0.0, 0.0, 0.0)]
    for p in stations[0]:
        bot_verts.append(pt(*p))
    for p in reversed(stations[-1]):
        bot_verts.append(pt(*p))
    bot_faces = []
    for k in range(1, len(bot_verts) - 1):
        bot_faces.append((0, k + 1, k))
    mesh.indexed(bot_verts, bot_faces, mat, smooth=False)

    # 3. Shallow inner dish (v ~ 0.66, solid stone)
    dish_verts = [pt(*st[5]) for st in stations]
    dish_center_idx = n_st
    dish_verts.append(pt(0.0, 0.65, cz_arc * 0.90))
    dish_faces = []
    for i in range(n_st - 1):
        dish_faces.append((i + 1, i, dish_center_idx))
    dish_faces.append((0, n_st - 1, dish_center_idx))
    mesh.indexed(dish_verts, dish_faces, mat, smooth=False)

    # 4. Small central flower / face boss on the shallow dish
    cz_boss = cz_arc - 0.01
    r_boss = 0.075 if is_large else 0.098
    boss_verts = [pt(0.0, 0.96, cz_boss)]
    for k in range(8):
        ang = 2.0 * math.pi * k / 8.0
        boss_verts.append(pt(0.58 * r_boss * math.cos(ang), 0.88, cz_boss + 0.60 * r_boss * math.sin(ang)))
    for k in range(8):
        ang = 2.0 * math.pi * k / 8.0
        petal = 1.05 if k % 2 == 0 else 0.95
        boss_verts.append(pt(r_boss * petal * math.cos(ang), 0.62, cz_boss + 1.04 * r_boss * petal * math.sin(ang)))
    boss_faces = []
    for k in range(8):
        kn = (k + 1) % 8
        m0, m1 = 1 + k, 1 + kn
        b0, b1 = 9 + k, 9 + kn
        boss_faces.append((0, m0, m1))
        boss_faces.append((m0, b0, b1, m1))
    mesh.indexed(boss_verts, boss_faces, mat, smooth=True)

    # 5. Small pointed leaf tip rooted cleanly into the plaque top (no gap, no big crown)
    z_top_base = 0.81 if is_large else 0.76
    tip_pts = [
        (0.000, 0.62, z_top_base),          # 0: buried cleanly inside plaque face
        (0.000, 0.82, z_top_base + 0.12),   # 1: leaf mid-rib
        (0.000, 0.28, 1.00),                # 2: small pointed leaf tip
        (-0.120, 0.54, z_top_base),         # 3: left leaf base buried in plaque
        (-0.072, 0.48, z_top_base + 0.12),  # 4: left leaf shoulder
        (-0.120, 0.00, z_top_base),         # 5: left base at wall
        (-0.080, 0.00, z_top_base + 0.12),  # 6: left shoulder at wall
        (0.000, 0.00, 1.00),                # 7: tip back at wall
    ]
    for idx in range(3, 7):
        nu, nv, nz = tip_pts[idx]
        tip_pts.append((-nu, nv, nz))
    tip_verts = [pt(*p) for p in tip_pts]
    tip_faces = [
        (0, 1, 4, 3),
        (1, 2, 4),
        (0, 8, 9, 1),
        (1, 9, 2),
        (0, 3, 5),
        (3, 4, 6, 5),
        (4, 2, 7, 6),
        (0, 10, 8),
        (8, 10, 11, 9),
        (9, 11, 7, 2),
    ]
    mesh.indexed(tip_verts, tip_faces, mat, smooth=True)

    # 6. Plump rounded beads (small) / fanning rows of rounded leaf medallions (large)
    bead_verts = []
    bead_faces = []
    if is_large:
        # Inner rim beads (11 plump rounded buttons around the central arch)
        for k in range(11):
            t = k / 10.0
            ang = math.radians(-8.0 + t * 196.0)
            cu = 0.215 * math.cos(ang)
            cz = cz_arc + 0.225 * math.sin(ang)
            if cz < 0.05:
                continue
            _add_bead(bead_verts, bead_faces, pt, cu, cz, ang, 0.032, 0.030, 0.86, 0.97, sides=6, two_ring=False)

        # Three dense fanning rows of plump 2-ring rounded leaf medallions (5-sided, 15 tris each)
        rows = [
            (0.285, 0.305, 9, 0.048, 0.044, 0.72, 1.00),
            (0.365, 0.410, 13, 0.046, 0.042, 0.68, 0.96),
            (0.440, 0.500, 17, 0.042, 0.038, 0.60, 0.88),
        ]
        for ru, rz, count, br_rad, br_tan, vb, vp in rows:
            for k in range(count):
                t = k / (count - 1)
                ang = math.radians(-10.0 + t * 200.0)
                ca, sa = math.cos(ang), math.sin(ang)
                ca_f = math.copysign(abs(ca) ** 0.70, ca)
                sa_f = math.copysign(abs(sa) ** 0.90, sa)
                cu = ru * ca_f
                cz = cz_arc + rz * sa_f
                if cz < 0.07:
                    continue
                _add_bead(bead_verts, bead_faces, pt, cu, cz, ang, br_rad, br_tan, vb, vp, sides=5, two_ring=True)
    else:
        # Small cornice kudu: 11 wide, shallow, softly rounded beads along the raised rim (no spikes)
        for k in range(11):
            t = k / 10.0
            ang = math.radians(-4.0 + t * 188.0)
            ca, sa = math.cos(ang), math.sin(ang)
            ca_f = math.copysign(abs(ca) ** 0.68, ca)
            sa_f = math.copysign(abs(sa) ** 0.90, sa)
            cu = 0.335 * ca_f
            cz = cz_arc + 0.415 * sa_f
            _add_bead(bead_verts, bead_faces, pt, cu, cz, ang, 0.044, 0.042, 0.84, 0.96, sides=6, two_ring=False)

    mesh.indexed(bead_verts, bead_faces, mat, smooth=True)
