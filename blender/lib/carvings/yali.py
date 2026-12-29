"""Front-facing Chola yali (vyalamala) protome for the vimana base and cornice friezes.

Solid stone block relief: seated big-bellied lion with thick bent corner legs, one paw raised
to the chest, a clear neck line, and a separate round head framed by shallow-relief mane curls,
bulging eyes, and a short square muzzle with an open grin. Supports optional head turn in [-1, 1].
Fits within w x h x d with u in [-w/2, w/2], v in [0, d] (open at v = 0), z in [0, h].
"""
import math


def _norm(v):
    l = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / l, v[1] / l, v[2] / l) if l > 1e-9 else (0.0, 0.0, 1.0)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _rot_point(su, sv, sz, w, h, d, cos_t, sin_t, v_pivot=0.30):
    """Rotate a normalized head-local point (su, sv, sz) around the neck pivot in metric space."""
    if abs(sin_t) < 1e-6:
        return (su * w, max(0.0, sv) * d, sz * h)
    u_m = su * w
    v_m = sv * d
    vp = v_pivot * d
    dv = v_m - vp
    ur = u_m * cos_t + dv * sin_t
    vr = max(0.0, -u_m * sin_t + dv * cos_t + vp)
    return (ur, vr, sz * h)


def _add_grid(verts, faces, grid, w, h, d, place, xform=None, mirror=False):
    """Emit a vertex-shared quad grid in normalized (su, sv, sz) coordinates."""
    idx_grid = []
    for row in grid:
        idx_row = []
        for su, sv, sz in row:
            u_n = -su if mirror else su
            p = xform(u_n, sv, sz) if xform else (u_n * w, max(0.0, sv) * d, sz * h)
            idx_row.append(len(verts))
            verts.append(place(*p))
        idx_grid.append(idx_row)

    for r in range(len(idx_grid) - 1):
        r0, r1 = idx_grid[r], idx_grid[r + 1]
        for c in range(len(r0) - 1):
            a, b, c_, d_ = r0[c], r0[c + 1], r1[c + 1], r1[c]
            faces.append((a, d_, c_, b) if mirror else (a, b, c_, d_))


def _add_tube(verts, faces, stations, n_sides, w, h, d, place,
              cap_tip=None, phase=0.0, mirror_mode="both", xform=None):
    """Sweep a closed ring along normalized (su, sv, sz) stations."""
    mirrors = (False, True) if mirror_mode == "both" else ((True,) if mirror_mode == "left" else (False,))
    for mirror in mirrors:
        rings = []
        for idx, (pos, ru, rv, rz) in enumerate(stations):
            su, sv, sz = pos
            p_prev = stations[max(0, idx - 1)][0]
            p_next = stations[min(len(stations) - 1, idx + 1)][0]
            tang = _norm(((p_next[0] - p_prev[0]) * w,
                          -(p_next[1] - p_prev[1]) * d,
                          (p_next[2] - p_prev[2]) * h))
            ref = (0.0, 0.0, 1.0) if abs(tang[2]) < 0.9 else (0.0, -1.0, 0.0)
            b1 = _norm(_cross(tang, ref))
            b2 = _norm(_cross(tang, b1))
            ring = []
            for k in range(n_sides):
                ang = phase + 2.0 * math.pi * k / n_sides
                ca, sa = math.cos(ang), math.sin(ang)
                du = (b1[0] * ca + b2[0] * sa) * ru
                dv = -(b1[1] * ca + b2[1] * sa) * rv
                dz = (b1[2] * ca + b2[2] * sa) * rz
                pu = (-su - du) if mirror else (su + du)
                pv = max(0.0, sv + dv)
                pz = min(1.0, max(0.0, sz + dz))
                pt = xform(pu, pv, pz) if xform else (pu * w, pv * d, pz * h)
                ring.append(len(verts))
                verts.append(place(*pt))
            rings.append(ring)

        for s in range(len(rings) - 1):
            r0, r1 = rings[s], rings[s + 1]
            for k in range(n_sides):
                kn = (k + 1) % n_sides
                face = (r0[k], r1[k], r1[kn], r0[kn]) if mirror else (r0[k], r0[kn], r1[kn], r1[k])
                faces.append(face)

        if cap_tip is not None:
            last = rings[-1]
            su, sv, sz = stations[-1][0]
            tu, tv, tz = cap_tip
            pu = -(su + tu) if mirror else (su + tu)
            pv = min(1.0, max(0.0, sv + tv))
            pz = min(1.0, max(0.0, sz + tz))
            pt = xform(pu, pv, pz) if xform else (pu * w, pv * d, pz * h)
            c_idx = len(verts)
            verts.append(place(*pt))
            for k in range(n_sides):
                kn = (k + 1) % n_sides
                face = (last[k], c_idx, last[kn]) if mirror else (last[k], last[kn], c_idx)
                faces.append(face)


def _add_dome(verts, faces, cx, cy, cz, rx, ry, rz, n_sides, w, h, d, place,
              xform=None, mirror_pair=True):
    """Add a smooth 2-ring front-facing dome (3*n_sides tris each)."""
    for mirror in ((False, True) if mirror_pair else (False,)):
        su_c = -cx if mirror else cx
        rings = []
        for frac_r, frac_d in ((1.0, 0.0), (0.65, 0.65)):
            ring = []
            for k in range(n_sides):
                ang = 2.0 * math.pi * k / n_sides
                du = math.cos(ang) * rx * frac_r
                dz = math.sin(ang) * rz * frac_r
                pu = su_c + (-du if mirror else du)
                pv = max(0.0, cy + ry * frac_d)
                pz = min(1.0, max(0.0, cz + dz))
                pt = xform(pu, pv, pz) if xform else (pu * w, pv * d, pz * h)
                ring.append(len(verts))
                verts.append(place(*pt))
            rings.append(ring)

        pt = xform(su_c, max(0.0, min(1.0, cy + ry)), cz) if xform else (su_c * w, min(1.0, cy + ry) * d, cz * h)
        apex = len(verts)
        verts.append(place(*pt))

        for k in range(n_sides):
            kn = (k + 1) % n_sides
            f0 = (rings[0][k], rings[1][k], rings[1][kn], rings[0][kn]) if mirror else (
                rings[0][k], rings[0][kn], rings[1][kn], rings[1][k])
            f1 = (rings[1][k], apex, rings[1][kn]) if mirror else (rings[1][k], rings[1][kn], apex)
            faces.extend((f0, f1))


def add(mesh, place, w, h, d, mat, turn=0.0):
    """Add one solid yali protome filling w x h x d into `mesh`; `turn` in [-1, 1] turns head left/right."""
    turn = max(-1.0, min(1.0, float(turn)))
    theta = turn * 0.68  # ~39 deg head turn at +/-1
    cos_t, sin_t = math.cos(theta), math.sin(theta)
    head_xf = lambda su, sv, sz: _rot_point(su, sv, sz, w, h, d, cos_t, sin_t, v_pivot=0.30)

    verts = []
    faces = []

    # ------------------------------------------------------------------
    # 1. SOLID SEATED BODY: broad block base -> big round belly -> crisp neck crease (80 tris)
    # ------------------------------------------------------------------
    b_angles = (-0.50, -0.40, -0.26, -0.13, 0.0, 0.13, 0.26, 0.40, 0.50)
    body_rows = [
        # (half_w, v_depth, v_flat_skirt, z_center, z_edge_lift)
        (0.42, 0.00, 0.00, 0.00, 0.12),  # wide solid wall contact at bottom U
        (0.46, 0.64, 0.30, 0.08, 0.07),  # broad rounded bottom curve
        (0.46, 0.86, 0.36, 0.24, 0.02),  # big round pot-belly
        (0.42, 0.74, 0.38, 0.42, 0.00),  # broad chest curving back to neck
        (0.36, 0.46, 0.38, 0.54, 0.00),  # horizontal neck crease under chin (solid, not pinched skinny)
        (0.36, 0.00, 0.00, 0.64, 0.00),  # solid neck core closing into head back
    ]
    body_grid = []
    for hw, vd, vskirt, zc, zlift in body_rows:
        row = []
        for a in b_angles:
            t = a * 2.0
            arch = math.sqrt(max(0.0, 1.0 - t * t))
            su = t * hw
            sv = vd * (vskirt + (1.0 - vskirt) * arch) if vd > 0 else 0.0
            sz = zc + zlift * (t * t)
            row.append((su, sv, sz))
        body_grid.append(row)
    _add_grid(verts, faces, body_grid, w, h, d, place)

    # 2. THICK BENT LEGS AT BOTTOM CORNERS (hugged tightly along belly flanks; 2 x 22 = 44 tris)
    corner_leg = [
        ((0.34, 0.24, 0.34), 0.095, 0.16, 0.095),  # thigh anchored in solid flank
        ((0.42, 0.44, 0.19), 0.090, 0.15, 0.085),  # bent knee at bottom corner
        ((0.34, 0.58, 0.09), 0.082, 0.13, 0.068),  # folded lower leg & foot at bottom corner
    ]
    _add_tube(verts, faces, corner_leg, 4, w, h, d, place, cap_tip=(-0.03, 0.04, 0.01), phase=math.pi * 0.25)

    # 3. ONE PAW RAISED TO THE CHEST (sweeps from turn-side shoulder onto upper chest; 28 tris)
    paw_side = "left" if turn < -0.05 else "right"
    raised_paw = [
        ((0.32, 0.36, 0.38), 0.072, 0.11, 0.072),  # shoulder emerging from upper flank
        ((0.23, 0.68, 0.28), 0.068, 0.11, 0.065),  # curved forearm
        ((0.11, 0.88, 0.37), 0.078, 0.10, 0.074),  # wrist turning up onto chest
        ((0.03, 0.95, 0.43), 0.098, 0.09, 0.088),  # broad rounded paw pad high on chest
    ]
    _add_tube(verts, faces, raised_paw, 4, w, h, d, place,
              cap_tip=(-0.01, 0.05, 0.02), phase=math.pi * 0.25, mirror_mode=paw_side)

    # ------------------------------------------------------------------
    # 4. SEPARATE ROUND HEAD MASS + SMOOTH ARCHED RUFF HALO (8 cols x 6 bands = 96 tris)
    # ------------------------------------------------------------------
    h_angles = (-0.50, -0.38, -0.25, -0.12, 0.0, 0.12, 0.25, 0.38, 0.50)
    head_rows = [
        # (half_w, v_center, v_skirt, z_center, z_edge_lift, curl_amp)
        (0.30, 0.38, 0.00, 0.53, 0.04, 0.00),  # neck underside undercut above body
        (0.41, 0.72, 0.28, 0.60, 0.05, 0.00),  # rounded lower jaw & cheek ruff
        (0.44, 0.76, 0.34, 0.74, 0.02, 0.03),  # round cheeks & mid ruff curls
        (0.43, 0.84, 0.34, 0.86, -0.02, 0.04), # heavy arched brow & scalloped mane hood
        (0.38, 0.64, 0.24, 0.95, -0.04, 0.03), # sculpted curly crown arch
        (0.30, 0.04, 0.00, 0.98, -0.04, 0.00), # solid back edge near wall
    ]
    head_grid = []
    for hw, vc, vskirt, zc, zlift, camp in head_rows:
        row = []
        for idx_a, a in enumerate(h_angles):
            t = a * 2.0
            arch = math.sqrt(max(0.0, 1.0 - t * t))
            su = t * hw
            # Subtle shallow-relief curl undulation along the upper/outer ruff (no protruding spikes!)
            curl_bump = camp * (1.0 if idx_a in (1, 3, 5, 7) else -0.5) if camp > 0 else 0.0
            sv = max(0.02, vc * (vskirt + (1.0 - vskirt) * arch) + curl_bump) if vc > 0.06 else 0.02
            sz = min(1.0, max(0.0, zc + zlift * (t * t) + 0.3 * max(0.0, curl_bump)))
            row.append((su, sv, sz))
        head_grid.append(row)
    _add_grid(verts, faces, head_grid, w, h, d, place, xform=head_xf)

    # 5. COMPACT SHORT SQUARE MUZZLE + NOSE BRIDGE + OPEN GRIN (4 cols x 5 bands = 40 tris)
    m_angles = (-0.50, -0.25, 0.0, 0.25, 0.50)
    muz_rows = [
        # (half_w, v_center, v_round, z_center, z_corner_lift)
        (0.145, 0.68, 0.14, 0.57, 0.02),  # chin bottom (crisp undercut above neck)
        (0.165, 0.88, 0.14, 0.62, 0.022), # square lower lip curving up at corners
        (0.140, 0.58, 0.10, 0.655, 0.02), # deep dark open grin
        (0.175, 0.96, 0.16, 0.695, 0.01), # broad square upper lip
        (0.155, 1.00, 0.20, 0.765, -0.01),# short blunt square lion snout
        (0.085, 0.82, 0.25, 0.84, 0.00),  # nose bridge rising cleanly between eyes into brow
    ]
    muz_grid = []
    for hw, vc, vr, zc, zlift in muz_rows:
        row = []
        for a in m_angles:
            t = a * 2.0
            sq_arch = math.pow(max(0.0, 1.0 - t * t), 0.40)
            row.append((t * hw, vc * ((1.0 - vr) + vr * sq_arch), zc + zlift * (t * t)))
        muz_grid.append(row)
    _add_grid(verts, faces, muz_grid, w, h, d, place, xform=head_xf)

    # 6. ROUND BULGING EYES (2 x 6-sided 2-ring dome = 36 tris)
    _add_dome(verts, faces, 0.135, 0.73, 0.805, 0.072, 0.18, 0.060, 6, w, h, d, place, xform=head_xf)

    # 7. SHALLOW-RELIEF MANE CURL BOSSES ON THE FACE/RUFF (6 smooth 6-sided curls x 18 tris = 108 tris)
    #    Tucked cleanly INSIDE the head silhouette (su <= 0.32, ry = 0.07..0.08) so they read as
    #    shallow carved lion curls on the solid head block without poking outside the outline
    curl_specs = [
        (0.31, 0.68, 0.77, 0.082, 0.075, 0.072),  # temple/cheek curl framing eyes
        (0.26, 0.74, 0.89, 0.090, 0.080, 0.068),  # upper corner brow-mane curl
        (0.11, 0.78, 0.92, 0.092, 0.080, 0.064),  # top forehead curl pair
    ]
    for cx, cy, cz, rx, ry, rz in curl_specs:
        _add_dome(verts, faces, cx, cy, cz, rx, ry, rz, 6, w, h, d, place, xform=head_xf)

    mesh.indexed(verts, faces, mat, smooth=True)
