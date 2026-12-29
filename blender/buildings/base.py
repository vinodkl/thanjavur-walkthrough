"""The stone base under the vimana and halls: upapitha, adhishthana and the porch plinth.

Door steps of the two side entrances are cut into it here. The collision mesh is the plain stepped
block (collision_solid); the mouldings and animal friezes are visible geometry only.
The vimana's base appears in no photo below the top frieze: its courses are approximate.
"""
import inspect
import math

from lib.geom import Mesh, Solid

from buildings.vimana import (FACES, HIDDEN_EAST, RIGHT, carving, critter, face_box, outline, placer, quad_box,
                              surface, sweep, _standin_block)

MOULDING = 0.18  # projection of the plain moulding bands in the collision block
SIDE = 0.2  # how far the projecting bays of the upper base widen into the recesses


def sizes(D):
    return {
        "up": D.v("main_base.upapitha_width") / 2,
        "adh": D.v("main_base.adhishthana_width") / 2,
        "uz": D.v("main_base.upapitha_height"),
        "floor": D.v("main_base.interior_floor_z"),
    }


def cut_side_doors(s, D):
    x = D.v("side_stairs.door_x_centre")
    half = D.v("side_stairs.door_clear_width") / 2
    _, b = D.v("side_stairs.door_steps_y")
    land = D.v("side_stairs.top_landing_z")
    ardha = D.v("ardhamandapa.exterior_half_width")
    for side in (-1, 1):
        lo, hi = sorted((side * -b, side * ardha))
        s.cut(x - half, x + half, lo, hi, land, D.v("main_base.interior_floor_z"))


def collision_solid(D):
    z = sizes(D)
    up, adh, uz, floor = z["up"], z["adh"], z["uz"], z["floor"]
    mhalf = D.v("main_base.mandapa_upapitha_half_width")
    maha0, maha1 = D.v("mahamandapa.x_min"), D.v("mahamandapa.x_max")
    ardha = D.v("ardhamandapa.exterior_half_width")
    s = Solid()
    s.add(-up, up, -up, up, 0, uz, "granite")
    s.add(up, maha1, -mhalf, mhalf, 0, uz, "granite")
    s.add(-adh, adh, -adh, adh, uz, floor, "granite")
    s.add(adh, maha0, -ardha, ardha, uz, floor, "granite")
    s.add(maha0, maha1, -adh, adh, uz, floor, "granite")
    for h0, h1, proj in ((uz, uz + 0.5, MOULDING * 2), (uz + 1.1, uz + 1.6, MOULDING), (floor - 0.45, floor - 0.15, MOULDING)):
        s.add(-adh - proj, adh, -adh - proj, adh + proj, h0, h1, "granite")
        s.add(maha0, maha1, -adh - proj, adh + proj, h0, h1, "granite")
    cut_side_doors(s, D)
    return s


def core_solid(D):
    """The visible block behind the mouldings; its top is the terrace and the interior floor."""
    z = sizes(D)
    up, uz, floor = z["up"], z["uz"], z["floor"]
    half = D.v("vimana_walls.outer_width") / 2
    offs = {"recess": -D.v("vimana_walls.recess_depth"), "bhadra": D.v("vimana_walls.bhadra_projection")}
    mhalf = D.v("main_base.mandapa_upapitha_half_width")
    maha0, maha1 = D.v("mahamandapa.x_min"), D.v("mahamandapa.x_max")
    ardha = D.v("ardhamandapa.exterior_half_width")
    s = Solid()
    low = up - 0.46  # just behind the lowest step's cornice
    s.add(-low, low, -low, low, 0, uz, "granite")
    s.add(half, maha1 - 0.46, -mhalf + 0.46, mhalf - 0.46, 0, uz, "granite")
    thick = 0.04
    s.add(-half, half, -half, half, uz, floor, "granite")
    for face in FACES:
        for bay in D.v("vimana_walls.bays_along_face"):
            a0, a1, kind = bay["from"], bay["to"], bay["kind"]
            hidden = face == "east" and abs(a0 + a1) / 2 < HIDDEN_EAST - 1
            off = 0.0 if hidden or (face == "east" and kind == "bhadra") else offs.get(kind, 0.0)
            if kind == "karna":
                a0, a1 = (a0 - thick, a1) if a0 < 0 else (a0, a1 + thick)
            s.add(*face_box(face, a0, a1, half - 1.0, half + off + thick), uz, floor, "granite")
            if kind == "recess" and not hidden:
                s.cut(*face_box(face, a0, a1, half + off + thick, half + thick + 0.5), uz, floor)
    s.add(half, maha0, -ardha, ardha, uz, floor, "granite")
    s.add(maha0, maha1, -half - thick, half + thick, uz, floor, "granite")
    cut_side_doors(s, D)
    return s


def lowest_step(D):
    """(offset from the wall, z): foot course, inscribed dado, rolled cornice. Straight-sided."""
    top = sizes(D)["uz"]
    return ((2.91, -0.02), (2.91, 0.30), (2.84, 0.34), (2.65, 0.34), (2.65, top - 0.42), (2.91, top - 0.40),
            (2.94, top - 0.30), (2.88, top - 0.18), (2.72, top - 0.05), (2.58, top), (2.43, top))


def upper_courses(D):
    """Foot and lotus fillet, inscription course, half-round moulding, the animals' seat."""
    z = sizes(D)
    uz, floor = z["uz"], z["floor"]
    j0, k0, v0 = uz + 0.41, uz + 1.29, uz + 2.06
    half_round = [(0.76 + 0.39 * math.sin(math.pi * i / 8),
                   k0 + 0.04 + (v0 - k0 - 0.10) * (1 - math.cos(math.pi * i / 8)) / 2) for i in range(9)]
    return ((1.05, uz - 0.02), (1.05, uz + 0.20), (0.97, uz + 0.25), (1.03, uz + 0.30), (1.00, uz + 0.36),
            (0.93, j0), (0.93, k0), (1.03, k0), (1.03, k0 + 0.04), *half_round, (0.82, v0 - 0.06), (0.82, v0),
            (0.06, v0), (0.06, floor - 0.09), (0.34, floor - 0.08), (0.34, floor), (0.02, floor))


def sweep_courses(m, rings, profile):
    """Sweeps the upper courses; the flat inscribed course gets its own stone."""
    pts = [(rings(e), h) for e, h in profile]
    sweep(m, pts[:6], "granite")
    sweep(m, pts[5:7], "granite-inscribed")
    sweep(m, pts[6:], "granite")


def upapitha_ring(D, e):
    """The lowest step: square round the tower and on along both sides of the great hall."""
    up = D.v("main_base.upapitha_width") / 2
    mhalf = D.v("main_base.mandapa_upapitha_half_width")
    ardha = D.v("ardhamandapa.exterior_half_width")
    x1 = D.v("mahamandapa.x_max") - (2.91 - e)
    y = mhalf - (2.91 - e)
    r = up - (2.91 - e)
    return [(x1, ardha), (x1, y), (r, y), (r, r), (-r, r), (-r, -r), (r, -r), (r, -y), (x1, -y), (x1, -ardha)]


def horseshoe(m, place, w, h, d):
    """A small relief arch on the lowest cornice."""
    outer = ((-0.5, 0.0), (-0.34, 0.12), (-0.40, 0.55), (-0.2, 0.86), (0.0, 1.0), (0.2, 0.86), (0.40, 0.55),
             (0.34, 0.12), (0.5, 0.0))
    front = [place(a * w, d, b * h) for a, b in outer]
    back = [place(a * w, -0.05, b * h) for a, b in outer]
    m.poly(front[::-1], "granite")
    for i in range(len(outer) - 1):
        m.poly([back[i], back[i + 1], front[i + 1], front[i]], "granite")


def strung(ring, pitch):
    """(point-maker, index) at about `pitch` along every side of a ring; u along, v outward."""
    for a, b in zip(ring, ring[1:]):
        length = math.dist(a, b)
        if length < 0.6:
            continue
        tx, ty = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        count = max(1, round(length / pitch))
        for i in range(count):
            c = (i + 0.5) * length / count

            def pt(u, v, z, a=a, tx=tx, ty=ty, c=c):
                return (a[0] + tx * (c + u) + ty * v, a[1] + ty * (c + u) - tx * v, z)

            yield pt, i


def upapitha(m, D):
    uz = sizes(D)["uz"]
    rings = [(upapitha_ring(D, e), z) for e, z in lowest_step(D)]
    sweep(m, rings[:4], "granite")
    sweep(m, rings[3:5], "granite-inscribed")  # the flat dado carries lines of writing
    sweep(m, rings[4:], "granite")
    for pt, i in strung(upapitha_ring(D, 2.65), 0.72):
        quad_box(m, pt, -0.10, 0.10, -0.02, 0.13, 0.34, uz - 0.42, "granite")  # upright strip
    for pt, i in strung(upapitha_ring(D, 2.91), 1.44):
        horseshoe(m, lambda u, v, z, pt=pt: pt(u, v, z + uz - 0.40), 0.52, 0.38, 0.09)


def adhishthana(m, D):
    """The nine-bay upper base and its row of lions."""
    z = sizes(D)
    uz = z["uz"]
    sweep_courses(m, lambda e: outline(D, e, side=SIDE), upper_courses(D))

    yali = carving("yali", _standin_block)
    turns = "turn" in inspect.signature(yali).parameters
    seat, tall = uz + 2.06, 0.72
    block = 0.42
    half = D.v("vimana_walls.outer_width") / 2
    counts = {"bhadra": 12, "intermediate": 4, "karna": 4, "recess": 2}
    for face in FACES:
        for bay in D.v("vimana_walls.bays_along_face"):
            a0, a1, kind = bay["from"], bay["to"], bay["kind"]
            count = counts[kind]
            if face == "east":
                if abs(a0 + a1) / 2 < HIDDEN_EAST - 1:
                    continue
                if kind == "recess":
                    a0, a1 = (max(a0, HIDDEN_EAST), a1) if a0 > 0 else (a0, min(a1, -HIDDEN_EAST))
                    count = 1
            off = surface(D, face, (bay["from"] + bay["to"]) / 2) - half
            if kind == "recess":
                lo, hi = a0 + SIDE, a1 - SIDE
            else:
                lo, hi = a0 - SIDE, a1 + SIDE
                if kind == "karna":  # reach the tower's corner
                    lo, hi = (-half - 0.30, a1 + SIDE) if a0 < 0 else (a0 - SIDE, half + 0.30)
            d = half + off
            if kind != "recess":
                for k, along in enumerate((lo + block / 2, hi - block / 2)):
                    # the two faces meeting at a corner share it: one block sits a touch higher
                    lift = 0.015 if face in ("south", "north") and abs(along) > half else 0.0
                    place = placer(face, along, d + 0.04, seat)
                    quad_box(m, place, -block / 2, block / 2, 0.0, 0.46, 0, 0.44 + lift, "granite")
                    quad_box(m, place, -0.25, 0.25, 0.0, 0.52, 0.44 + lift, 0.52 + lift, "granite")
                    for z0, z1, u0, u1, v0, v1 in ((0.52, 0.62, 0.20, 0.18, 0.47, 0.44), (0.62, 0.69, 0.18, 0.11, 0.44, 0.34),
                                                   (0.69, 0.72, 0.11, 0.03, 0.34, 0.24)):  # rounded little roof
                        quad_box(m, place, -u0, u0, 0.0, v0, z0 + lift, z1 + lift, "granite", (-u1, u1, v1))
                    quad_box(m, place, -0.13, 0.13, 0.44, 0.53, 0.07, 0.36, "granite", (-0.07, 0.07, 0.51))
                lo, hi = lo + block, hi - block
            pitch = (hi - lo) / count
            for k in range(count):
                along = lo + (k + 0.5) * pitch
                # the two halves of a row look in towards its middle (positive turn = viewer's right)
                right_half = RIGHT[face] * (along - (lo + hi) / 2) > 0
                extra = (-0.8 if right_half else 0.8,) if turns else ()
                yali(m, placer(face, along, d + 0.055, seat), min(0.62, pitch * 1.02), tall, 0.46, "granite", *extra)


def hall_mouldings(m, D):
    """The same courses along the sides of the halls."""
    z = sizes(D)
    uz, floor = z["uz"], z["floor"]
    half = D.v("vimana_walls.outer_width") / 2
    maha0, maha1 = D.v("mahamandapa.x_min"), D.v("mahamandapa.x_max")
    ardha = D.v("ardhamandapa.exterior_half_width")
    for side in (0, 1):
        def ring(e, side=side):
            y, x0, x1 = half + e, maha0 - e, maha1 + e
            return ([(x0, -ardha), (x0, -y), (x1, -y), (x1, -ardha)],
                    [(x1, ardha), (x1, y), (x0, y), (x0, ardha)])[side]

        sweep_courses(m, ring, upper_courses(D))
    count = round((maha1 - maha0) / 0.56)
    for k in range(count):
        x = maha0 + (k + 0.5) * (maha1 - maha0) / count
        critter(m, placer("south", x, half + 0.08, uz + 2.06), 0.50, 0.70, 0.45)
        critter(m, placer("north", x, half + 0.08, uz + 2.06), 0.50, 0.70, 0.45)


def build(ctx):
    D = ctx.D
    z = sizes(D)
    floor = z["floor"]
    p = ctx.part("main-base", "main-base", "chola", D.conf("main_base.upapitha_width", "main_base.adhishthana_width",
                                                        "main_base.mandapa_upapitha_half_width", "ardhamandapa.exterior_half_width"))
    p.solid(collision_solid(D), vis=False)
    p.solid(core_solid(D), col=False)
    m = Mesh()
    upapitha(m, D)
    adhishthana(m, D)
    hall_mouldings(m, D)
    # The hall's lowest step ends short of the side stair's lower block, which left a groove across the
    # stair and a slot at the block's face: fill both, clear of the tower's own ledge.
    uz = z["uz"]
    x = D.v("side_stairs.door_x_centre") + D.v("side_stairs.lower_flight.width") / 2
    edge = D.v("main_base.mandapa_upapitha_half_width")
    for side in (-1, 1):
        lo, hi = sorted((side * (edge - 0.33), side * edge))
        m.box(14.75, x, lo, hi, uz - 0.5, uz, "granite")
        m.box(x - 0.4, x, lo, hi, -0.02, uz - 0.5, "granite")
    p.add(m)
    # side doorways step down through the wall line
    x = D.v("side_stairs.door_x_centre")
    half = D.v("side_stairs.door_clear_width") / 2
    a, b = D.v("side_stairs.door_steps_y")
    land = D.v("side_stairs.top_landing_z")
    for side in (-1, 1):  # the ramp and two risers inside each side door
        inner, outer = side * -b, side * -a
        lo, hi = sorted((inner, outer))
        za, zb = (land, floor) if side < 0 else (floor, land)
        p.col.ramp(x - half, x + half, lo, hi, "y", za, zb, "granite", base=land - 0.2)
        for i in range(2):
            top = land + (floor - land) * (i + 1) / 3
            c0 = abs(outer) - (abs(outer) - abs(inner)) * (i + 1) / 3
            lo2, hi2 = sorted((side * c0, inner))
            p.vis.box(x - half, x + half, lo2, hi2, land, top, "granite")

    porch = D.v("mukhamandapa_porch.floor_z")
    q = ctx.part("porch-base", "porch", "chola", "approximate")
    s_col = Solid()
    for part in ("west_part", "east_part"):
        x0, x1, y0, y1 = [D.v(f"mukhamandapa_porch.{part}.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]
        s_col.add(x0, x1, y0, y1, 0, porch, "granite")
    q.solid(s_col, vis=False, col=True)

    # Richly moulded visible porch base matching the hall adhishthana courses (stepped foot, flat dado,
    # inscribed flat course, thick half-round vritta-kumuda torus, recessed neck & top ledge).
    wx0, wx1 = D.v("mukhamandapa_porch.west_part.x_min"), D.v("mukhamandapa_porch.west_part.x_max")
    wy = D.v("mukhamandapa_porch.west_part.y_max")
    ex1, ey = D.v("mukhamandapa_porch.east_part.x_max"), D.v("mukhamandapa_porch.east_part.y_max")
    s_vis = Solid()
    s_vis.add(wx0, wx1, -wy, wy, 0.0, porch, "granite")
    s_vis.add(wx1, ex1, -ey, ey, 0.0, porch, "granite")
    q.solid(s_vis, vis=True, col=False)

    stair_x = D.v("mukhamandapa_porch.side_stairs.x_centre")
    stair_half = D.v("mukhamandapa_porch.side_stairs.width") / 2 + 0.06
    run = D.v("mukhamandapa_porch.side_stairs.y_run")
    slope = porch / (run[1] - run[0])
    xa, xb = stair_x - stair_half, stair_x + stair_half

    def porch_ring(e, z=None):
        # under the side stairs the mouldings are pushed back so that none shows above a step
        ec = e if z is None else min(e, max(0.0, (porch + 0.03 - z) / slope))
        return [
            (wx0 - 0.02, -wy - e),
            (xa, -wy - e),
            (xa, -wy - ec),
            (xb, -wy - ec),
            (xb, -wy - e),
            (wx1 + e, -wy - e),
            (wx1 + e, -ey - e),
            (ex1 + e, -ey - e),
            (ex1 + e, ey + e),
            (wx1 + e, ey + e),
            (wx1 + e, wy + e),
            (xb, wy + e),
            (xb, wy + ec),
            (xa, wy + ec),
            (xa, wy + e),
            (wx0 - 0.02, wy + e),
        ]

    # Stepped lower foot + recessed pilastered dado + rolled mid-ledge (z = 0.00 .. 1.76)
    pm = Mesh()
    low_prof = (
        (0.96, -0.02), (0.96, 0.42), (0.86, 0.46), (0.86, 0.64), (0.76, 0.70),
        (0.66, 0.78), (0.58, 0.82), (0.58, 1.42), (0.82, 1.46), (0.86, 1.58),
        (0.80, 1.68), (0.64, 1.76), (0.50, 1.76),
    )
    sweep(pm, [(porch_ring(e, h), h) for e, h in low_prof], "granite")
    # Vertical pilaster strips along lower dado & small horseshoe arches on lower ledge
    for pt, _ in strung(porch_ring(0.58), 0.76):
        quad_box(pm, pt, -0.10, 0.10, -0.02, 0.12, 0.82, 1.42, "granite")
    for pt, _ in strung(porch_ring(0.86), 1.48):
        horseshoe(pm, lambda u, v, z, pt=pt: pt(u, v, z + 1.44), 0.48, 0.34, 0.08)

    # Flat inscribed jagati course (1.76..2.42), thick half-round vritta-kumuda (2.42..3.38),
    # recessed shadowed kantha neck (3.38..3.94) and stepped top pattika ledge (3.94..4.50).
    k0, k1 = 2.46, 3.36
    half_round = [
        (0.46 + 0.50 * math.sin(math.pi * i / 10),
         k0 + (k1 - k0) * (1.0 - math.cos(math.pi * i / 10)) / 2.0)
        for i in range(11)
    ]
    mid_prof = (
        (0.52, 1.74), (0.52, 2.38), (0.64, 2.40), (0.64, k0),
    )
    torus_prof = (
        (0.64, k0), *half_round, (0.48, k1 + 0.04), (0.22, k1 + 0.08),
    )
    neck_prof = (
        (0.22, k1 + 0.08), (0.22, 3.92),
    )
    ledge_prof = (
        (0.22, 3.92), (0.58, 3.96), (0.62, 4.10), (0.56, 4.30), (0.36, 4.36),
        (0.36, porch - 0.06), (0.04, porch),
    )
    sweep(pm, [(porch_ring(e, h), h) for e, h in mid_prof], "granite-inscribed")
    sweep(pm, [(porch_ring(e, h), h) for e, h in torus_prof], "granite")
    sweep(pm, [(porch_ring(e, h), h) for e, h in neck_prof], "granite-dark")
    sweep(pm, [(porch_ring(e, h), h) for e, h in ledge_prof], "granite")
    # Small carved dentil brackets seated inside the recessed neck under the top ledge
    for pt, _ in strung(porch_ring(0.22), 0.62):
        quad_box(pm, pt, -0.11, 0.11, -0.02, 0.26, k1 + 0.12, 3.92, "granite")
    q.add(pm, vis=True, col=False)
