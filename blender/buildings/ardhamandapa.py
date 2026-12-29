"""The inner hall (ardhamandapa): interior rooms, stair to upper passage, side stairs, and orange-plastered east shukanasa."""
from lib.carvings import kudu
from lib.geom import Mesh, Solid
from lib.shapes import GUARD, balustrades, flight

from buildings import mahamandapa as hall

# Ruling: the two southern pillars are absorbed into the stair walls and each flight stays >= 0.75 m.
# That cannot fit the inferred 1.8 m footprint, so the stair is widened eastward and tagged approximate.
FLIGHT = 0.75
OUTER_WALL = 0.15
UPPER_WALL_TOP = 15.4

STONE = "granite"
DARK = "granite-dark"
SHUKA_WALL = "pavilion-granite"   # darker weathered ochre-brown plaster/stone matching photo & parapets
SHUKA_TRIM = "granite-tier"       # warm weathered carved relief tone matching tower tiers above


def stair_x(D):
    """(flight 2 x0, x1), (dividing wall x0, x1), (flight 1 x0, x1), outer wall x1."""
    a = D.v("ardhamandapa.interior_x_min")
    pillar = D.v("ardhamandapa.pillar_side")
    b = a + FLIGHT
    c = b + pillar
    d = c + FLIGHT
    return (a, b), (b, c), (c, d), d + OUTER_WALL


def _place_face(face, u0, v0, z0):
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


def _mini_pilaster(mesh, place, h, mat, w=0.34, proj=0.18):
    hw = w * 0.5
    _lbox(mesh, place, -hw * 1.45, hw * 1.45, -0.02, proj + 0.08, 0.0, h * 0.10, mat)
    _lbox(mesh, place, -hw, hw, -0.02, proj, h * 0.10, h * 0.86, mat)
    _lbox(mesh, place, -hw * 1.65, hw * 1.65, -0.02, proj + 0.14, h * 0.86, h, mat)


def _shrine_relief(mesh, place, w, h, d, mat, kind="sala", dark_niche=False):
    """Small orange-plastered kuta/sala shrine relief panel on the shukanasa front and flanks."""
    hw = w * 0.5
    # Base plinth + miniature shrine wall
    _lbox(mesh, place, -hw - 0.04, hw + 0.04, -0.02, d * 0.78, 0.0, h * 0.10, mat)
    _lbox(mesh, place, -hw, hw, -0.02, d * 0.70, h * 0.10, h * 0.52, mat)
    # Framed shallow shrine niche (avoid harsh black porthole windows on side flanks!)
    if dark_niche:
        _lbox(mesh, place, -hw * 0.28, hw * 0.28, d * 0.68, d * 0.74, h * 0.14, h * 0.44, DARK)
    else:
        for side in (-1, 1):
            ua, ub = sorted((side * hw * 0.36, side * hw * 0.54))
            _lbox(mesh, place, ua, ub, d * 0.66, d * 0.80, h * 0.12, h * 0.48, mat)
        _lbox(mesh, place, -hw * 0.36, hw * 0.36, d * 0.68, d * 0.73, h * 0.14, h * 0.44, STONE)
    # Projecting eave cornice + thin shadow band underneath
    _lbox(mesh, place, -hw - 0.06, hw + 0.06, d * 0.50, d * 0.88, h * 0.48, h * 0.54, DARK)
    _lbox(mesh, place, -hw - 0.12, hw + 0.12, -0.02, d * 0.98, h * 0.54, h * 0.65, mat)
    if kind == "kuta":
        _lbox(mesh, place, -hw * 0.82, hw * 0.82, -0.02, d * 0.86, h * 0.65, h * 0.85, mat)
        _lbox(mesh, place, -hw * 0.42, hw * 0.42, -0.02, d * 0.62, h * 0.85, h * 0.95, mat)
        _lbox(mesh, place, -0.08, 0.08, d * 0.20, d * 0.44, h * 0.95, h * 1.06, mat)
    else:
        _lbox(mesh, place, -hw * 0.96, hw * 0.96, -0.02, d * 0.88, h * 0.65, h * 0.86, mat)
        _lbox(mesh, place, -hw * 0.80, hw * 0.80, -0.02, d * 0.64, h * 0.86, h * 0.96, mat)
        for fu in (-hw * 0.55, 0.0, hw * 0.55):
            _lbox(mesh, place, fu - 0.06, fu + 0.06, d * 0.22, d * 0.42, h * 0.96, h * 1.08, mat)
    kp = lambda u, v, z: place(u, d * 0.76 + v, h * 0.54 + z)
    kudu.add(mesh, kp, min(w * 0.78, 0.72), h * 0.42, 0.22, mat)


def _dark_opening(mesh, place, w, h, mat, bars=2):
    """Deep dark rectangular doorway/hatch opening on the shukanasa front with bold pilasters & heavy hood."""
    hw = w * 0.5
    # Deep shadow cavity
    _lbox(mesh, place, -hw, hw, 0.02, 0.08, 0.0, h, DARK)
    # Stepped sill
    _lbox(mesh, place, -hw - 0.52, hw + 0.52, -0.02, 0.56, -0.28, 0.0, mat)
    # Bold flanking pilasters framing the dark aperture
    for side in (-1, 1):
        ua, ub = sorted((side * hw, side * (hw + 0.44)))
        _lbox(mesh, place, ua, ub, -0.02, 0.52, 0.0, h, mat)
        _lbox(mesh, place, ua - 0.14, ub + 0.14, -0.02, 0.62, h - 0.28, h, mat)
    # Heavy overhanging cornice hood with crisp dark underside shadow
    _lbox(mesh, place, -hw - 0.66, hw + 0.66, 0.08, 0.68, h - 0.02, h + 0.08, DARK)
    _lbox(mesh, place, -hw - 0.72, hw + 0.72, -0.02, 0.74, h + 0.08, h + 0.38, mat)
    _lbox(mesh, place, -hw - 0.52, hw + 0.52, -0.02, 0.54, h + 0.38, h + 0.58, mat)
    # Subtle dark recessed vertical mullions (keeps aperture strongly black from Nandi view)
    for i in range(1, bars + 1):
        bu = -hw + w * i / (bars + 1)
        _lbox(mesh, place, bu - 0.025, bu + 0.025, 0.10, 0.15, 0.0, h, DARK)


def build(ctx):
    walls(ctx)
    pillars(ctx)
    stair(ctx)
    side_stairs(ctx)
    interior(ctx)


def walls(ctx):
    D = ctx.D
    a = "ardhamandapa"
    x0 = D.v("vimana_walls.outer_width") / 2
    x1, half = D.v(f"{a}.x_max"), D.v(f"{a}.exterior_half_width")
    floor, ceiling, upper, roof = (D.v(f"{a}.{k}") for k in ("floor_z", "ceiling_z", "upper_floor_z", "roof_z"))
    ix0, ix1, iy0, iy1 = (D.v(f"{a}.interior_{k}") for k in ("x_min", "x_max", "y_min", "y_max"))
    p = ctx.part("ardhamandapa-walls", "ardhamandapa", "chola", "approximate")

    # Exact baseline solid (kept for BOTH interior visibility and unchanged collision!)
    s = Solid()
    s.add(x0, x1, -half, half, floor, roof, "granite")
    s.add(x0, x1, -half - 0.4, half + 0.4, ceiling, ceiling + 0.5, "granite")
    s.add(x0, x1, -half - 0.4, half + 0.4, roof - 0.6, roof, "granite")
    for x in (x0 + 1.2, x0 + 5.6):
        s.add(x, x + 0.5, -half - 0.15, half + 0.15, floor, roof - 0.6, "granite")
    s.cut(ix0, ix1, iy0, iy1, floor, ceiling)
    s.cut(ix0, ix1, iy0, iy1, upper, roof - 0.5)
    w, h = D.v(f"{a}.east_door_width") / 2, D.v(f"{a}.east_door_height")
    s.cut(ix1, x1 + 0.01, -w, w, floor, floor + h)
    w, h = D.v("sanctum.entry_width") / 2, D.v("sanctum.door_height")
    s.cut(x0 - 0.01, ix0, -w, w, floor, floor + h)
    cx, dw = D.v("side_stairs.door_x_centre"), D.v("side_stairs.door_clear_width") / 2
    land, dh = D.v("side_stairs.top_landing_z"), D.v("side_stairs.door_height")
    for lo, hi in ((-half - 0.5, iy0), (iy1, half + 0.5)):
        s.cut(cx - dw, cx + dw, lo, hi, floor, land + dh)
    q = "stair_between_ambulatories"
    y, w, h = (D.v(f"{q}.door_to_passage_{k}") for k in ("y_centre", "width", "height"))
    s.cut(x0 - 0.01, ix0, y - w / 2, y + w / 2, upper, upper + h)
    f2 = stair_x(D)[0]
    top = D.v(f"{q}.flight_2.y_top")
    turn = D.v(f"{q}.turn_landing_y")[1]
    s.cut(f2[0], f2[1], turn, top, ceiling, upper)
    shell = s.mesh()
    door = D.v(f"{a}.east_door_width") / 2
    sx, sw = D.v("side_stairs.door_x_centre"), D.v("side_stairs.door_clear_width") / 2
    reveals = [(sx - sw, sx + sw, lo, hi, floor, D.v("side_stairs.top_landing_z") + D.v("side_stairs.door_height"))
               for lo, hi in ((0.05 - half, iy0), (iy1, half - 0.05))]
    hall.paint_inside(shell, reveals + [(ix0, ix1, iy0, iy1, floor, ceiling),
                              (ix1, x1, -door, door, floor, floor + D.v(f"{a}.east_door_height"))])
    p.add(shell, vis=True, col=True)

    # ---- Upgraded visible exterior: orange-plastered two-storey shukanasa behind the parapet gap! ----
    # Sightline-verified against east-front-nandi-view-tiers.jpg & south-east-hall-porch-vimana.jpg:
    # From x=108, z=2.05 (flagpole/Nandi), the parapet gap frames z = 21.2..29.0 m at x = 21..24 m.
    # - Lower shukanasa storey (z = 12.42..24.10, x = 19.32..24.00, y = -7.8..+7.8): LOWER dark opening
    #   at z = 21.30..23.55 m directly above the porch roof line!
    # - Upper stepped shukanasa storey (z = 24.10..27.15, x = 12.22..21.00, y = -5.6..+5.6): UPPER dark
    #   opening at z = 24.45..26.55 m right above the lower opening, framed by pilasters & small shrine reliefs!
    m = Mesh()

    sx_front = 24.00
    sy_low = 7.75
    z_maha = D.v("mahamandapa.cornice_z")  # 12.40
    z_low_top = 24.05

    # 1. Lower weathered plastered shukanasa storey (sits cleanly on mahamandapa roof at z=12.42, wraps ardhamandapa roof)
    m.box(x1 + 0.02, sx_front, -sy_low, sy_low, z_maha + 0.02, z_low_top, SHUKA_WALL)
    m.box(x0 + 0.04, x1 + 0.04, -half + 0.05, half - 0.05, roof + 0.02, z_low_top, SHUKA_WALL)
    # Smooth weathered western corner piers on S & N flanks of ardhamandapa upper storey
    for side in (-1, 1):
        ya, yb = sorted((side * (half - 0.04), side * (half + 0.30)))
        m.box(x0 + 0.04, x0 + 3.90, ya, yb, 17.60, z_low_top, SHUKA_WALL)

    # Projecting cornice capping the lower shukanasa storey (z = 23.60 .. 24.22) with dark weathered top ledge
    m.box(x0 + 0.04, sx_front + 0.48, -sy_low - 0.44, sy_low + 0.44, z_low_top - 0.42, z_low_top - 0.04, SHUKA_TRIM)
    m.box(x0 + 0.04, sx_front + 0.48, -sy_low - 0.44, sy_low + 0.44, z_low_top - 0.04, z_low_top + 0.18, DARK)
    for ky in (-7.1, -5.2, 5.2, 7.1):
        _shrine_relief(m, _place_face("east", ky, sx_front + 0.04, z_low_top + 0.18), 1.30, 1.32, 0.72, SHUKA_TRIM,
                       kind="kuta" if abs(ky) > 6.2 else "sala")

    # East face of lower shukanasa (x = 24.00): LOWER dark opening (z = 21.15..23.52) + pilasters + relief panels
    pe_low = _place_face("east", 0.0, sx_front, 0.0)
    _lbox(m, pe_low, -2.25, 2.25, -0.02, 0.32, 19.60, z_low_top - 0.42, SHUKA_TRIM)
    _dark_opening(m, _place_face("east", 0.0, sx_front + 0.32, 21.15), 1.92, 2.34, SHUKA_TRIM, bars=2)
    for py in (-7.30, -5.35, -3.70, -2.35, 2.35, 3.70, 5.35, 7.30):
        _mini_pilaster(m, _place_face("east", py, sx_front, 20.60), z_low_top - 0.42 - 20.60, SHUKA_TRIM, w=0.38, proj=0.24)
    for ry in (-6.30, -4.52, -3.02, 3.02, 4.52, 6.30):
        _shrine_relief(m, _place_face("east", ry, sx_front, 21.25), 1.15, 2.15, 0.46, SHUKA_TRIM,
                       kind="sala" if abs(ry) < 5.0 else "kuta")
    # Horizontal string-course bands across lower east face
    _lbox(m, pe_low, -sy_low - 0.16, sy_low + 0.16, -0.02, 0.36, 20.55, 21.05, SHUKA_TRIM)
    _lbox(m, pe_low, -sy_low - 0.12, sy_low + 0.12, -0.02, 0.26, 17.50, 17.95, SHUKA_TRIM)

    # 2. Upper stepped weathered shukanasa storey (z = 24.22 .. 26.95, x = 12.22 .. 21.00, y = -5.5 .. +5.5)
    sx_up = 21.00
    sy_up = 5.45
    z_up0 = z_low_top + 0.18  # 24.23
    z_up1 = 26.95
    m.box(x0 + 0.04, sx_up, -sy_up, sy_up, z_up0, z_up1, SHUKA_WALL)
    m.box(x0 + 0.04, sx_up + 0.48, -sy_up - 0.40, sy_up + 0.40, z_up1 - 0.34, z_up1 - 0.06, SHUKA_TRIM)
    m.box(x0 + 0.04, sx_up + 0.48, -sy_up - 0.40, sy_up + 0.40, z_up1 - 0.06, z_up1 + 0.16, DARK)

    # East face of upper shukanasa (x = 21.00): UPPER dark opening (z = 24.42..26.36) directly above lower!
    pe_up = _place_face("east", 0.0, sx_up, 0.0)
    _lbox(m, pe_up, -1.96, 1.96, -0.02, 0.34, z_up0, z_up1 - 0.34, SHUKA_TRIM)
    _dark_opening(m, _place_face("east", 0.0, sx_up + 0.34, z_up0 + 0.20), 1.68, 1.92, SHUKA_TRIM, bars=2)
    for py in (-5.05, -3.55, -2.10, 2.10, 3.55, 5.05):
        _mini_pilaster(m, _place_face("east", py, sx_up, z_up0), z_up1 - 0.34 - z_up0, SHUKA_TRIM, w=0.34, proj=0.22)
    for ry in (-4.30, -2.82, 2.82, 4.30):
        _shrine_relief(m, _place_face("east", ry, sx_up, z_up0 + 0.18), 1.08, 2.00, 0.44, SHUKA_TRIM,
                       kind="sala" if abs(ry) < 3.4 else "kuta")
    for ky in (-4.8, -3.0, 3.0, 4.8):
        _shrine_relief(m, _place_face("east", ky, sx_up + 0.04, z_up1 + 0.16), 0.96, 0.82, 0.50, SHUKA_TRIM,
                       kind="kuta" if abs(ky) > 3.8 else "sala")

    # 3. South & north flanks of the protruding weathered shukanasa (seen in SE & NE photos)
    for face, sy in (("south", -1), ("north", 1)):
        def to_u(wx):
            return wx if face == "south" else -wx
        # Crisp mid-wall horizontal cornice belt at z=20.0..20.55 on S/N flanks with dark weathered top
        u_lo, u_hi = sorted((to_u(x0 + 0.04), to_u(sx_front + 0.12)))
        _lbox(m, _place_face(face, 0.0, sy * sy_low, 0.0), u_lo, u_hi, -0.02, 0.36, 20.00, 20.44, SHUKA_TRIM)
        _lbox(m, _place_face(face, 0.0, sy * sy_low, 0.0), u_lo, u_hi, -0.02, 0.36, 20.44, 20.55, DARK)
        for px in (16.8, 19.0, 21.2, 23.4):
            _mini_pilaster(m, _place_face(face, px, sy * sy_low, z_maha + 0.20),
                           20.00 - (z_maha + 0.20), SHUKA_TRIM, w=0.38, proj=0.20)
            _mini_pilaster(m, _place_face(face, px, sy * sy_low, 20.55),
                           z_low_top - 0.42 - 20.55, SHUKA_TRIM, w=0.34, proj=0.18)
        for rx in (17.9, 20.1, 22.3):
            _shrine_relief(m, _place_face(face, rx, sy * sy_low, 21.10), 1.24, 2.25, 0.36, SHUKA_TRIM,
                           kind="sala", dark_niche=False)
        for px in (13.4, 15.8, 18.2, 20.4):
            _mini_pilaster(m, _place_face(face, px, sy * sy_up, z_up0),
                           z_up1 - 0.34 - z_up0, SHUKA_TRIM, w=0.32, proj=0.16)
        for rx in (14.6, 17.0, 19.3):
            _shrine_relief(m, _place_face(face, rx, sy * sy_up, z_up0 + 0.18), 1.10, 1.95, 0.34, SHUKA_TRIM,
                           kind="kuta", dark_niche=False)

    p.add(m, vis=True, col=False)


def pillars(ctx):
    D = ctx.D
    p = ctx.part("ardhamandapa-pillars", "ardhamandapa", "chola", "derived")
    side = D.v("ardhamandapa.pillar_side") / 2
    floor, ceiling = D.v("ardhamandapa.floor_z"), D.v("ardhamandapa.ceiling_z")
    m = Mesh()
    s = Solid()
    for x, y in D.v("ardhamandapa.pillar_centres_xy"):
        if y < 0:  # the two southern pillars stand inside the stair walls
            continue
        hall.plain_pillar(m, x, y, floor, ceiling - floor - 0.55, half=side)
        s.add(x - side, x + side, y - side, y + side, floor, ceiling, "granite")
        s.add(x - side * 1.4, x + side * 1.4, y - side * 1.4, y + side * 1.4, ceiling - 0.5, ceiling, "granite")
    p.add(m)
    p.solid(s, vis=False, col=True)


def interior(ctx):
    """Beams, slabs, doorway mouldings, niches and lamps of the front hall."""
    D = ctx.D
    a = "ardhamandapa"
    floor, ceiling = D.v(f"{a}.floor_z"), D.v(f"{a}.ceiling_z")
    ix0, ix1, iy0, iy1 = (D.v(f"{a}.interior_{k}") for k in ("x_min", "x_max", "y_min", "y_max"))
    cx, dw = D.v("side_stairs.door_x_centre"), D.v("side_stairs.door_clear_width") / 2
    door_h = D.v("side_stairs.top_landing_z") + D.v("side_stairs.door_height") - floor
    (_, _), (_, _), (_, _), outer = stair_x(D)
    side = D.v(f"{a}.pillar_side") / 2
    xs = sorted({c[0] for c in D.v(f"{a}.pillar_centres_xy")})
    wall_north = max(c[1] for c in D.v(f"{a}.pillar_centres_xy") if c[1] < 0) + side

    p = ctx.part("ardhamandapa-interior", a, "chola", "approximate")
    m = Mesh()
    top = ceiling - 0.55
    for x in xs:  # the great beam over the pillars, and cross beams to both side walls
        m.box(x - 0.42, x + 0.42, wall_north - 0.02, iy1 + 0.02, top, ceiling + 0.01, hall.CEIL)
        # capital on the end of the stair wall, where the third pillar is built in
        hall.blocks(m, x, wall_north - side, floor, ((top - floor - 0.45, top - floor - 0.22, side * 1.25),
                                                      (top - floor - 0.22, top - floor + 0.01, side * 1.1)))
        for c in D.v(f"{a}.pillar_centres_xy"):
            if c[1] > 0:
                for x_a, x_b in ((ix0 - 0.02, x - 0.40), (x + 0.40, ix1 + 0.02)):
                    m.box(x_a, x_b, c[1] - 0.24, c[1] + 0.24, top + 0.06, ceiling + 0.005, hall.CEIL)
    for x_a, x_b in ((ix0, xs[0] - 0.43), (xs[0] + 0.43, ix1)):
        hall.ceiling_slabs(m, x_a, x_b, wall_north, iy1, ceiling, pitch=0.7)
    hall.floor_slabs(m, outer + 0.02, ix1, iy0, wall_north, floor, 21)
    hall.floor_slabs(m, ix0, ix1, wall_north + 0.02, iy1, floor, 22)
    hall.floor_slabs(m, ix1, D.v(f"{a}.x_max"), -D.v(f"{a}.east_door_width") / 2, D.v(f"{a}.east_door_width") / 2, floor, 23)

    hall.door_frame(m, hall.facing("-x", ix1, 0.0, floor), D.v(f"{a}.east_door_width") / 2, D.v(f"{a}.east_door_height"))
    # sanctum door: only the north jamb; the stair stands against the south one
    hall.door_frame(m, hall.facing("+x", ix0, 0.0, floor), D.v("sanctum.entry_width") / 2, D.v("sanctum.door_height"),
                    south=False)
    hall.door_frame(m, hall.facing("-y", cx, iy1, floor), dw, door_h)
    for s, x_a in ((1, outer), ):  # south side door: the stair block covers its west jamb
        u0 = cx + dw
        place = hall.facing("+y", cx, iy0, floor)
        hall._lbox(m, place, -(dw + 0.30), -dw, -0.02, 0.17, 0.0, door_h + 0.30, hall.STONE_IN)
        hall._lbox(m, place, -(dw + 0.30), cx - x_a, -0.02, 0.21, door_h, door_h + 0.30, hall.STONE_IN)
    # framed wall niches
    for place, fig in ((hall.facing("-x", ix1, 3.9, floor + 1.1), "deity_four_arm"),
                       (hall.facing("-y", 13.6, iy1, floor + 1.1), "deity_slim")):
        hall._framed_niche(m, place, 0.95, 2.5, hall.STONE_IN, fig_name=fig)
    for y in (2.0, 5.6):
        hall.wall_pilaster(m, hall.facing("+x", ix0, y, floor), ceiling - floor)
    p.add(m)

    lamps = ctx.part("ardhamandapa-lamps", "hall-lamps", "modern", "approximate")
    lm = Mesh()
    hall.hanging_lamp(lm, 14.9, 0.0, floor + 3.7, ceiling - 0.04)
    hall.hanging_lamp(lm, 15.1, 3.1, floor + 3.4, ceiling - 0.04)
    for y in (-0.75, 0.75):
        hall.standing_lamp(lamps, lm, ix0 + 0.3, y, floor + 0.015)
    lamps.add(lm)


def stair(ctx):
    D = ctx.D
    q = "stair_between_ambulatories"
    (a0, a1), (w0, w1), (b0, b1), outer = stair_x(D)
    floor = D.v(f"{q}.flight_1.z_bottom")
    mid = D.v(f"{q}.flight_1.z_top")
    upper = D.v(f"{q}.flight_2.z_top")
    bottom, turn = D.v(f"{q}.flight_1.y_bottom"), D.v(f"{q}.flight_1.y_top")
    back = D.v(f"{q}.turn_landing_y")[0]
    ceiling = D.v("ardhamandapa.ceiling_z")
    door_y, door_w = D.v(f"{q}.door_to_passage_y_centre"), D.v(f"{q}.door_to_passage_width")
    north = door_y + door_w / 2 + 0.2
    n = D.v(f"{q}.risers_total") // 2
    py = [c[1] for c in D.v("ardhamandapa.pillar_centres_xy") if c[1] < 0]
    wall_north = max(py) + D.v("ardhamandapa.pillar_side") / 2

    p = ctx.part("ambulatory-stair", "ambulatory-stair", "unknown", "approximate")
    flight(p, b0, b1, turn, bottom, "y", mid, floor, n, mat=hall.STONE_IN, base=floor)
    flight(p, a0, a1, turn, bottom, "y", mid, upper, n, mat=hall.STONE_IN, base=floor)
    s = Solid()
    s.add(a0, outer, back, turn, floor, mid, hall.STONE_IN)
    s.add(w0, w1, turn, wall_north, floor, ceiling, hall.STONE_IN)
    s.add(b1, outer, back, bottom, floor, ceiling, hall.STONE_IN)
    s.add(w0, w1, turn, north, upper, UPPER_WALL_TOP, hall.STONE_IN)
    s.add(a0, w1, door_y + door_w / 2 + 0.02, north, upper, UPPER_WALL_TOP, hall.STONE_IN)
    p.solid(s)


def side_stairs(ctx):
    D = ctx.D
    ss = "side_stairs"
    cx = D.v(f"{ss}.door_x_centre")
    land, uz = D.v(f"{ss}.top_landing_z"), D.v(f"{ss}.upper_flight.z_bottom")
    wall = -D.v(f"{ss}.door_wall_y")
    top0, top1 = -D.v(f"{ss}.top_landing_y")[1], -D.v(f"{ss}.top_landing_y")[0]
    u0, u1 = -D.v(f"{ss}.upper_flight.y_top"), -D.v(f"{ss}.upper_flight.y_bottom")
    m0, m1 = -D.v(f"{ss}.mid_landing_y")[1], -D.v(f"{ss}.mid_landing_y")[0]
    l0, l1 = -D.v(f"{ss}.lower_flight.y_top"), -D.v(f"{ss}.lower_flight.y_bottom")
    uw, lw = D.v(f"{ss}.upper_flight.width") / 2, D.v(f"{ss}.lower_flight.width") / 2
    nu, nl = D.v(f"{ss}.upper_flight.risers"), D.v(f"{ss}.lower_flight.risers")
    half_up = D.v("main_base.mandapa_upapitha_half_width")

    for side, name in ((-1, "south"), (1, "north")):
        p = ctx.part(f"side-stair-{name}", "side-stair", "chola", "approximate")

        def span(a, b):
            return tuple(sorted((side * a, side * b)))

        def stair(x0, x1, a, b, za, zb, n, base):
            lo, hi = span(a, b)
            zl, zh = (za, zb) if side > 0 else (zb, za)
            flight(p, x0, x1, lo, hi, "y", zl, zh, n, base=base)
            balustrades(p, x0, x1, lo, hi, "y", zl, zh, base=base)

        p.box(cx - uw, cx + uw, *span(wall, top1), uz, land, "granite")
        stair(cx - uw, cx + uw, u0, u1, land, uz, nu, uz)
        p.box(cx - lw, cx + lw, *span(half_up, m1), 0, uz, "granite")
        stair(cx - lw, cx + lw, l0, l1, uz, 0, nl, 0.0)
        for x in (cx - uw - GUARD, cx + uw):
            p.box(x, x + GUARD, *span(wall, top1), land, land + 0.7, "granite", col=False)
            p.rail(x, x + GUARD, *span(wall, top1), land)
        for x in (cx - lw - GUARD, cx + lw):
            p.box(x, x + GUARD, *span(m0, m1), uz, uz + 0.7, "granite", col=False)
            p.rail(x, x + GUARD, *span(m0, m1), uz)
        for x0, x1 in ((cx - lw, cx - uw - GUARD), (cx + uw + GUARD, cx + lw)):
            p.box(x0, x1, *span(m0 - GUARD, m0), uz, uz + 0.7, "granite", col=False)
            p.rail(x0, x1, *span(m0 - GUARD, m0), uz)
