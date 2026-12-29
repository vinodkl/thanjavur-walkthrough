"""The great hall (mahamandapa): carved east front, split high parapets, long pilastered side walls & interior pillars."""
import math
import random

from lib.carvings import figures, kudu
from lib.geom import Mesh, Solid

PARAPET = 0.6
PILASTER_STEP = 2.6

STONE = "granite"
DARK = "granite-dark"
PARAPET_MAT = "pavilion-granite"   # darker weathered plaster/stone nearest the photo (not bright orange stucco!)
BASE_STONE = "granite-base"


def _place_face(face, u0, v0, z0):
    """Wall-local place(u, v, z) -> (x, y, z) with u right, v outward, z up (u x z = v)."""
    if face == "east":
        return lambda u, v, z: (v0 + v, u0 + u, z0 + z)
    if face == "south":
        return lambda u, v, z: (u0 + u, v0 - v, z0 + z)
    return lambda u, v, z: (u0 - u, v0 + v, z0 + z)


def _lbox(mesh, place, u0, u1, v0, v1, z0, z1, mat):
    p000 = place(u0, v0, z0)
    p100 = place(u1, v0, z0)
    p110 = place(u1, v1, z0)
    p010 = place(u0, v1, z0)
    p001 = place(u0, v0, z1)
    p101 = place(u1, v0, z1)
    p111 = place(u1, v1, z1)
    p011 = place(u0, v1, z1)
    mesh.poly([p010, p110, p111, p011], mat)
    mesh.poly([p100, p000, p001, p101], mat)
    mesh.poly([p000, p010, p011, p001], mat)
    mesh.poly([p110, p100, p101, p111], mat)
    mesh.poly([p001, p011, p111, p101], mat)
    mesh.poly([p010, p000, p100, p110], mat)


def _pilaster(mesh, place, h, mat, shaft_w=0.40, proj=0.22, rich=True):
    """Square brahmakanta Chola pilaster: stepped oma base, shaft, flared abacus & bevelled bracket potika."""
    hw = shaft_w * 0.5
    z_base = h * 0.11
    z_cap0 = h * 0.84
    z_brk0 = h * 0.90

    _lbox(mesh, place, -hw * 1.60, hw * 1.60, -0.02, proj + 0.12, 0.0, z_base * 0.55, mat)
    _lbox(mesh, place, -hw * 1.32, hw * 1.32, -0.02, proj + 0.06, z_base * 0.55, z_base, mat)
    _lbox(mesh, place, -hw, hw, -0.02, proj, z_base, z_cap0, mat)
    if rich:
        _lbox(mesh, place, -hw * 1.08, hw * 1.08, proj - 0.01, proj + 0.03, z_cap0 - 0.42, z_cap0 - 0.08, mat)

    _lbox(mesh, place, -hw * 1.25, hw * 1.25, -0.02, proj + 0.06, z_cap0, z_cap0 + (z_brk0 - z_cap0) * 0.45, mat)
    _lbox(mesh, place, -hw * 2.05, hw * 2.05, -0.02, proj + 0.18, z_cap0 + (z_brk0 - z_cap0) * 0.45, z_brk0, mat)

    bw_bot, bw_top = hw * 1.45, hw * 2.85
    b0 = place(-bw_bot, -0.02, z_brk0)
    b1 = place(bw_bot, -0.02, z_brk0)
    b2 = place(bw_bot, proj + 0.16, z_brk0)
    b3 = place(-bw_bot, proj + 0.16, z_brk0)
    t0 = place(-bw_top, -0.02, h)
    t1 = place(bw_top, -0.02, h)
    t2 = place(bw_top, proj + 0.22, h)
    t3 = place(-bw_top, proj + 0.22, h)
    mesh.poly([b3, b2, t2, t3], mat)
    mesh.poly([b0, b3, t3, t0], mat)
    mesh.poly([b2, b1, t1, t2], mat)
    mesh.poly([t0, t3, t2, t1], mat)
    mesh.poly([b3, b0, b1, b2], mat)


def _framed_niche(mesh, place, w, h, mat, fig_name="deity_four_arm"):
    """Carved Chola wall niche with deep shadowed backing, half-pilasters, eave, kudu canopy & figure."""
    hw = w * 0.5
    _lbox(mesh, place, -hw, hw, 0.02, 0.06, 0.0, h, DARK)
    _lbox(mesh, place, -hw - 0.26, hw + 0.26, -0.02, 0.38, -0.32, 0.0, mat)
    _lbox(mesh, place, -0.34, 0.34, 0.05, 0.32, 0.0, 0.28, mat)
    for side in (-1, 1):
        u_a, u_b = sorted((side * hw, side * (hw + 0.22)))
        _lbox(mesh, place, u_a, u_b, -0.02, 0.36, 0.0, h, mat)
        _lbox(mesh, place, u_a - 0.04, u_b + 0.04, -0.02, 0.42, h - 0.26, h, mat)
    _lbox(mesh, place, -hw - 0.34, hw + 0.34, -0.02, 0.46, h, h + 0.26, mat)
    _lbox(mesh, place, -hw - 0.22, hw + 0.22, -0.02, 0.38, h + 0.26, h + 0.42, mat)
    canopy_place = lambda u, v, z: place(u, v + 0.14, z + h + 0.38)
    kudu.add(mesh, canopy_place, w * 1.18, 0.92, 0.34, mat)
    fig_h = min(h - 0.42, 2.38)
    fig_place = lambda u, v, z: place(u, v + 0.08, z + 0.26)
    figures.add(mesh, fig_name, fig_place, fig_h, mat)


def _kapota_cornice(mesh, place, u0, u1, z0, z1, proj, mat, kudu_us=()):
    """Curved overhanging Chola kapota cornice with architrave, dwarf frieze, curved droop & kudus."""
    h = z1 - z0
    _lbox(mesh, place, u0, u1, -0.02, proj * 0.32, z0, z0 + h * 0.22, mat)
    _lbox(mesh, place, u0, u1, -0.02, proj * 0.20, z0 + h * 0.22, z0 + h * 0.42, DARK)
    zk0 = z0 + h * 0.42
    zk_h = h * 0.46
    # Top curved overhanging kapota + dark under-soffit band
    _lbox(mesh, place, u0, u1, -0.02, proj * 0.88, zk0 + 0.04 * zk_h, zk0 + 0.20 * zk_h, DARK)
    prof = [
        (0.20 * proj, zk0 + 0.08 * zk_h),
        (0.68 * proj, zk0 + 0.16 * zk_h),
        (0.98 * proj, zk0 + 0.38 * zk_h),
        (1.00 * proj, zk0 + 0.68 * zk_h),
        (0.84 * proj, zk0 + 0.96 * zk_h),
        (0.00 * proj, zk0 + 1.00 * zk_h),
    ]
    n = len(prof)
    v_a = [place(u0, v, z) for v, z in prof]
    v_b = [place(u1, v, z) for v, z in prof]
    for i in range(n - 1):
        mesh.poly([v_a[i], v_b[i], v_b[i + 1], v_a[i + 1]], mat)
    mesh.poly(v_a, mat)
    mesh.poly(v_b[::-1], mat)
    _lbox(mesh, place, u0, u1, -0.02, proj * 0.72, zk0 + zk_h, z1, mat)
    for ku in kudu_us:
        kp = lambda u, v, z, _ku=ku: place(_ku + u, proj * 0.78 + v, zk0 + 0.14 * zk_h + z)
        kudu.add(mesh, kp, 0.58, zk_h * 1.15, 0.26, mat)


def build(ctx):
    D = ctx.D
    m = "mahamandapa"
    x0, x1 = D.v(f"{m}.x_min"), D.v(f"{m}.x_max")
    half, floor = D.v(f"{m}.half_width_wall"), D.v(f"{m}.floor_z")
    cornice, parapet = D.v(f"{m}.cornice_z"), D.v(f"{m}.front_parapet_top_z")
    door_w, door_h = D.v(f"{m}.east_door_width") / 2, D.v(f"{m}.east_door_height")
    inner_w, inner_h = D.v(f"{m}.inner_door_width") / 2, D.v(f"{m}.inner_door_height")
    west_w = D.v("ardhamandapa.east_door_width") / 2
    west_h = D.v("ardhamandapa.east_door_height")
    main = [D.v(f"{m}.main_hall.{k}") for k in ("x_min", "x_max", "y_min", "y_max", "ceiling_z")]
    east = [D.v(f"{m}.east_hall.{k}") for k in ("x_min", "x_max", "y_min", "y_max", "ceiling_z")]

    p = ctx.part("mahamandapa-walls", "mahamandapa", "chola", "approximate")

    # ---- Exact baseline collision solid (unchanged!) ----
    s_col = Solid()
    s_col.add(x0, x1, -half, half, floor, cornice, "granite")
    y = x0 + 0.8
    while y < x1 - 1.0:
        s_col.add(y, y + 0.5, -half - 0.15, half + 0.15, floor, cornice - 0.6, "granite")
        y += PILASTER_STEP
    s_col.add(x0, x1, -half - 0.45, half + 0.45, cornice - 0.6, cornice, "granite")
    for hx0, hx1, hy0, hy1, ceiling in (main, east):
        s_col.cut(hx0, hx1, hy0, hy1, floor, ceiling)
    s_col.cut(x0 - 0.01, main[0], -west_w, west_w, floor, floor + west_h)
    s_col.cut(main[1], east[0], -inner_w, inner_w, floor, floor + inner_h)
    s_col.cut(east[1], x1 + 0.01, -door_w, door_w, floor, floor + door_h)
    s_col.add(east[0], x1, -half, half, cornice, parapet, "stucco")
    s_col.cut(east[0] + PARAPET, x1 - PARAPET, -half + PARAPET, half - PARAPET, cornice, parapet)
    p.solid(s_col, vis=False, col=True)

    # ---- Visible structural shell: exact interior rooms & doors, split high parapets with clean central gap ----
    gap_half = 3.75  # 7.50 m central gap framing the ardhamandapa shukanasa (matches east-front-porch-stair.jpg)
    s_vis = Solid()
    s_vis.add(x0, x1, -half, half, floor, cornice, STONE)
    # Keep central roof deck over east gap at 11.20 m (above 11.0 m ceiling, clear sightline to ardhamandapa!)
    s_vis.cut(east[0] - 0.01, x1 + 0.01, -gap_half, gap_half, 11.20, cornice + 0.01)
    for hx0, hx1, hy0, hy1, ceiling in (main, east):
        s_vis.cut(hx0, hx1, hy0, hy1, floor, ceiling)
    s_vis.cut(x0 - 0.01, main[0], -west_w, west_w, floor, floor + west_h)
    s_vis.cut(main[1], east[0], -inner_w, inner_w, floor, floor + inner_h)
    s_vis.cut(east[1], x1 + 0.01, -door_w, door_w, floor, floor + door_h)

    px0 = east[0] + 1.0  # x = 52.2 .. 67.2
    for side in (-1, 1):
        ya, yb = sorted((side * gap_half, side * half))
        s_vis.add(px0, x1, ya, yb, cornice, cornice + 0.44, PARAPET_MAT)
        s_vis.add(px0 + 0.14, x1 - 0.14, ya + 0.14, yb - 0.14, cornice + 0.44, parapet - 0.24, PARAPET_MAT)
        # Weathered dark upper parapet band & top coping (matches rain-darkened parapet tops in photos!)
        s_vis.add(px0 + 0.14, x1 - 0.14, ya + 0.14, yb - 0.14, parapet - 0.24, parapet, DARK)
        s_vis.cut(px0 + 0.75, x1 - 0.75, ya + 0.75, yb - 0.75, cornice + 0.44, parapet + 0.01)
    for side in (-1, 1):
        ya, yb = sorted((side * (half - 0.45), side * half))
        s_vis.add(x0, px0, ya, yb, cornice, cornice + 0.48, STONE)
    shell = s_vis.mesh()
    paint_inside(shell, [(hx0, hx1, hy0, hy1, floor, c) for hx0, hx1, hy0, hy1, c in (main, east)]
                 + [(x0, main[0], -west_w, west_w, floor, floor + west_h),
                    (main[1], east[0], -inner_w, inner_w, floor, floor + inner_h),
                    (east[1], x1, -door_w, door_w, floor, floor + door_h)])
    p.add(shell)

    # ---- Visible exterior articulation ----
    vm = Mesh()
    z_ent = cornice - 1.28  # 11.12
    wall_h = z_ent - floor  # 6.14

    # 1. EAST FRONT WALL (x = x1 = 67.2)
    for side in (-1, 1):
        for py in (11.82, 9.34, 8.20, 5.75):
            _pilaster(vm, _place_face("east", side * py, x1, floor), wall_h, STONE, shaft_w=0.42, proj=0.24, rich=True)
        _framed_niche(vm, _place_face("east", side * 10.58, x1, floor + 1.15), 1.06, 3.18, STONE,
                      fig_name="deity_four_arm" if side < 0 else "deity_slim")
        _framed_niche(vm, _place_face("east", side * 7.00, x1, floor + 1.15), 1.00, 3.05, STONE,
                      fig_name="deity_slim" if side < 0 else "deity_four_arm")
        # Heavy uneven overhanging cornice on each east wing
        ua, ub = sorted((side * gap_half, side * (half + 0.64)))
        k_us = [side * v for v in (11.82, 10.58, 9.34, 8.20, 7.00, 5.75)]
        _kapota_cornice(vm, _place_face("east", 0.0, x1, 0.0), ua, ub, z_ent, cornice + 0.08, 0.86, STONE, kudu_us=k_us)
        # Rugged uneven stepped overhanging SE/NE corner stone blocks (matches weathered silhouette in photos)
        ca, cb = sorted((side * (half - 0.92), side * (half + 0.82)))
        vm.box(x1 - 0.20, x1 + 0.98, ca, cb, cornice - 0.86, cornice - 0.34, DARK)
        vm.box(x1 - 0.22, x1 + 1.04, ca, cb, cornice - 0.34, cornice - 0.04, STONE)
        vm.box(x1 - 0.14, x1 + 0.78, *sorted((side * (half - 0.82), side * (half + 0.68))), cornice - 0.04, cornice + 0.18, BASE_STONE)
        # Weathered dark-topped parapet: plinth belt, recessed shadow groove & dark weathered coping
        pa, pb = sorted((side * (gap_half + 0.14), side * (half - 0.14)))
        vm.box(x1 - 0.18, x1 - 0.04, pa, pb, cornice + 0.44, cornice + 0.62, PARAPET_MAT)
        vm.box(x1 - 0.16, x1 - 0.09, pa, pb, cornice + 0.62, cornice + 0.74, DARK)
        vm.box(x1 - 0.19, x1 - 0.06, pa, pb, cornice + 0.74, cornice + 0.90, PARAPET_MAT)
        vm.box(x1 - 0.22, x1 - 0.12, pa, pb, parapet - 0.24, parapet + 0.04, DARK)

    # Bold dark stone entrance portal frame around east doorway (x = 67.2, y = +/-1.20)
    for side in (-1, 1):
        ja, jb = sorted((side * door_w, side * (door_w + 0.56)))
        vm.box(x1 - 0.02, x1 + 0.24, ja, jb, floor, floor + door_h + 0.36, DARK)
    # Dark portal lintel & doorway soffit
    vm.box(x1 - 0.02, x1 + 0.30, -door_w - 0.64, door_w + 0.64, floor + door_h - 0.10, floor + door_h + 0.42, DARK)
    # Low stone edge trim inside east gap (stays at 11.20 m so sightline to ardhamandapa is unobstructed!)
    _lbox(vm, _place_face("east", 0.0, x1, 0.0), -gap_half, gap_half, -0.02, 0.26, 10.65, 11.20, STONE)

    # 2. SOUTH AND NORTH LONG OUTER WALLS (x = 19.3 .. 67.2, y = +/-12.18)
    for face, sy in (("south", -1), ("north", 1)):
        wy = sy * half

        def to_u(wx):
            return wx if face == "south" else -wx

        # 2a. Eastern ornate bay zone (x = 52.8 .. 67.2)
        for px in (66.65, 64.95, 62.65, 60.85, 58.55, 56.75, 54.45, 52.85):
            _pilaster(vm, _place_face(face, px, wy, floor), wall_h, STONE, shaft_w=0.40, proj=0.22, rich=True)
        for idx, nx in enumerate((63.80, 59.70, 55.60)):
            fn = "deity_four_arm" if idx % 2 == 0 else "deity_slim"
            _framed_niche(vm, _place_face(face, nx, wy, floor + 1.15), 1.02, 3.10, STONE, fig_name=fn)

        u_a, u_b = sorted((to_u(52.2), to_u(x1 + 0.48)))
        k_orn = [to_u(kx) for kx in (66.2, 63.8, 61.5, 59.7, 57.5, 55.6, 53.5)]
        _kapota_cornice(vm, _place_face(face, 0.0, wy, 0.0), u_a, u_b, z_ent, cornice + 0.06, 0.74, STONE, kudu_us=k_orn)

        ya, yb = sorted((sy * (half - 0.18), sy * (half - 0.06)))
        vm.box(px0 + 0.10, x1 - 0.10, ya, yb, cornice + 0.44, cornice + 0.62, PARAPET_MAT)
        vm.box(px0 + 0.12, x1 - 0.12, *sorted((sy * (half - 0.16), sy * (half - 0.09))), cornice + 0.62, cornice + 0.74, DARK)
        vm.box(px0 + 0.10, x1 - 0.10, ya, yb, cornice + 0.74, cornice + 0.90, PARAPET_MAT)
        vm.box(px0 + 0.14, x1 - 0.14, *sorted((sy * (half - 0.22), sy * (half - 0.12))), parapet - 0.24, parapet + 0.04, DARK)
        # Stepped corner return pilaster at western edge of front parapet (x = 52.2)
        vm.box(px0 - 0.04, px0 + 0.34, *sorted((sy * (half - 0.20), sy * (half + 0.02))), cornice + 0.42, parapet - 0.24, PARAPET_MAT)
        vm.box(px0 - 0.04, px0 + 0.34, *sorted((sy * (half - 0.20), sy * (half + 0.02))), parapet - 0.24, parapet + 0.04, DARK)

        # 2b. Long middle/west outer wall (x = 19.3 .. 52.2): simpler Chola pilaster rhythm & cornice
        x = x0 + 0.85
        while x < 52.0:
            _pilaster(vm, _place_face(face, x, wy, floor), wall_h, STONE, shaft_w=0.38, proj=0.18, rich=False)
            x += PILASTER_STEP

        for wx_slit in (31.2, 39.0, 44.2, 48.8):
            _lbox(vm, _place_face(face, wx_slit, wy, floor + 2.55), -0.45, 0.45, 0.02, 0.06, 0.0, 1.45, DARK)
            _lbox(vm, _place_face(face, wx_slit, wy, floor + 2.55), -0.58, -0.45, -0.02, 0.14, -0.10, 1.55, STONE)
            _lbox(vm, _place_face(face, wx_slit, wy, floor + 2.55), 0.45, 0.58, -0.02, 0.14, -0.10, 1.55, STONE)
            _lbox(vm, _place_face(face, wx_slit, wy, floor + 2.55), -0.62, 0.62, -0.02, 0.18, 1.45, 1.65, STONE)

        u_la, u_lb = sorted((to_u(x0), to_u(52.2)))
        _kapota_cornice(vm, _place_face(face, 0.0, wy, 0.0), u_la, u_lb, z_ent + 0.12, cornice, 0.54, STONE, kudu_us=())

        u_fa, u_fb = sorted((to_u(x0), to_u(x1)))
        _lbox(vm, _place_face(face, 0.0, wy, floor), u_fa, u_fb, -0.02, 0.24, 0.0, 0.42, BASE_STONE)

    p.add(vm, vis=True, col=False)

    interior(ctx)


# ---------------------------------------------------------------------------------------------------------------
# Inside. Source: Vinayaraj's two photos of the long hall (Commons, look only): composite pillars with a front
# colonnette, scroll and lion brackets along the central aisle, raised side aisles, flat stone-slab ceiling,
# stone floor slabs. Everything else (spacing, outer pillar order, walls, doorways) is approximate.
# ardhamandapa.py imports these helpers.
STONE_IN = "hall-granite"
UPPER = "hall-upper"
CEIL = "hall-ceiling"
BRASS = "mast-brass"
FLAME = "gilded"
PLATFORM = 0.75   # raised side aisles above the hall floor
PLATFORM_Y = 3.7  # their edge, either side of the central aisle
BEAM = 5.52       # underside of the beams above the floor


def paint_inside(mesh, boxes):
    """Gives the faces of a shell that lie on or in a room the indoor stone; outside faces keep theirs."""
    for i, face in enumerate(mesh.faces):
        pts = [mesh.verts[k] for k in face]
        c = [sum(p[a] for p in pts) / len(pts) for a in range(3)]
        for x0, x1, y0, y1, z0, z1 in boxes:
            if x0 - 0.005 <= c[0] <= x1 + 0.005 and y0 - 0.005 <= c[1] <= y1 + 0.005 and z0 - 0.005 <= c[2] <= z1 + 0.005:
                ceiling = max(p[2] for p in pts) - min(p[2] for p in pts) < 1e-3 and c[2] > z1 - 0.01
                mesh.mats[i] = CEIL if ceiling else STONE_IN
                break


def facing(way, x, y, z):
    """place(u, v, z) for a surface facing `way` (+x, -x, +y, -y): u along it, v out from it."""
    if way == "+x":
        return lambda u, v, w: (x + v, y + u, z + w)
    if way == "-x":
        return lambda u, v, w: (x - v, y - u, z + w)
    if way == "+y":
        return lambda u, v, w: (x - u, y + v, z + w)
    return lambda u, v, w: (x + u, y - v, z + w)


def side_profile(mesh, place, half_w, prof, mat):
    """A (v, z) outline, counter-clockwise, extruded across u = -half_w .. half_w."""
    a = [place(-half_w, v, z) for v, z in prof]
    b = [place(half_w, v, z) for v, z in prof]
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        mesh.poly([a[i], a[j], b[j], b[i]], mat)
    mesh.poly(a[::-1], mat)
    mesh.poly(b, mat)


def disc(mesh, place, r, depth, mat, n=12):
    """A round medallion on a surface: raised ring and boss."""
    def ring(rad, v):
        return [place(rad * math.cos(2 * math.pi * i / n), v, -rad * math.sin(2 * math.pi * i / n)) for i in range(n)]
    steps = [ring(r, -0.01), ring(r, depth), ring(r * 0.78, depth), ring(r * 0.72, depth * 0.3), ring(r * 0.34, depth * 0.3),
             ring(r * 0.2, depth * 1.6)]
    for a, b in zip(steps, steps[1:]):
        for i in range(n):
            j = (i + 1) % n
            mesh.poly([a[i], a[j], b[j], b[i]], mat)
    mesh.poly(steps[-1], mat)


def blocks(mesh, cx, cy, z, stack, mat=STONE_IN):
    """Square blocks one on another: (from, to, half width)."""
    for a, b, h in stack:
        mesh.box(cx - h, cx + h, cy - h, cy + h, z + a, z + b, mat)


def rearing_beast(name, mat):
    """The lion (bracket_beast_a) or horse (bracket_beast_b) that rears off an aisle pillar: u across, v out, z up,
    1.1 m tall from z = -0.04, out = -y like the pillar it belongs to."""
    m = Mesh()
    figures.add(m, name, lambda u, v, z: (u, -v, z - 0.04), 1.12, mat)
    return m


def rosette(mesh, place, r, mat):
    """A carved flower in a square frame, standing out from the face."""
    for a, b in ((-r, -r + 0.02), (r - 0.02, r)):
        _lbox(mesh, place, -r, r, -0.01, 0.028, a, b, mat)
        _lbox(mesh, place, a, b, -0.01, 0.028, -r + 0.02, r - 0.02, mat)
    for i in range(8):
        a = math.pi / 4 * i
        pts = [(math.cos(a + da) * r * k, math.sin(a + da) * r * k) for da, k in ((0, 0.22), (-0.34, 0.55), (0, 0.84), (0.34, 0.55))]
        tip = place((pts[1][0] + pts[3][0]) / 2, 0.034, (pts[1][1] + pts[3][1]) / 2)
        base = [place(u, -0.002, z) for u, z in pts]
        for k in range(4):
            mesh.poly([base[(k + 1) % 4], base[k], tip], mat)
    ring = [place(r * 0.18 * math.cos(math.pi / 3 * i), -0.002, r * 0.18 * math.sin(math.pi / 3 * i)) for i in range(6)]
    top = place(0.0, 0.045, 0.0)
    for k in range(6):
        mesh.poly([ring[(k + 1) % 6], ring[k], top], mat)


def aisle_pillar(low="bracket_beast_a", high="bracket_beast_b"):
    """One aisle pillar, built once round the pier's axis with the aisle toward -y and z = 0 at the floor."""
    mesh = Mesh()
    pier, col = 0.0, -0.44
    blocks(mesh, 0, pier, 0, ((0.0, 0.22, 0.35), (0.22, 0.42, 0.31), (0.42, 2.95, 0.25), (2.95, 3.07, 0.31),
                              (3.07, 4.10, 0.23), (4.10, 4.25, 0.33), (4.25, 5.02, 0.23), (5.02, 5.16, 0.32),
                              (5.16, BEAM, 0.27)))
    for du, way in ((-0.25, "-x"), (0.25, "+x")):
        face = facing(way, du, pier, 0)
        _lbox(mesh, face, -0.19, 0.19, -0.01, 0.014, 0.62, 2.10, "hall-inscribed")  # lines of writing
        for a, b in ((0.56, 0.62), (2.10, 2.16)):
            _lbox(mesh, face, -0.22, 0.22, -0.01, 0.028, a, b, STONE_IN)
        rosette(mesh, facing(way, du, pier, 2.48), 0.20, STONE_IN)
    # slim front column: moulded foot, square, eight-sided and square shaft, capital
    blocks(mesh, 0, col, 0, ((0.0, 0.14, 0.20), (0.14, 0.27, 0.17), (0.27, 0.33, 0.18), (0.33, 1.20, 0.135),
                             (1.20, 1.28, 0.165)))
    mesh.revolve(0, col, [(1.27, 0.135), (1.34, 0.16), (1.40, 0.135), (2.10, 0.135), (2.16, 0.16), (2.22, 0.13)],
                 STONE_IN, n=8, phase=math.pi / 8)
    blocks(mesh, 0, col, 0, ((2.21, 2.52, 0.135), (2.52, 2.58, 0.16)))
    mesh.revolve(0, col, [(2.57, 0.11), (2.64, 0.19), (2.72, 0.13), (2.78, 0.12), (2.88, 0.22)],
                 STONE_IN, n=8, phase=math.pi / 8)
    blocks(mesh, 0, col, 0, ((2.88, 2.97, 0.23), (2.97, 3.08, 0.29)))
    # lower row of beasts on the column capital, upper row on a second moulded block
    beast = rearing_beast(low, UPPER)
    n = len(mesh.verts)
    mesh.extend(beast)
    mesh.verts[n:] = [(x * 1.1, col + 0.12 + y * 0.92, z * 1.08 + 3.11) for x, y, z in mesh.verts[n:]]
    blocks(mesh, 0, col + 0.06, 0, ((4.19, 4.27, 0.24), (4.27, 4.38, 0.30), (4.38, 4.46, 0.27)), UPPER)
    beast = rearing_beast(high, UPPER)
    n = len(mesh.verts)
    mesh.extend(beast)
    mesh.verts[n:] = [(x * 1.3, col + 0.10 + y * 0.86, z * 0.78 + 4.49) for x, y, z in mesh.verts[n:]]
    blocks(mesh, 0, col + 0.14, 0, ((4.45, 5.34, 0.15),), UPPER)
    blocks(mesh, 0, col, 0, ((5.30, 5.40, 0.27), (5.40, BEAM, 0.33)), UPPER)
    for way, du in (("+x", 0.2), ("-x", -0.2)):
        for c, depth in ((col, 0.12), (pier, 0.13)):
            side_profile(mesh, facing(way, du, c, 0), depth,
                         ((0.0, 5.08), (0.14, 5.18), (0.40, 5.34), (0.44, BEAM), (0.0, BEAM)), UPPER)
    return mesh


def plain_pillar(mesh, x, y, z, height, half=0.30):
    """The heavy plain order: square block, square and eight-sided shaft, cushion capital, bracket corbels."""
    k = half / 0.30
    top = height - 0.45
    blocks(mesh, x, y, z, ((0.0, 0.16, 0.38 * k), (0.16, 0.30, 0.34 * k), (0.30, 1.35, half)))
    blocks(mesh, x, y, z, ((top - 1.05, top - 0.50, half),))
    mesh.revolve(x, y, [(z + 1.34, half * 0.9), (z + 1.44, half * 1.04), (z + top - 1.14, half * 1.02),
                        (z + top - 1.04, half * 0.9)], STONE_IN, n=8, phase=math.pi / 8)
    mesh.revolve(x, y, [(z + top - 0.51, half * 0.85), (z + top - 0.40, half * 0.8), (z + top - 0.25, half * 1.22),
                        (z + top - 0.16, half * 1.0), (z + top - 0.10, half * 1.3)], STONE_IN, n=8, phase=math.pi / 8)
    blocks(mesh, x, y, z, ((top - 0.11, top, half * 1.42), (top, height, half * 0.9)))
    for way, dx, dy in (("+x", 1, 0), ("-x", -1, 0), ("+y", 0, 1), ("-y", 0, -1)):
        side_profile(mesh, facing(way, x + dx * half * 0.9, y + dy * half * 0.9, z), half * 0.62,
                     ((-0.02, top), (0.12, top), (0.20, top + 0.12), (0.38, top + 0.26), (0.40, height), (-0.02, height)),
                     STONE_IN)


def floor_slabs(mesh, x0, x1, y0, y1, z, seed):
    """Irregular worn slabs over a dark bed; the gaps between them are the joints."""
    rnd = random.Random(seed)
    mesh.poly([(x0, y0, z + 0.012), (x1, y0, z + 0.012), (x1, y1, z + 0.012), (x0, y1, z + 0.012)], "hall-joint")
    lines = [y0]
    while lines[-1] < y1 - 0.85:
        lines.append(lines[-1] + rnd.uniform(0.45, 0.85))
    lines.append(y1)
    for ya, yb in zip(lines, lines[1:]):
        lo, hi = x0, x0
        while hi < x1 - 1e-6:
            w = rnd.uniform(0.55, 1.45)
            lean = rnd.uniform(-0.09, 0.09)
            a_lo, a_hi = lo, hi
            lo, hi = a_lo + w, a_lo + w + lean
            if lo > x1 - 0.4:
                lo = hi = x1
            mat = "hall-floor" if rnd.random() < 0.68 else "hall-floor-dark"
            mesh.poly([(a_lo + 0.006, ya + 0.006, z + 0.024), (lo - 0.006, ya + 0.006, z + 0.024),
                       (hi - 0.006, yb - 0.006, z + 0.024), (a_hi + 0.006, yb - 0.006, z + 0.024)], mat)


def ceiling_slabs(mesh, x0, x1, y0, y1, z, pitch=0.95):
    """Long stone slabs laid across, alternately deeper, below the flat ceiling."""
    n = max(1, round((x1 - x0) / pitch))
    step = (x1 - x0) / n
    for i in range(n):
        drop = 0.10 if i % 2 else 0.04
        mesh.box(x0 + i * step + 0.02, x0 + (i + 1) * step - 0.02, y0 - 0.01, y1 + 0.01, z - drop, z + 0.02, CEIL)
        rnd = random.Random(int(x0 * 100) * 97 + int(y0 * 10) + i)
        for _ in range(int((y1 - y0) / 1.4) + 1):  # pale flakes where the soot has come away
            x, y, r = x0 + (i + rnd.uniform(0.3, 0.7)) * step, rnd.uniform(y0 + 0.1, y1 - 0.1), rnd.uniform(0.012, 0.045)
            mesh.poly([(x - r, y, z - drop - 0.011), (x - r * 0.2, y + r * 2.3, z - drop - 0.011), (x + r * 0.5, y + r * 0.6, z - drop - 0.011),
                       (x + r * 0.2, y - r * 1.5, z - drop - 0.011)], "hall-flake")


def wall_pilaster(mesh, place, height, w=0.36):
    h = w / 2
    for u, a, b, v in ((h * 1.5, 0.0, 0.30, 0.22), (h, 0.30, height - 0.55, 0.14), (h * 1.3, height - 0.55, height - 0.40, 0.20),
                       (h * 1.8, height - 0.40, height - 0.22, 0.26)):
        _lbox(mesh, place, -u, u, -0.02, v, a, b, STONE_IN)
    side_profile(mesh, place, h * 1.1, ((-0.02, height - 0.22), (0.24, height - 0.22), (0.42, height), (-0.02, height)),
                 STONE_IN)


def door_frame(mesh, place, half, height, south=True, north=True):
    """Stepped mouldings round an opening; `place` is centred on the door at floor level."""
    sides = [s for s, on in ((-1, south), (1, north)) if on]
    for s in sides:
        for a, b, v in ((0.0, 0.14, 0.20), (0.14, 0.30, 0.12), (0.30, 0.44, 0.17)):
            u0, u1 = sorted((s * (half + a), s * (half + b)))
            _lbox(mesh, place, u0, u1, -0.02, v, 0.0, height + b, STONE_IN)
        u0, u1 = sorted((s * (half - 0.0), s * (half + 0.52)))
        _lbox(mesh, place, u0, u1, -0.02, 0.26, 0.0, 0.32, STONE_IN)
    lo = -half if south else half * 0.0
    for a, b, v in ((0.0, 0.14, 0.21), (0.14, 0.30, 0.13), (0.30, 0.44, 0.18)):
        _lbox(mesh, place, lo, half, -0.02, v, height + a, height + b, STONE_IN)
    _lbox(mesh, place, lo - 0.2, half + 0.62, -0.02, 0.30, height + 0.44, height + 0.62, STONE_IN)
    _lbox(mesh, place, -0.14, 0.14, 0.17, 0.26, height + 0.05, height + 0.36, STONE_IN)


def hanging_lamp(mesh, x, y, z, top):
    """A plain brass bell lamp on a chain; z = the bowl."""
    mesh.cylinder(x, y, 0.014, z + 0.34, top + 0.02, BRASS, n=4)
    mesh.revolve(x, y, [(z + 0.20, 0.10), (z + 0.26, 0.07), (z + 0.35, 0.02)], BRASS, n=8)
    mesh.revolve(x, y, [(z - 0.10, 0.02), (z - 0.06, 0.07), (z, 0.19), (z + 0.035, 0.20)], BRASS, n=10)
    mesh.revolve(x, y, [(z + 0.03, 0.03), (z + 0.09, 0.035), (z + 0.21, 0.008)], FLAME, n=6)
    for i in range(3):
        a = 2.1 * i
        mesh.cylinder(x + 0.085 * math.cos(a), y + 0.085 * math.sin(a), 0.007, z + 0.03, z + 0.22, BRASS, n=3)


def standing_lamp(part, mesh, x, y, z):
    mesh.revolve(x, y, [(z, 0.19), (z + 0.06, 0.17), (z + 0.12, 0.07), (z + 0.20, 0.035), (z + 0.70, 0.05),
                        (z + 0.76, 0.03), (z + 1.15, 0.03), (z + 1.20, 0.17), (z + 1.25, 0.18), (z + 1.28, 0.05),
                        (z + 1.42, 0.02), (z + 1.48, 0.05)], BRASS, n=10)
    for i in range(5):
        a = 2 * math.pi * i / 5
        mesh.revolve(x + 0.14 * math.cos(a), y + 0.14 * math.sin(a), [(z + 1.25, 0.018), (z + 1.33, 0.004)], FLAME, n=4)
    part.col.cylinder(x, y, 0.19, z, z + 1.3, BRASS, n=6)


def guardian(part, mesh, place, name, h):
    """A door guardian on a low pedestal between two pilasters."""
    w = figures.WIDTH[name] * h
    _lbox(mesh, place, -w / 2 - 0.12, w / 2 + 0.12, -0.02, figures.DEPTH[name] * h + 0.12, 0.0, 0.45, STONE_IN)
    for s in (-1, 1):
        wall_pilaster(mesh, lambda u, v, z, s=s: place(u + s * (w / 2 + 0.22), v, z), h + 0.75, w=0.26)
    _lbox(mesh, place, -w / 2 - 0.45, w / 2 + 0.45, -0.02, 0.46, h + 0.75, h + 0.92, STONE_IN)
    figures.add(mesh, name, lambda u, v, z: place(u, v, z + 0.44), h, STONE_IN)
    a, b = place(-w / 2 - 0.12, 0.0, 0.0), place(w / 2 + 0.12, figures.DEPTH[name] * h + 0.12, h)
    part.col.box(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), a[2], b[2], STONE_IN)


def interior(ctx):
    D = ctx.D
    m = "mahamandapa"
    x0, x1 = D.v(f"{m}.x_min"), D.v(f"{m}.x_max")
    floor = D.v(f"{m}.floor_z")
    inner_w, inner_h = D.v(f"{m}.inner_door_width") / 2, D.v(f"{m}.inner_door_height")
    door_w, door_h = D.v(f"{m}.east_door_width") / 2, D.v(f"{m}.east_door_height")
    west_w, west_h = D.v("ardhamandapa.east_door_width") / 2, D.v("ardhamandapa.east_door_height")
    half = D.v(f"{m}.main_hall.pillar_side") / 2
    halls = [{k: D.v(f"{m}.{name}.{k}") for k in ("x_min", "x_max", "y_min", "y_max", "ceiling_z", "pillar_x", "pillar_y")}
             for name in ("main_hall", "east_hall")]

    q = ctx.part("mahamandapa-pillars", m, "chola", "approximate")
    p = ctx.part("mahamandapa-interior", m, "chola", "approximate")
    pm, qm = Mesh(), Mesh()
    # the two animals change places from one pillar to the next
    pillars = (aisle_pillar(), aisle_pillar("bracket_beast_b", "bracket_beast_a"))
    ctx.instances = getattr(ctx, "instances", [])
    for n, hall in enumerate(halls):
        a, b, ya, yb, ceil = (hall[k] for k in ("x_min", "x_max", "y_min", "y_max", "ceiling_z"))
        xs = hall["pillar_x"]
        rows = [abs(y) for y in hall["pillar_y"] if abs(y) > 3]
        px0, px1 = (a + 2.0, b - 1.4) if n == 0 else (a + 1.8, b - 1.8)
        # raised side aisles with a moulded edge
        for s in (-1, 1):
            deck = Solid()
            for z0, z1, out in ((0.0, 0.16, 0.14), (0.16, 0.30, 0.06), (0.30, 0.56, 0.0), (0.56, 0.75, 0.12)):
                lo, hi = sorted((s * (PLATFORM_Y - out), s * (yb + 0.02)))
                deck.add(px0 - out, px1 + out, lo, hi, floor + z0, floor + z1, STONE_IN)
            p.solid(deck, col=False)
            lo, hi = sorted((s * (PLATFORM_Y - 0.12), s * yb))
            p.col.box(px0 - 0.12, px1 + 0.12, lo, hi, floor, floor + PLATFORM, STONE_IN)
        # the photographs show the aisle pillars about twice as close as the six rows: one more between each pair
        aisle_xs = (sorted(xs + [(c + d) / 2 for c, d in zip(xs, xs[1:])]) if n == 0 else [55.5, 58.0, 60.5, 63.0])
        for k, x in enumerate(aisle_xs):
            for s in (-1, 1):
                ctx.instances.append(dict(
                    name=f"mahamandapa-aisle-pillar-{n}-{k}-{'n' if s > 0 else 's'}", key=f"mahamandapa-aisle-pillar-{'ab'[k % 2]}",
                    mesh=pillars[k % 2], position=(x, s * 2.30, floor), turn=0.0 if s > 0 else math.pi, scale=(1, 1, 1),
                    props=dict(era="chola", part=m, confidence="approximate", shared=1)))
                q.col.box(x - 0.32, x + 0.32, *sorted((s * 1.66, s * 2.62)), floor, ceil, "granite")
        for x in xs:
            for s in (-1, 1):
                for y in rows:
                    plain_pillar(qm, x, s * y, floor + PLATFORM, BEAM - PLATFORM, half=half * 0.72)
                    q.col.box(x - half * 0.8, x + half * 0.8, s * y - half * 0.8, s * y + half * 0.8,
                              floor + PLATFORM, ceil, "granite")
            # cross beams from the aisle beams to the walls
            for s in (-1, 1):
                lo, hi = sorted((s * 2.30, s * (yb + 0.02)))
                pm.box(x - 0.24, x + 0.24, lo, hi, floor + BEAM + 0.02, ceil + 0.01, CEIL)
        for s in (-1, 1):
            lo, hi = sorted((s * 1.98, s * 2.66))
            pm.box(a - 0.02, b + 0.02, lo, hi, floor + BEAM, ceil + 0.015, CEIL)
            # heavy drooping cornice over the brackets, with its row of small blocks
            prof = ((2.02, BEAM + 0.30), (1.62, BEAM + 0.24), (1.40, BEAM + 0.10), (1.36, BEAM - 0.02), (1.46, BEAM - 0.01),
                    (1.56, BEAM + 0.09), (2.02, BEAM + 0.09))
            ring = [[(x, s * v, floor + z) for v, z in prof] for x in (a - 0.02, b + 0.02)]
            for k in range(len(prof)):
                h = (k + 1) % len(prof)
                quad = [ring[0][k], ring[1][k], ring[1][h], ring[0][h]]
                pm.poly(quad if s < 0 else quad[::-1], UPPER)
            x = a + 0.3
            while x < b - 0.3:
                pm.box(x, x + 0.16, *sorted((s * 1.56, s * 2.0)), floor + BEAM + 0.29, ceil - 0.06, UPPER)
                x += 0.42
            for y in rows:
                lo, hi = sorted((s * (y - 0.26), s * (y + 0.26)))
                pm.box(a - 0.02, b + 0.02, lo, hi, floor + BEAM, ceil + 0.005, CEIL)
            # pilasters on the long walls, in line with the pillars
            way, wy = ("+y", ya) if s < 0 else ("-y", yb)
            for x in xs:
                wall_pilaster(pm, facing(way, x, wy, floor + PLATFORM), ceil - floor - PLATFORM)
        ceiling_slabs(pm, a, b, -1.99, 1.99, ceil, pitch=0.62)
        for s in (-1, 1):
            for lo, hi in zip([2.65] + [y + 0.25 for y in rows], [y - 0.25 for y in rows] + [yb]):
                ceiling_slabs(pm, a, b, *sorted((s * lo, s * hi)), ceil, pitch=1.6)
        floor_slabs(pm, a, b, -PLATFORM_Y + 0.14, PLATFORM_Y - 0.14, floor, 7 + n)
        for s in (-1, 1):  # the floor at both ends of the raised aisles
            for k, (x_a, x_b) in enumerate(((a, px0 - 0.13), (px1 + 0.13, b))):
                floor_slabs(pm, x_a, x_b, *sorted((s * (PLATFORM_Y - 0.14), s * yb)), floor, 40 + 4 * n + 2 * k + s)

    main, east = halls
    wx, ix, ox, ex = main["x_min"], main["x_max"], east["x_min"], east["x_max"]
    floor_slabs(pm, x0 - 0.0, wx, -west_w, west_w, floor, 31)
    floor_slabs(pm, ix, ox, -inner_w, inner_w, floor, 32)
    floor_slabs(pm, ex, x1 - 0.05, -door_w, door_w, floor, 33)
    door_frame(pm, facing("+x", wx, 0.0, floor), west_w, west_h)
    door_frame(pm, facing("-x", ix, 0.0, floor), inner_w, inner_h)
    door_frame(pm, facing("+x", ox, 0.0, floor), inner_w, inner_h)
    door_frame(pm, facing("-x", ex, 0.0, floor), door_w, door_h)
    # guardians flank the two inner doors as one walks in from the east
    for x in (wx, ox):
        guardian(p, pm, facing("+x", x, -3.15, floor), "dvarapala_left", 3.6)
        guardian(p, pm, facing("+x", x, 3.15, floor), "dvarapala_right", 3.6)
    for x, y in ((ix, -6.6), (ix, 6.6), (ex, -6.6), (ex, 6.6)):
        wall_pilaster(pm, facing("-x", x, y, floor), main["ceiling_z"] - floor, w=0.5)
    p.add(pm)
    q.add(qm)

    lamps = ctx.part("mahamandapa-lamps", "hall-lamps", "modern", "approximate")
    lm = Mesh()
    for x in (26.3, 35.5, 44.7, 58.0):
        hanging_lamp(lm, x, 0.0, floor + 3.9, main["ceiling_z"] - 0.04)
    for x in (wx + 0.9, ox + 0.9):
        for y in (-1.75, 1.75):
            standing_lamp(lamps, lm, x, y, floor + 0.015)
    lamps.add(lm)
