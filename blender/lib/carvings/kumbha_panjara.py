"""Kumbha-panjara: solid stone pot-and-pillar recess relief."""
import math


def _quad_pts(place, pts):
    return [place(u, v, z) for u, v, z in pts]


def _loft_open(mesh, place, levels, mat):
    """Loft a symmetric open-back rectangular profile from bottom to top.

    levels = [(z, hw, vd), ...] rising in z; back (v = 0) has no faces.
    """
    def ring(z, hw, vd):
        return [(-hw, 0.0, z), (-hw, vd, z), (hw, vd, z), (hw, 0.0, z)]

    prev = ring(*levels[0])
    mesh.poly(_quad_pts(place, [prev[0], prev[3], prev[2], prev[1]]), mat)  # bottom cap (-z)
    for lvl in levels[1:]:
        cur = ring(*lvl)
        if abs(cur[0][2] - prev[0][2]) > 1e-6:
            for k in range(3):
                mesh.poly(_quad_pts(place, [prev[k], prev[k + 1], cur[k + 1], cur[k]]), mat)
        else:
            p_hw, p_vd = prev[2][0], prev[2][1]
            c_hw, c_vd = cur[2][0], cur[2][1]
            z = cur[0][2]
            if c_hw > p_hw + 1e-6 or c_vd > p_vd + 1e-6:
                mesh.poly(_quad_pts(place, [(-c_hw, 0.0, z), (c_hw, 0.0, z), (c_hw, c_vd, z), (-c_hw, c_vd, z)]), mat)
            elif c_hw < p_hw - 1e-6 or c_vd < p_vd - 1e-6:
                mesh.poly(_quad_pts(place, [(-p_hw, p_vd, z), (p_hw, p_vd, z), (p_hw, 0.0, z), (-p_hw, 0.0, z)]), mat)
        prev = cur
    mesh.poly(_quad_pts(place, [prev[1], prev[2], prev[3], prev[0]]), mat)  # top cap (+z)


def _box_open(mesh, place, u0, u1, v0, v1, z0, z1, mat):
    """Symmetric or off-center solid block open on v0 when v0 == 0."""
    faces = [
        [(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)],  # front (+v)
        [(u1, v1, z0), (u1, v0, z0), (u1, v0, z1), (u1, v1, z1)],  # right (+u)
        [(u0, v0, z0), (u0, v1, z0), (u0, v1, z1), (u0, v0, z1)],  # left (-u)
        [(u0, v1, z1), (u1, v1, z1), (u1, v0, z1), (u0, v0, z1)],  # top (+z)
        [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0)],  # bottom (-z)
    ]
    if v0 > 1e-6:
        faces.append([(u1, v0, z0), (u0, v0, z0), (u0, v0, z1), (u1, v0, z1)])
    for q in faces:
        mesh.poly(_quad_pts(place, q), mat)


def _half_revolve(mesh, place, profile, mat, n_ang=12, cap_bottom=False, cap_top=False):
    """Smooth half-revolve around u=0, v=0 (theta: 0 -> pi), open at v=0."""
    verts = []
    faces = []
    cols = n_ang + 1
    for z, ru, rv in profile:
        for i in range(cols):
            th = math.pi * i / n_ang
            verts.append(place(ru * math.cos(th), rv * math.sin(th), z))
    for r in range(len(profile) - 1):
        row0, row1 = r * cols, (r + 1) * cols
        for i in range(n_ang):
            faces.append((row0 + i + 1, row0 + i, row1 + i, row1 + i + 1))
    mesh.indexed(verts, faces, mat, smooth=True)
    if cap_bottom:
        z, ru, rv = profile[0]
        pts = [place(ru * math.cos(math.pi * i / n_ang), rv * math.sin(math.pi * i / n_ang), z) for i in range(cols)]
        mesh.poly(pts, mat)
    if cap_top:
        z, ru, rv = profile[-1]
        pts = [place(ru * math.cos(math.pi * i / n_ang), rv * math.sin(math.pi * i / n_ang), z) for i in range(cols)]
        mesh.poly(pts[::-1], mat)


def _add_leaf_slabs(mesh, place, w, h, d, mat):
    """Broad carved stone leaf slabs flanking the pot and pillar base."""
    outer = [
        (0.42 * w, 0.014 * h),
        (0.43 * w, 0.120 * h),
        (0.44 * w, 0.238 * h),
        (0.41 * w, 0.258 * h),
        (0.32 * w, 0.266 * h),
        (0.18 * w, 0.266 * h),
    ]
    u_in = 0.18 * w
    v_slab = 0.26 * d
    v_relief = 0.34 * d

    for sign in (1.0, -1.0):
        for k in range(len(outer) - 1):
            u0, z0 = sign * outer[k][0], outer[k][1]
            u1, z1 = sign * outer[k + 1][0], outer[k + 1][1]
            ui = sign * u_in
            uc0 = sign * (u_in + (outer[k][0] - u_in) * 0.72)
            uc1 = sign * (u_in + (outer[k + 1][0] - u_in) * 0.72)

            side = [(u0, 0.0, z0), (u1, 0.0, z1), (u1, v_slab, z1), (u0, v_slab, z0)]
            rim = [(u0, v_slab, z0), (u1, v_slab, z1), (uc1, v_relief, z1), (uc0, v_relief, z0)]
            inner = [(uc0, v_relief, z0), (uc1, v_relief, z1), (ui, v_slab, z1), (ui, v_slab, z0)]
            for q in (side, rim, inner):
                mesh.poly(_quad_pts(place, q if sign > 0 else q[::-1]), mat)
        ub, zb = sign * outer[0][0], outer[0][1]
        ucb = sign * (u_in + (outer[0][0] - u_in) * 0.72)
        ui = sign * u_in
        bot = [(ui, 0.0, zb), (ub, 0.0, zb), (ub, v_slab, zb), (ucb, v_relief, zb), (ui, v_slab, zb)]
        mesh.poly(_quad_pts(place, bot if sign > 0 else bot[::-1]), mat)


def _add_pillar_relief(mesh, place, w, h, d, mat):
    """Broad flat pillar with raised frame strips, cross-bars, and 3 shallow panel medallions."""
    z1 = 0.590 * h
    hw = 0.195 * w
    v_face = 0.44 * d
    v_frame = 0.50 * d
    v_med = 0.52 * d

    _loft_open(mesh, place, [
        (0.172 * h, 0.220 * w, 0.50 * d),
        (0.186 * h, hw, v_face),
        (z1, hw, v_face),
    ], mat)

    frame_w = 0.032 * w
    for sign in (-1.0, 1.0):
        u_a, u_b = sign * (hw - frame_w), sign * hw
        _box_open(mesh, place, min(u_a, u_b), max(u_a, u_b), v_face, v_frame, 0.188 * h, 0.584 * h, mat)

    in_hw = hw - frame_w
    for zb in (0.188, 0.314, 0.444, 0.576):
        _box_open(mesh, place, -in_hw, in_hw, v_face, v_frame, zb * h, (zb + 0.010) * h, mat)
    for zc in (0.256, 0.384, 0.514):
        mw = 0.115 * w
        _box_open(mesh, place, -mw, mw, v_face, v_med, (zc - 0.032) * h, (zc + 0.032) * h, mat)


def _add_shrine_tier(mesh, place, w, h, d, mat):
    """Stepped soffit slab, small 3-bay pilastered shrine body, and flanking scroll slabs."""
    _loft_open(mesh, place, [
        (0.590 * h, 0.470 * w, 0.84 * d),
        (0.606 * h, 0.470 * w, 0.84 * d),
        (0.606 * h, 0.500 * w, 0.96 * d),
        (0.628 * h, 0.500 * w, 0.96 * d),
    ], mat)

    z0, z1 = 0.628 * h, 0.765 * h
    for sign in (-1.0, 1.0):
        u_a, u_b = sign * 0.25 * w, sign * 0.49 * w
        _box_open(mesh, place, min(u_a, u_b), max(u_a, u_b), 0.0, 0.72 * d, z0, z1, mat)
        # Stepped S-scroll relief on flanking slab (lower outer scroll + upper inner curl)
        for za, zb, ua, ub in (
            (0.638 * h, 0.692 * h, 0.32 * w, 0.46 * w),
            (0.692 * h, 0.748 * h, 0.28 * w, 0.41 * w),
        ):
            r_a, r_b = sign * ua, sign * ub
            _box_open(mesh, place, min(r_a, r_b), max(r_a, r_b), 0.72 * d, 0.82 * d, za, zb, mat)

    # Central small shrine body with 4 pilasters, 3 relief figures, and flat cornice
    _box_open(mesh, place, -0.25 * w, 0.25 * w, 0.0, 0.68 * d, z0, z1, mat)
    _box_open(mesh, place, -0.25 * w, 0.25 * w, 0.68 * d, 0.84 * d, z0, 0.642 * h, mat)
    _box_open(mesh, place, -0.26 * w, 0.26 * w, 0.68 * d, 0.90 * d, 0.725 * h, 0.752 * h, mat)
    for pu in (-0.220, -0.075, 0.075, 0.220):
        _box_open(mesh, place, (pu - 0.016) * w, (pu + 0.016) * w, 0.68 * d, 0.82 * d, 0.642 * h, 0.725 * h, mat)
    for fu in (-0.148, 0.0, 0.148):
        _box_open(mesh, place, (fu - 0.035) * w, (fu + 0.035) * w, 0.68 * d, 0.78 * d, 0.648 * h, 0.716 * h, mat)


def _add_peacock_fan(mesh, place, w, h, d, mat):
    """Broad SOLID peacock-tail fan: lateral scroll wings + broad scalloped fan with shallow rings."""
    z_base = 0.765 * h

    # Lateral scroll shoulder wings flanking the central fan (0.765..0.885 h), tapering into the fan
    for sign in (-1.0, 1.0):
        # Tapered solid shoulder block via _loft_open style (using _box_open steps for clean silhouette)
        _box_open(mesh, place, min(sign * 0.28 * w, sign * 0.495 * w), max(sign * 0.28 * w, sign * 0.495 * w),
                  0.0, 0.74 * d, z_base, 0.848 * h, mat)
        _box_open(mesh, place, min(sign * 0.28 * w, sign * 0.455 * w), max(sign * 0.28 * w, sign * 0.455 * w),
                  0.0, 0.72 * d, 0.848 * h, 0.882 * h, mat)
        # Shallow raised scroll relief on lateral shoulder
        _box_open(mesh, place, min(sign * 0.30 * w, sign * 0.465 * w), max(sign * 0.30 * w, sign * 0.465 * w),
                  0.74 * d, 0.82 * d, 0.785 * h, 0.838 * h, mat)

    # Solid wide horizontal base cornice bridging under the fan
    _box_open(mesh, place, -0.50 * w, 0.50 * w, 0.0, 0.86 * d, z_base, 0.785 * h, mat)

    # Broad open peacock-tail fan disc (flattened-top dome, scalloped leaf edge, shallow concentric relief)
    z_hub = 0.832 * h
    fan_rx = 0.400 * w
    fan_rz = 1.000 * h - z_hub  # 0.168 h
    n_seg = 16

    perim = []
    for i in range(n_seg + 1):
        th = math.pi * i / n_seg
        s = math.sin(th)
        c = math.cos(th)
        # Scalloped peacock-feather lobes along top edge
        scallop = 1.0 + (0.042 if i % 2 == 0 else -0.028) * s
        # Flatten the top arc (s ** 0.75) so the fan reads broad & open like a peacock tail, not pointy
        u = fan_rx * c * (1.0 + 0.08 * s * (1.0 - s)) * scallop
        z = z_hub + fan_rz * (s ** 0.74) * scallop
        if i == n_seg // 2:
            u = 0.0
            z = 1.000 * h
        perim.append((u, z))

    n = len(perim)
    # Shallow concentric relief rings (small v steps so there is no dark cave-like groove)
    rings = [
        (0.00, 0.91 * d),  # central hub
        (0.28, 0.89 * d),  # inner medallion
        (0.40, 0.82 * d),  # shallow ring groove 1
        (0.62, 0.88 * d),  # raised concentric ring
        (0.84, 0.83 * d),  # outer scalloped leaf band (fluted)
        (1.00, 0.74 * d),  # outer bevelled edge
        (1.00, 0.00 * d),  # back at wall (v=0)
    ]

    verts = [place(0.0, rings[0][1], z_hub)]
    for s, vd in rings[1:]:
        for idx, (u, z) in enumerate(perim):
            dv = 0.045 * d if (0.80 < s < 0.90 and idx % 2 == 0) else 0.0
            verts.append(place(u * s, vd + dv, z_hub + (z - z_hub) * s))

    faces = []
    for i in range(n - 1):
        faces.append((0, 1 + i, 1 + i + 1))
    for r in range(1, len(rings) - 1):
        r0 = 1 + (r - 1) * n
        r1 = 1 + r * n
        for i in range(n - 1):
            faces.append((r0 + i + 1, r0 + i, r1 + i, r1 + i + 1))
    mesh.indexed(verts, faces, mat, smooth=False)

    # Cap underside along z_hub
    _box_open(mesh, place, -fan_rx, fan_rx, 0.0, 0.82 * d, 0.785 * h, z_hub, mat)


def add(mesh, place, w, h, d, mat):
    """Add one solid kumbha-panjara relief inside [-w/2..w/2, 0..d, 0..h]."""
    # 1. Stepped foot + pinched base neck
    _loft_open(mesh, place, [
        (0.0, 0.35 * w, 0.74 * d),
        (0.015 * h, 0.34 * w, 0.72 * d),
        (0.015 * h, 0.28 * w, 0.62 * d),
        (0.028 * h, 0.27 * w, 0.60 * d),
        (0.028 * h, 0.22 * w, 0.50 * d),
        (0.042 * h, 0.22 * w, 0.50 * d),
    ], mat)

    # 2. Wide flat-topped cushion pot (kumbha)
    _half_revolve(mesh, place, [
        (0.042 * h, 0.21 * w, 0.48 * d),
        (0.060 * h, 0.34 * w, 0.86 * d),
        (0.080 * h, 0.38 * w, 0.99 * d),
        (0.102 * h, 0.37 * w, 0.96 * d),
        (0.116 * h, 0.24 * w, 0.60 * d),
        (0.122 * h, 0.19 * w, 0.46 * d),
    ], mat, n_ang=12, cap_bottom=True, cap_top=True)

    # Crisp neck groove + flaring neck ring + stepped pot collar
    _loft_open(mesh, place, [
        (0.122 * h, 0.19 * w, 0.46 * d),
        (0.136 * h, 0.19 * w, 0.46 * d),
        (0.136 * h, 0.26 * w, 0.62 * d),
        (0.150 * h, 0.26 * w, 0.62 * d),
        (0.150 * h, 0.23 * w, 0.54 * d),
        (0.172 * h, 0.23 * w, 0.54 * d),
    ], mat)

    # 3. Carved stone leaf slabs on both sides
    _add_leaf_slabs(mesh, place, w, h, d, mat)

    # 4. Broad flat pillar with framed relief panels
    _add_pillar_relief(mesh, place, w, h, d, mat)

    # 5. Stepped slab + small pilastered shrine body + flanking scroll slabs
    _add_shrine_tier(mesh, place, w, h, d, mat)

    # 6. Broad solid peacock-tail fan on top
    _add_peacock_fan(mesh, place, w, h, d, mat)
