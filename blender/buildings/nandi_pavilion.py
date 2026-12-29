"""The Nayaka pavilion (mandapa) over Nandi."""
import math

from lib.geom import Mesh, Solid, rect

STONE = "pavilion-granite"
CEIL = "ceiling"


def _chamfer_box(mesh, x0, x1, y0, y1, z0, z1, mat, c=0.018, cap_bot=True, cap_top=True):
    """Rectangular prism with subtle bevelled horizontal edges."""
    c = min(c, (x1 - x0) * 0.2, (y1 - y0) * 0.2, (z1 - z0) * 0.3)
    r_in = rect(x0 + c, x1 - c, y0 + c, y1 - c)
    r_out = rect(x0, x1, y0, y1)
    mesh.loft(r_in, z0, r_out, z0 + c, mat)
    mesh.loft(r_out, z0 + c, r_out, z1 - c, mat)
    mesh.loft(r_out, z1 - c, r_in, z1, mat)
    if cap_bot:
        mesh.cap(r_in, z0, mat, up=False)
    if cap_top:
        mesh.cap(r_in, z1, mat, up=True)


def _saduram_rect(x0, x1, y0, y1, z0, z1, mat, inset=0.015, border=0.052):
    """Rectangular stone shaft block with shallow recessed panel carving on all 4 faces (zero coplanar faces)."""
    s = Solid()
    s.add(x0, x1, y0, y1, z0, z1, mat)
    zb, zt = z0 + border, z1 - border
    if zt > zb:
        if (y1 - y0) > 2 * border + 0.04:
            s.cut(x0 - 0.01, x0 + inset, y0 + border, y1 - border, zb, zt)
            s.cut(x1 - inset, x1 + 0.01, y0 + border, y1 - border, zb, zt)
        if (x1 - x0) > 2 * border + 0.04:
            s.cut(x0 + border, x1 - border, y0 - 0.01, y0 + inset, zb, zt)
            s.cut(x0 + border, x1 - border, y1 - inset, y1 + 0.01, zb, zt)
    return s.mesh()


def _faceted_band(mesh, cx, cy, z0, z1, sq_half, n, mat, inset_frac=0.975, mid_ring=True):
    """Octagonal or 16-sided shaft band cut nearly flush with a square shaft (straight-sided silhouette)."""
    phase = math.pi / n
    apothem = sq_half * inset_frac
    r = apothem / math.cos(math.pi / n)
    r_end = r * 0.992
    h = z1 - z0
    t = min(0.020, h * 0.08)
    if mid_ring and h > 0.35:
        zm = 0.5 * (z0 + z1)
        rb = r * 1.016
        prof = [
            (z0, r_end),
            (z0 + t, r),
            (zm - 0.032, r),
            (zm - 0.012, rb),
            (zm + 0.012, rb),
            (zm + 0.032, r),
            (z1 - t, r),
            (z1, r_end),
        ]
    else:
        prof = [
            (z0, r_end),
            (z0 + t, r),
            (z1 - t, r),
            (z1, r_end),
        ]
    mesh.revolve(cx, cy, prof, mat, n=n, phase=phase)


def _capital_neck(mesh, cx, cy, z0, z1, sq_half, half_abacus, mat, n=10):
    """Compact Dravidian pillar capital: kalasa neck, kumbha pot, flared idal, square palakai."""
    h = z1 - z0
    z_pal0 = z1 - h * 0.30
    r_base = sq_half * 0.96
    prof = [
        (z0, r_base * 0.98),
        (z0 + h * 0.16, r_base * 0.87),
        (z0 + h * 0.32, r_base * 0.95),
        (z0 + h * 0.52, r_base * 1.09),
        (z0 + h * 0.66, r_base * 1.03),
        (z_pal0, r_base * 1.13),
    ]
    mesh.revolve(cx, cy, prof, mat, n=n, phase=math.pi / n)
    r_bot = rect(cx - half_abacus * 0.88, cx + half_abacus * 0.88,
                 cy - half_abacus * 0.88, cy + half_abacus * 0.88)
    r_top = rect(cx - half_abacus, cx + half_abacus,
                 cy - half_abacus, cy + half_abacus)
    z_mid = z_pal0 + (z1 - z_pal0) * 0.45
    mesh.cap(r_bot, z_pal0, mat, up=False)
    mesh.loft(r_bot, z_pal0, r_top, z_mid, mat)
    mesh.loft(r_top, z_mid, r_top, z1, mat)
    mesh.cap(r_top, z1, mat, up=True)


def _extrude_profile_arm(mesh, cx, cy, dx, dy, prof, half_w, mat):
    """Extrude a 2D (u, z) closed profile along cardinal direction (dx, dy) with width 2 * half_w."""
    px, py = -dy, dx

    def pt(u, s, z):
        return (cx + dx * u + px * s, cy + dy * u + py * s, z)

    side_neg = [pt(u, -half_w, z) for u, z in prof]
    side_pos = [pt(u, +half_w, z) for u, z in prof]
    mesh.poly(side_neg, mat)
    mesh.poly(side_pos[::-1], mat)
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        mesh.poly([side_neg[j], side_neg[i], side_pos[i], side_pos[j]], mat)


def _pushpapothikai_arm(mesh, cx, cy, z0, z1, dx, dy, r_start, arm_len, half_w, mat, bud=True):
    """Curved Nayaka pushpapothikai bracket arm ending in a drooping pendant lotus bud."""
    h = z1 - z0
    L = arm_len - r_start
    if L < 0.05:
        return
    u0 = r_start
    prof = [
        (u0, z0),
        (u0 + L * 0.18, z0 + h * 0.06),
        (u0 + L * 0.36, z0 + h * 0.25),
        (u0 + L * 0.54, z0 + h * 0.45),
        (u0 + L * 0.68, z0 + h * 0.48),
        (u0 + L * 0.76, z0 + h * 0.32),
        (u0 + L * 0.84, z0 + h * 0.14),
        (u0 + L * 0.93, z0 + h * 0.36),
        (u0 + L * 0.98, z0 + h * 0.68),
        (u0 + L * 1.00, z1),
        (u0, z1),
    ]
    _extrude_profile_arm(mesh, cx, cy, dx, dy, prof, half_w, mat)

    if bud:
        bud_u = u0 + L * 0.84
        bx, by = cx + dx * bud_u, cy + dy * bud_u
        bz_bot = z0 + h * 0.02
        bz_top = z0 + h * 0.28
        bh = bz_top - bz_bot
        br = min(half_w * 0.55, 0.064)
        mesh.revolve(
            bx, by,
            [
                (bz_bot, 0.012),
                (bz_bot + bh * 0.32, br * 0.85),
                (bz_bot + bh * 0.68, br),
                (bz_top, br * 0.58),
            ],
            mat, n=8, phase=math.pi / 8,
        )


def _heavy_corbel_course(mesh, cx, cy, z0, z1, dx, dy, r_start, arm_len, half_w, mat):
    """Heavy Dravidian stepped stone corbel with curved cavetto roll underside."""
    h = z1 - z0
    L = arm_len - r_start
    if L < 0.06:
        return
    u0 = r_start
    prof = [
        (u0, z0),
        (u0 + L * 0.38, z0),
        (u0 + L * 0.50, z0 + h * 0.12),
        (u0 + L * 0.64, z0 + h * 0.34),
        (u0 + L * 0.80, z0 + h * 0.46),
        (u0 + L * 0.94, z0 + h * 0.62),
        (u0 + L * 1.00, z0 + h * 0.72),
        (u0 + L * 1.00, z1),
        (u0, z1),
    ]
    _extrude_profile_arm(mesh, cx, cy, dx, dy, prof, half_w, mat)


def _cut_corner_ring(cx, cy, half, cut):
    """8-vertex CCW square ring of half-width `half` with corners lightly cut by `cut`."""
    x0, x1 = cx - half, cx + half
    y0, y1 = cy - half, cy + half
    return [
        (x0 + cut, y0), (x1 - cut, y0),
        (x1, y0 + cut), (x1, y1 - cut),
        (x1 - cut, y1), (x0 + cut, y1),
        (x0, y1 - cut), (x0, y0 + cut),
    ]


def _fluted_cut_ring(cx, cy, half, cut, depth=0.012):
    """24-vertex CCW ring: square with lightly cut corners (`cut`) and two shallow vertical
    recessed facets (`depth` deep) on each flat face, keeping the straight outer corner line."""
    # On each flat face spanning [-half+cut .. +half-cut], place two shallow recessed flutes
    # separated by a narrow central rib at +/-half, keeping corners intact!
    x0, x1 = cx - half, cx + half
    y0, y1 = cy - half, cy + half
    span = half - cut        # e.g. 0.198 - 0.032 = 0.166
    a = span * 0.84          # outer flute edge
    b = span * 0.18          # central rib half-width
    d = depth
    return [
        # South face (y = y0, going +X)
        (cx - span, y0), (cx - a, y0), (cx - a, y0 + d), (cx - b, y0 + d), (cx - b, y0),
        (cx + b, y0), (cx + b, y0 + d), (cx + a, y0 + d), (cx + a, y0), (cx + span, y0),
        # East face (x = x1, going +Y)
        (x1, cy - span), (x1, cy - a), (x1 - d, cy - a), (x1 - d, cy - b), (x1, cy - b),
        (x1, cy + b), (x1 - d, cy + b), (x1 - d, cy + a), (x1, cy + a), (x1, cy + span),
        # North face (y = y1, going -X)
        (cx + span, y1), (cx + a, y1), (cx + a, y1 - d), (cx + b, y1 - d), (cx + b, y1),
        (cx - b, y1), (cx - b, y1 - d), (cx - a, y1 - d), (cx - a, y1), (cx - span, y1),
        # West face (x = x0, going -Y)
        (x0, cy + span), (x0, cy + a), (x0 + d, cy + a), (x0 + d, cy + b), (x0, cy + b),
        (x0, cy - b), (x0 + d, cy - b), (x0 + d, cy - a), (x0, cy - a), (x0, cy - span),
    ]


def _straight_shaft_band(mesh, cx, cy, z0, z1, sh, mat, cut=0.032, depth=0.012):
    """Shaft band keeping the outer square corner line nearly straight (corners lightly cut 3.2 cm),
    with thin 1.2 cm joint grooves at ends/middle and shallow recessed vertical facets on all 4 faces."""
    # Thin horizontal joint grooves at z0 and z1 (1.2 cm recessed from sh)
    r_joint = _cut_corner_ring(cx, cy, sh - depth, cut)
    r_flute = _fluted_cut_ring(cx, cy, sh - 0.002, cut, depth=depth)
    r_band = _cut_corner_ring(cx, cy, sh - 0.002, cut)

    zm = 0.5 * (z0 + z1)
    g = 0.016   # joint groove height
    mg = 0.014  # thin mid-band horizontal line

    # Lower joint groove (z0 .. z0 + g)
    mesh.prism(r_joint, z0, z0 + g, mat)
    # Lower fluted section (z0 + g .. zm - mg)
    mesh.prism(r_flute, z0 + g, zm - mg, mat)
    # Thin horizontal mid-band collar line (zm - mg .. zm + mg)
    mesh.prism(r_band, zm - mg, zm + mg, mat)
    # Upper fluted section (zm + mg .. z1 - g)
    mesh.prism(r_flute, zm + mg, z1 - g, mat)
    # Upper joint groove (z1 - g .. z1)
    mesh.prism(r_joint, z1 - g, z1, mat)


def _build_outer_pillar(mesh, cx, cy, z_floor, z_beam_bot, dirs, mat):
    """Slender, tall, nearly straight-sided outer pillar (~0.40 m wide) matching pavilion-front.jpg.

    Whole shaft keeps the same ~0.40 m square corner line from base to capital; bands between blocks
    use lightly cut corners (3.2 cm) with shallow recessed vertical facets and thin 1.2 cm joint lines.
    """
    sh = 0.200  # 0.40 m wide outer shaft
    z_brk0 = z_beam_bot - 0.32   # 6.06 (short 0.32 m bracket height)
    z_cap0 = z_brk0 - 0.24       # 5.82 (compact 0.24 m capital)

    # Low modest base (1.95 .. 2.16)
    _chamfer_box(mesh, cx - 0.230, cx + 0.230, cy - 0.230, cy + 0.230,
                 z_floor, z_floor + 0.10, mat, c=0.014, cap_bot=False)
    _chamfer_box(mesh, cx - 0.212, cx + 0.212, cy - 0.212, cy + 0.212,
                 z_floor + 0.10, z_floor + 0.20, mat, c=0.014, cap_bot=False)

    # Tall slender straight-sided shaft (2.15 .. 5.82): continuous 0.40 m square outline!
    z1 = z_floor + 0.20  # 2.15
    z2 = z1 + 0.88       # 3.03 lower saduram block
    z3 = z2 + 0.84       # 3.87 lower lightly-cut faceted band
    z4 = z3 + 0.56       # 4.43 middle saduram block
    z5 = z4 + 0.84       # 5.27 upper lightly-cut faceted band
    z6 = z_cap0          # 5.82 upper saduram block

    mesh.extend(_saduram_rect(cx - sh, cx + sh, cy - sh, cy + sh, z1, z2, mat, inset=0.012, border=0.048))
    _straight_shaft_band(mesh, cx, cy, z2, z3, sh, mat, cut=0.032, depth=0.012)
    mesh.extend(_saduram_rect(cx - sh, cx + sh, cy - sh, cy + sh, z3, z4, mat, inset=0.012, border=0.046))
    _straight_shaft_band(mesh, cx, cy, z4, z5, sh, mat, cut=0.032, depth=0.012)
    mesh.extend(_saduram_rect(cx - sh, cx + sh, cy - sh, cy + sh, z5, z6, mat, inset=0.012, border=0.045))

    # Compact capital neck + small palakai (5.82 .. 6.06)
    _capital_neck(mesh, cx, cy, z_cap0, z_brk0, sh, sh + 0.045, mat, n=10)

    # Short bracket capital (6.06 .. 6.38)
    core_h = 0.19
    mesh.box(cx - core_h, cx + core_h, cy - core_h, cy + core_h, z_brk0, z_beam_bot, mat)
    for dx, dy, reach in dirs:
        _pushpapothikai_arm(mesh, cx, cy, z_brk0, z_beam_bot, dx, dy, core_h, reach, 0.11, mat, bud=(reach >= 0.40))


def _build_centre_pier(mesh, cx, cy, z_floor, z_outer_beam_bot, z_corbel_top,
                       y_sign, is_centre_bay, is_west_front, is_east_end, mat):
    """Massive ~1.20 m wide Nayaka centre pier centered at y = +/-2.60 (covers |y| = 2.00 .. 3.20).

    - Solid square outer pier core (|y| = 2.40 .. 3.20) with rich horizontal carved moulding bands
    - Engaged carved figure/bracket side facing the centre opening (|y| = 2.00 .. 2.40), rising
      cleanly to z ~ 5.45 before the heavy stepped corbels lean inward to |y| ~ 1.62 at top.
    Strictly clear of bull volume (|y| <= 1.30, z <= 5.95).
    """
    oy_c = cy + y_sign * 0.20   # +/-2.80
    hy = 0.40                   # spans |y| = 2.40 .. 3.20
    hx = 0.42 if is_centre_bay else 0.40

    # 1. Broad monumental base plinth under full 1.20 m pier (|y| = 1.98 .. 3.22, z = 1.95 .. 2.26)
    _chamfer_box(mesh, cx - hx - 0.04, cx + hx + 0.04, cy - 0.62, cy + 0.62,
                 z_floor, z_floor + 0.16, mat, c=0.02, cap_bot=False)
    _chamfer_box(mesh, cx - hx - 0.01, cx + hx + 0.01, cy - 0.60, cy + 0.60,
                 z_floor + 0.16, z_floor + 0.30, mat, c=0.02, cap_bot=False)

    # 2. Main solid square granite pier shaft (2.25 .. 5.58) with crisp horizontal moulding bands
    z1 = z_floor + 0.30   # 2.25
    z2 = 3.22             # lower carved saduram block
    z3 = 3.44             # bold horizontal kampa band + recessed neck
    z4 = 4.44             # middle carved block
    z5 = 4.66             # bold horizontal kampa band
    z6 = 5.56             # upper carved block

    mesh.extend(_saduram_rect(cx - hx, cx + hx, oy_c - hy, oy_c + hy, z1, z2, mat, inset=0.028, border=0.085))
    _chamfer_box(mesh, cx - hx - 0.025, cx + hx + 0.025, oy_c - hy - 0.025, oy_c + hy + 0.025,
                 z2, z2 + 0.09, mat, c=0.016, cap_bot=False)
    mesh.box(cx - hx + 0.03, cx + hx - 0.03, oy_c - hy + 0.03, oy_c + hy - 0.03, z2 + 0.09, z2 + 0.14, mat)
    _chamfer_box(mesh, cx - hx - 0.025, cx + hx + 0.025, oy_c - hy - 0.025, oy_c + hy + 0.025,
                 z2 + 0.14, z3, mat, c=0.016, cap_bot=False)

    mesh.extend(_saduram_rect(cx - hx, cx + hx, oy_c - hy, oy_c + hy, z3, z4, mat, inset=0.028, border=0.085))
    _chamfer_box(mesh, cx - hx - 0.025, cx + hx + 0.025, oy_c - hy - 0.025, oy_c + hy + 0.025,
                 z4, z4 + 0.09, mat, c=0.016, cap_bot=False)
    mesh.box(cx - hx + 0.03, cx + hx - 0.03, oy_c - hy + 0.03, oy_c + hy - 0.03, z4 + 0.09, z4 + 0.14, mat)
    _chamfer_box(mesh, cx - hx - 0.025, cx + hx + 0.025, oy_c - hy - 0.025, oy_c + hy + 0.025,
                 z4 + 0.14, z5, mat, c=0.016, cap_bot=False)

    mesh.extend(_saduram_rect(cx - hx, cx + hx, oy_c - hy, oy_c + hy, z5, z6, mat, inset=0.026, border=0.080))

    # Subtle carved relief panels on X faces of the 4 centre-bay piers
    if is_centre_bay:
        for sdx in (-1, 1):
            px0 = cx + sdx * (hx + 0.015)
            _chamfer_box(mesh, px0 - 0.035, px0 + 0.035, oy_c - 0.18, oy_c + 0.18,
                         z1 + 0.12, z2 - 0.12, mat, c=0.014)
            _chamfer_box(mesh, px0 - 0.035, px0 + 0.035, oy_c - 0.18, oy_c + 0.18,
                         z3 + 0.12, z4 - 0.12, mat, c=0.014)

    # 3. Engaged carved sculptural / figure-bracket side facing the centre opening (|y| = 2.00 .. 2.40)
    # Rises cleanly vertical to z = 5.44 (matching pavilion-front.jpg where the front piers stand tall
    # before the heavy curved brackets leap inward!). Horizontal joints offset 1.5 cm from main shaft.
    fig_cy = cy - y_sign * 0.40     # +/-2.20
    fig_hy = 0.20                   # spans |y| = 2.00 .. 2.40
    fig_hx = hx - 0.07              # 0.33..0.35
    dz = 0.015

    # Moulded pedestal (2.265 .. 2.86)
    _chamfer_box(mesh, cx - fig_hx, cx + fig_hx, fig_cy - fig_hy, fig_cy + fig_hy,
                 z1 + dz, 2.86, mat, c=0.02, cap_bot=False)
    # Recessed sculptural figure niche backing (2.86 .. 5.20)
    if y_sign > 0:
        back_y0, back_y1 = cy - 0.46, cy - 0.20   # 2.14 .. 2.40
        fig_y0, fig_y1 = cy - 0.60, cy - 0.44     # 2.00 .. 2.16
    else:
        back_y0, back_y1 = cy + 0.20, cy + 0.46   # -2.40 .. -2.14
        fig_y0, fig_y1 = cy + 0.44, cy + 0.60     # -2.16 .. -2.00
    mesh.box(cx - fig_hx, cx + fig_hx, back_y0, back_y1, 2.86, 5.20, mat)

    # Sculpted vertical relief figure / yali-pilaster inside the niche (2.88 .. 5.16)
    _chamfer_box(mesh, cx - 0.16, cx + 0.16, fig_y0 + 0.02, fig_y1, 2.88, 3.62, mat, c=0.02)
    _chamfer_box(mesh, cx - 0.20, cx + 0.20, fig_y0, fig_y1, 3.62, 4.56, mat, c=0.024)
    _chamfer_box(mesh, cx - 0.15, cx + 0.15, fig_y0 + 0.02, fig_y1, 4.56, 5.16, mat, c=0.02)

    # Bold horizontal cornice capital cap across the figure side right under the corbels (5.20 .. 5.56)
    con_ya = cy - 0.62 if y_sign > 0 else cy + 0.18
    con_yb = cy - 0.18 if y_sign > 0 else cy + 0.62
    _chamfer_box(mesh, cx - fig_hx - 0.03, cx + fig_hx + 0.03, con_ya, con_yb,
                 5.20, 5.54, mat, c=0.022)

    # 4. Main pier upper capital cornice & outer-aisle bracket (5.56 .. 6.38)
    _chamfer_box(mesh, cx - hx - 0.035, cx + hx + 0.035, oy_c - hy - 0.035, oy_c + hy + 0.035,
                 z6, 5.88, mat, c=0.022, cap_bot=False)
    core_hx, core_hy = hx, hy
    mesh.box(cx - core_hx, cx + core_hx, oy_c - core_hy, oy_c + core_hy, 5.88, z_outer_beam_bot, mat)
    # Outward bracket supporting outer-aisle transverse beam (+y_sign)
    _pushpapothikai_arm(mesh, cx, oy_c, 5.94, z_outer_beam_bot, 0, y_sign, core_hy, 0.80, 0.18, mat, bud=True)
    # Longitudinal brackets along +/-X (5.94 .. 6.38)
    if not is_west_front:
        _pushpapothikai_arm(mesh, cx, oy_c, 5.94, z_outer_beam_bot, -1, 0, core_hx, 0.84, 0.18, mat, bud=True)
    if not is_east_end:
        _pushpapothikai_arm(mesh, cx, oy_c, 5.94, z_outer_beam_bot, 1, 0, core_hx, 0.84, 0.18, mat, bud=True)

    # 5. Heavy stepped stone corbels leaning inward over the centre opening (5.55 .. 7.56)!
    # Measured from oy_c = +/-2.80 inward (-y_sign):
    #   Course 1 (5.55..6.04): carved yali/bracket console leaning to |y| = 1.92 (0.88 m from oy_c)
    #   Course 2 (6.05..6.54): heavy stepped corbel leaning to |y| = 1.80 (1.00 m from oy_c)
    #   Course 3 (6.55..7.04): heavy stepped corbel leaning to |y| = 1.70 (1.10 m from oy_c)
    #   Course 4 (7.05..7.56): crowning heavy pushpapothikai bracket leaning to |y| = 1.62 (1.18 m from oy_c)
    # Strictly >= 1.62 m from axis (clear of bull |y| <= 1.30!).
    up_hx = hx - 0.04
    _chamfer_box(mesh, cx - up_hx, cx + up_hx, oy_c - hy + 0.02, oy_c + hy - 0.02,
                 z_outer_beam_bot, z_corbel_top, mat, c=0.015, cap_bot=False, cap_top=False)

    in_dir = -y_sign
    c_hw = 0.26 if (is_west_front or is_east_end) else 0.22
    _heavy_corbel_course(mesh, cx, oy_c, 5.55, 6.04, 0, in_dir, hy, 0.88, c_hw, mat)
    _heavy_corbel_course(mesh, cx, oy_c, 6.05, 6.54, 0, in_dir, hy, 1.00, c_hw - 0.01, mat)
    _heavy_corbel_course(mesh, cx, oy_c, 6.55, 7.04, 0, in_dir, hy, 1.10, c_hw - 0.02, mat)
    _pushpapothikai_arm(mesh, cx, oy_c, 7.05, z_corbel_top, 0, in_dir, hy, 1.18, c_hw - 0.03, mat, bud=True)

    # Upper longitudinal brackets along +/-X under the raised nave longitudinal beams (7.05 .. 7.56)
    if not is_west_front:
        _pushpapothikai_arm(mesh, cx, oy_c, 7.05, z_corbel_top, -1, 0, up_hx, 0.84, 0.17, mat, bud=True)
    if not is_east_end:
        _pushpapothikai_arm(mesh, cx, oy_c, 7.05, z_corbel_top, 1, 0, up_hx, 0.84, 0.17, mat, bud=True)


def _build_plinth(x0, x1, y0, y1, floor, mat):
    """Monumental Dravidian plinth matching pavilion-front.jpg:
    wide projecting base course, tall plain wall of big stone blocks, deep shadowed recess,
    and thick overhanging floor slab (no small evenly spaced pilaster row).
    """
    s = Solid()

    # Sub-base buried in courtyard raised platform (0.00 .. 0.45)
    s.add(x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, 0.00, 0.36, mat)
    s.add(x0, x1, y0, y1, 0.36, 0.45, mat)

    # 1. Wide projecting base course (0.45 .. 0.70)
    s.add(x0, x1, y0, y1, 0.45, 0.65, mat)
    s.add(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, 0.65, 0.70, mat)

    # 2. Tall plain wall of big stone blocks (0.70 .. 1.44), stepped 0.19 m inside wide base
    w_in = 0.19
    s.add(x0 + w_in, x1 - w_in, y0 + w_in, y1 - w_in, 0.70, 1.06, mat)
    s.add(x0 + w_in + 0.05, x1 - w_in - 0.05, y0 + w_in + 0.05, y1 - w_in - 0.05, 1.06, 1.09, mat)
    s.add(x0 + w_in, x1 - w_in, y0 + w_in, y1 - w_in, 1.09, 1.44, mat)

    # Staggered vertical ashlar stone-block joints on the two tall wall courses
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    for off in (-4.1, -1.6, 1.2, 3.9):
        s.cut(x0 + w_in - 0.01, x0 + w_in + 0.03, cy + off - 0.015, cy + off + 0.015, 0.70, 1.06)
        s.cut(x1 - w_in - 0.03, x1 - w_in + 0.01, cy + off - 0.015, cy + off + 0.015, 0.70, 1.06)
        s.cut(cx + off - 0.015, cx + off + 0.015, y0 + w_in - 0.01, y0 + w_in + 0.03, 0.70, 1.06)
        s.cut(cx + off - 0.015, cx + off + 0.015, y1 - w_in - 0.03, y1 - w_in + 0.01, 0.70, 1.06)
    for off in (-4.8, -2.5, 0.1, 2.7, 4.7):
        s.cut(x0 + w_in - 0.01, x0 + w_in + 0.03, cy + off - 0.015, cy + off + 0.015, 1.09, 1.44)
        s.cut(x1 - w_in - 0.03, x1 - w_in + 0.01, cy + off - 0.015, cy + off + 0.015, 1.09, 1.44)
        s.cut(cx + off - 0.015, cx + off + 0.015, y0 + w_in - 0.01, y0 + w_in + 0.03, 1.09, 1.44)
        s.cut(cx + off - 0.015, cx + off + 0.015, y1 - w_in - 0.03, y1 - w_in + 0.01, 1.09, 1.44)

    # 3. Deep shadowed recess (1.44 .. 1.65) — 0.39 m inset from base edge for bold dark shadow band!
    s.add(x0 + 0.39, x1 - 0.39, y0 + 0.39, y1 - 0.39, 1.44, 1.65, mat)

    # 4. Thick projecting floor slab (1.65 .. floor = 1.95)
    s.add(x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, 1.65, 1.81, mat)
    s.add(x0 + 0.15, x1 - 0.15, y0 + 0.15, y1 - 0.15, 1.81, 1.84, mat)
    s.add(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, 1.84, floor, mat)

    return s.mesh()


def _ceiling_panel(mesh, x0, x1, y0, y1, z, mat, rotate_90=False):
    """Single painted ceiling panel facing DOWN (-Z normal) with clean UVs."""
    pts = [(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)]
    if rotate_90:
        uv = [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)]
    else:
        uv = [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)]
    mesh.poly(pts, mat, uv=uv)


def build(ctx):
    D = ctx.D

    def bounds(path):
        return [D.v(f"{path}.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]

    x0, x1, y0, y1 = bounds("nandi_mandapa")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    floor = D.v("nandi_mandapa.floor_z")
    outer_top = D.v("nandi_mandapa.outer_roof_top_z")
    centre_top = D.v("nandi_mandapa.centre_roof_top_z")
    x_offs = D.v("nandi_mandapa.pillar_grid_xy_offsets")
    y_offs = D.v("nandi_mandapa.pillar_grid_y_offsets")

    p = ctx.part("nandi-mandapa", "nandi-mandapa", "nayaka", "approximate")

    # Key vertical datums matching pavilion-front.jpg:
    z_out_beam_bot = 6.38      # soffit of outer-aisle deep plain stone beams (0.72 m high -> 7.10)
    z_out_beam_top = 6.96      # underside of outer roof deck
    z_out_ceil = 6.90          # outer painted ceiling panels (6 cm below deck underside)
    z_nave_corbel_top = 7.56   # top of heavy stepped corbels
    z_nave_beam_bot = 7.42     # interior raised nave beam soffit (1.47 m above bull!)
    z_nave_slab_bot = 7.95     # underside of the 0.45 m thick plain top slab (7.95 .. 8.40)
    z_nave_ceil = 7.89         # raised painted ceiling panels (6 cm below top slab underside)

    # ------------------------------------------------------------------
    # 1. MONUMENTAL MOULDED PLINTH (z = 0.0 .. 1.95)
    # ------------------------------------------------------------------
    p.vis.extend(_build_plinth(x0, x1, y0, y1, floor, STONE))

    # ------------------------------------------------------------------
    # 2. 4 x 4 PILLARS (slender outer rows y = +/-5.4, massive 1.2 m centre piers y = +/-2.6)
    # ------------------------------------------------------------------
    vis_pillars = Mesh()
    for ix, ox in enumerate(x_offs):
        for iy, oy in enumerate(y_offs):
            px, py = cx + ox, cy + oy
            if iy in (1, 2):
                _build_centre_pier(
                    vis_pillars, px, py, floor,
                    z_out_beam_bot, z_nave_corbel_top,
                    y_sign=(1 if oy > 0 else -1),
                    is_centre_bay=(ix in (1, 2)),
                    is_west_front=(ix == 0),
                    is_east_end=(ix == 3),
                    mat=STONE,
                )
            else:
                # Slender outer pillar with compact short brackets (flush on outer faces)
                arm_dirs = [
                    (-1, 0, 0.25 if ix == 0 else 0.46),
                    (1, 0, 0.25 if ix == 3 else 0.46),
                    (0, 1, 0.46 if iy == 0 else 0.24),
                    (0, -1, 0.24 if iy == 0 else 0.46),
                ]
                _build_outer_pillar(vis_pillars, px, py, floor, z_out_beam_bot, arm_dirs, STONE)
    p.vis.extend(vis_pillars)

    # ------------------------------------------------------------------
    # 3. PLAIN DEEP STONE BEAMS, FLUSH SIDE ROOFS & BIG-BLOCK STEPPED RAISED CENTRE
    # ------------------------------------------------------------------
    roof = Solid()

    # Side roofs almost flush with outer faces of corner pillars (overhang <= 0.14 m; no curved eave!)
    ext_x0, ext_x1 = cx + x_offs[0] - 0.33, cx + x_offs[3] + 0.33   # +/-5.73 from cx (113.42 .. 124.88)
    ext_y0, ext_y1 = cy + y_offs[0] - 0.33, cy + y_offs[3] + 0.33   # -5.73 .. +5.73

    # Outer perimeter beams (y = +/-5.4, z = 6.38 .. 6.96)
    for oy in (y_offs[0], y_offs[3]):
        py = cy + oy
        roof.add(ext_x0, ext_x1, py - 0.21, py + 0.21, z_out_beam_bot, z_out_beam_bot + 0.20, STONE)
        roof.add(ext_x0, ext_x1, py - 0.27, py + 0.27, z_out_beam_bot + 0.20, z_out_beam_top, STONE)

    # Outer-aisle interior longitudinal beams along centre pier outer lines (y = +/-2.80)
    for y_sign in (-1, 1):
        py = cy + y_sign * 2.80
        roof.add(ext_x0, ext_x1, py - 0.34, py + 0.34, z_out_beam_bot, z_out_beam_top, STONE)

    # Outer-aisle transverse granite beams (along all 4 x_offs, spanning south & north outer aisles)
    for ox in x_offs:
        px = cx + ox
        for ya, yb in ((cy + y_offs[0] - 0.25, cy - 2.46),
                       (cy + 2.46, cy + y_offs[3] + 0.25)):
            roof.add(px - 0.21, px + 0.21, ya, yb, z_out_beam_bot, z_out_beam_bot + 0.20, STONE)
            roof.add(px - 0.27, px + 0.27, ya, yb, z_out_beam_bot + 0.20, z_out_beam_top, STONE)

    # Side roof wings (North & South): deep plain stone beam (6.38..7.10) + thin flat top lip (7.10..7.20)
    wing_in = 3.16
    for ya, yb in ((ext_y0, cy - wing_in), (cy + wing_in, ext_y1)):
        roof.add(ext_x0, ext_x1, ya, yb, z_out_beam_top, 7.10, STONE)
        # Deep plain outer perimeter beam (0.72 m high, almost flush with corner pillars)
        roof.add(ext_x0, ext_x0 + 0.40, ya, yb, z_out_beam_bot, 7.10, STONE)
        roof.add(ext_x1 - 0.40, ext_x1, ya, yb, z_out_beam_bot, 7.10, STONE)
        if ya < cy:
            roof.add(ext_x0, ext_x1, ya, ya + 0.40, z_out_beam_bot, 7.10, STONE)
        else:
            roof.add(ext_x0, ext_x1, yb - 0.40, yb, z_out_beam_bot, 7.10, STONE)
        # Thin flat lip on top (0.10 m thick, projecting 6 cm past the plain beam)
        lip_ya = ya - 0.06 if ya < cy else ya
        lip_yb = yb + 0.06 if ya > cy else yb
        roof.add(ext_x0 - 0.06, ext_x1 + 0.06, lip_ya, lip_yb, 7.10, outer_top, STONE)

    # ------------------------------------------------------------------
    # 4. RAISED CENTRE: BIG PLAIN STEPPED STONE BLOCKS (z = 7.10 .. 8.40)
    # ------------------------------------------------------------------
    # Matching pavilion-front.jpg closely:
    # - Lower wide step (~7.1 m wide: y = -3.56 .. +3.54, z = 7.10 .. 7.64) resting on centre piers & side roofs
    # - Middle step (~6.4 m wide: y = -3.22 .. +3.18, z = 7.64 .. 8.00), open across |y| < 1.66 on west front!
    # - Long plain massive top slab (0.45 m thick: z = 7.95 .. 8.40), spanning cleanly across the wide opening
    #   with outer shoulders stepping down cleanly like the real weathered granite blocks in the photo!
    open_half = 1.66

    # Massive stepped abutment blocks along North & South sides of raised centre
    for y_sign in (-1, 1):
        # Lower step (~7.1 m total across both sides: south -3.56, north +3.54; height 7.10..7.64)
        low_out = cy + 3.54 if y_sign > 0 else cy - 3.56
        low_in = cy + 2.38 if y_sign > 0 else cy - 2.38
        lya, lyb = (low_in, low_out) if y_sign > 0 else (low_out, low_in)
        roof.add(ext_x0 - 0.04, ext_x1 + 0.04, lya, lyb, 7.10, 7.64, STONE)

        # Middle step (~6.4 m total across both sides: south -3.22, north +3.18; height 7.64..8.00)
        # Stays OPEN across |y| < open_half (1.66) so the opening rises right up to the top slab!
        mid_out = cy + 3.18 if y_sign > 0 else cy - 3.22
        mid_in = cy + open_half if y_sign > 0 else cy - open_half
        mya, myb = (mid_in, mid_out) if y_sign > 0 else (mid_out, mid_in)
        roof.add(ext_x0 + 0.02, ext_x1 - 0.02, mya, myb, 7.64, 8.00, STONE)

        # Raised nave interior longitudinal coffer beams resting right on top of the stepped corbels!
        # Inner beam face at |y| = 1.62 -> makes the centre ceiling bay 3.16 m x 3.24 m (SQUARE, circular medallion!)
        cb_ya = cy + 1.62 if y_sign > 0 else cy - 2.40
        cb_yb = cy + 2.40 if y_sign > 0 else cy - 1.62
        roof.add(ext_x0 + 0.42, ext_x1 - 0.42, cb_ya, cb_yb, z_nave_corbel_top, z_nave_slab_bot, STONE)
        # Slightly narrower lower soffit lip along the interior nave beam (7.42 .. 7.56, |y| = 1.72..2.40)
        sb_ya = cy + 1.72 if y_sign > 0 else cy - 2.40
        sb_yb = cy + 2.40 if y_sign > 0 else cy - 1.72
        roof.add(ext_x0 + 0.42, ext_x1 - 0.42, sb_ya, sb_yb, z_nave_beam_bot, z_nave_corbel_top, STONE)

    # Interior raised transverse granite beams across nave at ox = -1.9, +1.9, and east end +5.4
    for ox in (x_offs[1], x_offs[2], x_offs[3]):
        px = cx + ox
        roof.add(px - 0.24, px + 0.24, cy - 2.40, cy + 2.40, z_nave_beam_bot, z_nave_beam_bot + 0.22, STONE)
        roof.add(px - 0.32, px + 0.32, cy - 2.40, cy + 2.40, z_nave_beam_bot + 0.22, z_nave_slab_bot, STONE)

    # Recessed front ceiling-edge stop beam (set 0.32 m behind west face, z = 7.76..7.95)
    # so the west front opening rises cleanly to z = 7.95 at the facade while hiding raw ceiling edge from outside!
    roof.add(ext_x0 + 0.32, ext_x0 + 0.56, cy - open_half - 0.04, cy + open_half + 0.04, 7.74, z_nave_slab_bot, STONE)

    # Long plain massive top slab (0.45 m thick: z = 7.95 .. centre_top = 8.40)
    # Clean bold block (~5.5 m wide: y = -2.68 .. +2.82) resting directly on the 6.4 m middle step
    # (slight uneven block ends, no tiny stair-stepped shoulders).
    roof.add(ext_x0 + 0.06, ext_x1 - 0.06, cy - 2.68, cy + 2.82, z_nave_slab_bot, centre_top, STONE)

    # Subtle staggered vertical ashlar joints on the big plain blocks of the west raised centre
    for jy in (-2.75, 2.78):
        roof.cut(ext_x0 - 0.06, ext_x0 + 0.04, cy + jy - 0.015, cy + jy + 0.015, 7.10, 7.64)
    for jy in (-2.25, 2.30):
        roof.cut(ext_x0, ext_x0 + 0.08, cy + jy - 0.015, cy + jy + 0.015, 7.64, 8.00)
    for jy in (-1.45, 1.52):
        roof.cut(ext_x0 + 0.04, ext_x0 + 0.11, cy + jy - 0.015, cy + jy + 0.015, 7.95, centre_top)

    p.vis.extend(roof.mesh())

    # ------------------------------------------------------------------
    # 5. PAINTED CEILING PANELS (9 COFFERED BAYS, FACING DOWN WITH UVs)
    # ------------------------------------------------------------------
    ceil = Mesh()
    for ix in range(3):
        xa_c = cx + x_offs[ix]
        xb_c = cx + x_offs[ix + 1]
        for iy in range(3):
            ya_c = cy + y_offs[iy]
            yb_c = cy + y_offs[iy + 1]
            if iy == 1:
                # Raised central nave bays (z = 7.89, 6 cm below top slab underside 7.95)
                # Centre bay (ix=1): X = 3.16 m, Y = 3.28 m -> virtually square so medallion is circular!
                px0 = (ext_x0 + 0.54) if ix == 0 else (xa_c + 0.30)
                px1 = xb_c - 0.30
                py0, py1 = cy - 1.64, cy + 1.64
                _ceiling_panel(ceil, px0, px1, py0, py1, z_nave_ceil, CEIL, rotate_90=(ix == 1))
            else:
                # Outer aisle bays (z = 6.90, 6 cm below outer roof slab underside 6.96)
                px0, px1 = xa_c + 0.25, xb_c - 0.25
                if iy == 0:
                    py0, py1 = ya_c + 0.25, cy - 3.12
                else:
                    py0, py1 = cy + 3.12, yb_c - 0.25
                _ceiling_panel(ceil, px0, px1, py0, py1, z_out_ceil, CEIL, rotate_90=(ix != 1))
    p.vis.extend(ceil)

    # ------------------------------------------------------------------
    # 6. SIMPLE COLLISION BOXES (Part.col ONLY: plinth, 16 pillar boxes, simple roof slabs)
    # ------------------------------------------------------------------
    p.col.box(x0, x1, y0, y1, 0.0, floor, STONE)
    for ox in x_offs:
        for iy, oy in enumerate(y_offs):
            px, py = cx + ox, cy + oy
            if iy in (1, 2):
                p.col.box(px - 0.42, px + 0.42, py - 0.60, py + 0.60, floor, z_out_beam_bot, STONE)
            else:
                p.col.box(px - 0.22, px + 0.22, py - 0.22, py + 0.22, floor, z_out_beam_bot, STONE)
    p.col.box(x0, x1, y0, cy - 2.0, z_out_beam_bot, outer_top, STONE)
    p.col.box(x0, x1, cy + 2.0, y1, z_out_beam_bot, outer_top, STONE)
    p.col.box(x0, x1, cy - 3.55, cy + 3.55, z_nave_beam_bot, centre_top, STONE)
