"""Vimana walls: the double wall, both passages, openings, niches, dance panels and sculpture stand-ins."""
from lib.geom import Mesh, Solid

PILASTERS = (1.35, 3.05, 5.65, 7.35, 9.95, 11.95)  # distance from face centre; 12 per face as sourced
NICHE_Z = {"lower": (6.0, 9.6), "upper": (14.5, 17.6)}
SILL_HEIGHT = 4.0  # clear height of the openings between chambers; unpublished
CORNICE = 0.45


def face_box(face, a0, a1, d0, d1):
    """A box in plan from along-face range a0..a1 and distance-from-centre range d0..d1."""
    if face == "south":
        return a0, a1, -d1, -d0
    if face == "north":
        return a0, a1, d0, d1
    if face == "east":
        return d0, d1, a0, a1
    return -d1, -d0, a0, a1


def surface(D, face, along):
    """Distance of the outer wall surface from the centre at this point of a face."""
    half = D.v("vimana_walls.outer_width") / 2
    for bay in D.v("vimana_walls.bays_along_face"):
        if bay["from"] <= along <= bay["to"]:
            if bay["kind"] == "recess":
                if face == "east" and abs(a0 + a1) / 2 < D.v("ardhamandapa.exterior_half_width") - 1:
                    continue  # hidden behind the inner hall; cutting would leave sealed voids
                return half - D.v("vimana_walls.recess_depth")
            if bay["kind"] == "bhadra" and face != "east":
                return half + D.v("vimana_walls.bhadra_projection")
            return half
    raise ValueError(f"no bay at {along}")


def build(ctx):
    walls(ctx)
    niches(ctx)
    lower_passage(ctx)
    karanas(ctx)


def walls(ctx):
    D = ctx.D
    v = "vimana_walls"
    ho = D.v(f"{v}.outer_width") / 2
    hi = D.v(f"{v}.outer_wall_inner_width") / 2
    io = D.v(f"{v}.inner_wall_outer_width") / 2
    san = D.v(f"{v}.sanctum_width") / 2
    z0, z1 = D.v(f"{v}.wall_base_z"), D.v(f"{v}.wall_top_z")
    mid0, mid1 = D.v(f"{v}.mid_cornice_z")
    low_ceil = D.v("lower_ambulatory.ceiling_z")
    up_floor, up_ceil = D.v("upper_ambulatory.floor_z"), D.v("upper_ambulatory.ceiling_z")
    proj = D.v(f"{v}.bhadra_projection")
    far = ho + proj + 0.6

    p = ctx.part("vimana-walls", "vimana", "chola", D.conf(f"{v}.outer_width", f"{v}.sanctum_width",
                                                          "vimana_openings", "upper_ambulatory", "lower_ambulatory"))
    s = Solid()
    s.add(-ho, ho, -ho, ho, z0, z1, "granite")
    for face in ("south", "north", "west", "east"):
        for bay in D.v(f"{v}.bays_along_face"):
            a0, a1 = bay["from"], bay["to"]
            if bay["kind"] == "recess":
                if face == "east" and abs(a0 + a1) / 2 < D.v("ardhamandapa.exterior_half_width") - 1:
                    continue  # hidden behind the inner hall; cutting would leave sealed voids
                s.cut(*face_box(face, a0, a1, ho - D.v(f"{v}.recess_depth"), ho), z0, z1)
            elif bay["kind"] == "bhadra" and face != "east":  # the east bhadra is behind the inner hall
                s.add(*face_box(face, a0, a1, ho, ho + proj), z0, z1, "granite")
        if face == "east":
            continue
        for a in PILASTERS:
            for side in (-1, 1):
                along = side * a
                d = surface(D, face, along)
                for lo, up in ((z0, mid0), (mid1, z1 - 0.6)):
                    s.add(*face_box(face, along - 0.2, along + 0.2, d, d + 0.14), lo, up, "granite")
        reach = ho + proj + CORNICE
        for lo, up in ((mid0, mid0 + 0.5), (mid1 - 0.3, mid1), (z1 - 0.6, z1)):
            s.add(*face_box(face, -ho - CORNICE, ho + CORNICE, ho - 0.7, ho + CORNICE), lo, up, "granite")
            s.add(*face_box(face, -3.3, 3.3, ho, reach), lo, up, "granite")
    # the two passages and the floor slab between them; the sanctum is open to the hollow tower
    s.cut(-hi, hi, -hi, hi, z0, low_ceil)
    s.cut(-hi, hi, -hi, hi, up_floor, up_ceil)
    s.add(-io, io, -io, io, z0, z1, "granite")
    s.cut(-san, san, -san, san, z0, z1)
    # entry from the inner hall
    w, h = D.v("sanctum.entry_width") / 2, D.v("sanctum.door_height")
    s.cut(san - 0.01, far, -w, w, z0, z0 + h)
    jamb = D.v("sanctum.door_jamb_width") / 2
    for a, b in ((san, san + 0.4), (ho - 0.4, ho)):
        for y0, y1 in ((-w, -jamb), (jamb, w)):
            s.add(a, b, y0, y1, z0, z0 + h, "granite-dark")
        s.add(a, b, -w, w, z0 + h - 0.5, z0 + h, "granite-dark")
    # cardinal openings in the outer wall
    low_w, up_w = D.v("vimana_openings.lower_width") / 2, D.v("vimana_openings.upper_width") / 2
    low_z, up_z = D.v("vimana_openings.lower_z"), D.v("vimana_openings.upper_z")
    for face in D.v("vimana_openings.cardinal"):
        s.cut(*face_box(face, -low_w, low_w, hi - 0.01, far), *low_z)
        s.cut(*face_box(face, -up_w, up_w, hi - 0.01, far), *up_z)
    # door from the stair into the upper passage
    q = "stair_between_ambulatories"
    y, dw, dh = (D.v(f"{q}.door_to_passage_{k}") for k in ("y_centre", "width", "height"))
    s.cut(hi - 0.01, far, y - dw / 2, y + dw / 2, up_floor, up_floor + dh)
    p.solid(s)

    bars = ctx.part("vimana-opening-bars", "vimana", "chola", "approximate")
    m = Mesh()
    d = (ho + hi) / 2
    for face in D.v("vimana_openings.cardinal"):
        for w2, (a, b) in ((low_w, low_z), (up_w, up_z)):
            along = -w2 + 0.2
            while along < w2 - 0.05:
                m.box(*face_box(face, along - 0.04, along + 0.04, d - 0.04, d + 0.04), a, b, "granite-dark")
                along += 0.33
            bars.col.box(*face_box(face, -w2, w2, d - 0.05, d + 0.05), a, b, "granite")
    bars.add(m)


def niches(ctx):
    D = ctx.D
    for storey in ("lower", "upper"):
        p = ctx.part(f"vimana-niches-{storey}", "vimana-niche", "chola", "approximate")
        z0, z1 = NICHE_Z[storey]
        m = Mesh()
        for spec in D.v(f"niches.{storey}"):
            face, along = spec["face"], spec["along"]
            d = surface(D, face, along)

            def box(a0, a1, out0, out1, lo, hi, mat):
                m.box(*face_box(face, along + a0, along + a1, d + out0, d + out1), lo, hi, mat)

            box(-0.75, 0.75, 0.0, 0.04, z0, z1, "granite-dark")
            for side in (-0.75, 0.55):
                box(side, side + 0.2, 0.0, 0.28, z0, z1, "granite")
            box(-0.9, 0.9, 0.0, 0.34, z1, z1 + 0.3, "granite")
            box(-0.6, 0.6, 0.0, 0.26, z1 + 0.3, z1 + 0.8, "granite")
            box(-0.9, 0.9, 0.0, 0.34, z0 - 0.25, z0, "granite")
            box(-0.3, 0.3, 0.04, 0.2, z0, z0 + (z1 - z0) * 0.68, "stucco")
            box(-0.18, 0.18, 0.04, 0.22, z0 + (z1 - z0) * 0.68, z0 + (z1 - z0) * 0.86, "stucco")
        p.add(m)


def lower_passage(ctx):
    D = ctx.D
    a = "lower_ambulatory"
    hi, lo = D.v(f"{a}.half_outer"), D.v(f"{a}.half_inner")
    floor, ceil = D.v(f"{a}.floor_z"), D.v(f"{a}.ceiling_z")
    opening = D.v(f"{a}.sill_opening_width")
    bays = D.v(f"{a}.chamber_breaks_along_side")
    jamb = (hi - lo - opening) / 2
    p = ctx.part("lower-passage-sills", "lower-ambulatory", "chola", "derived")
    s = Solid()
    for face in ("south", "north", "west", "east"):
        for (_, a0), (a1, _) in zip(bays, bays[1:]):
            for d0, d1 in ((lo, lo + jamb), (hi - jamb, hi)):
                s.add(*face_box(face, a0, a1, d0, d1), floor, ceil, "granite")
            s.add(*face_box(face, a0, a1, lo, hi), floor + SILL_HEIGHT, ceil, "granite")
    p.solid(s)

    paint = ctx.part("lower-passage-paintings", "lower-ambulatory", "chola", "approximate")
    m = Mesh()
    for face in ("south", "north", "west", "east"):
        for i, (a0, a1) in enumerate(bays):
            a0, a1 = max(a0, -lo) + 0.25, min(a1, lo) - 0.25
            if a1 - a0 < 0.5:
                continue
            # inner wall; the centre bays hold the large figures or the entry
            if i != 2:
                m.box(*face_box(face, a0, a1, lo, lo + 0.015), floor + 0.6, floor + 5.5, "painted")
    paint.add(m)

    fig = ctx.part("lower-passage-figures", "lower-ambulatory", "chola", "approximate")
    for face in D.v("vimana_openings.cardinal"):
        m = Mesh()

        def box(w, depth, z0, z1, mat):
            m.box(*face_box(face, -w / 2, w / 2, lo, lo + depth), floor + z0, floor + z1, mat)

        box(2.0, 0.45, 0.0, 0.5, "granite")
        box(1.0, 0.35, 0.5, 2.9, "granite-dark")
        box(1.6, 0.25, 2.2, 2.9, "granite-dark")
        box(0.6, 0.35, 2.9, 3.8, "granite-dark")
        fig.add(m, col=True)


def karanas(ctx):
    D = ctx.D
    a = "upper_ambulatory"
    half = D.v(f"{a}.half_inner")
    z0, z1 = D.v(f"{a}.karana_band_z")
    carved, blank = D.v(f"{a}.karana_panels_carved"), D.v(f"{a}.karana_panels_blank")
    p = ctx.part("karana-panels", "karana-panel", "chola", "approximate")
    # One walk round the inner wall from the east entrance: south wing of the east face, south, west
    # (81 carved, ending at the north-west corner), then north and the north wing of the east (27 blank).
    # Runs are (face, start, direction, length, panels); the spacing differs between the two groups.
    runs = [("east", 0.0, -1, half, 16), ("south", half, -1, half * 2, 33), ("west", -half, 1, half * 2, 32),
            ("north", -half, 1, half * 2, 18), ("east", half, -1, half, 9)]
    if sum(r[4] for r in runs[:3]) != carved or sum(r[4] for r in runs[3:]) != blank:
        raise ValueError("karana panel runs do not match the carved and blank counts")
    m = Mesh()
    i = 0
    for face, origin, direction, length, count in runs:
        pitch = length / count
        width = pitch - (0.05 if i < carved else 0.07)
        for k in range(count):
            along = origin + direction * (k + 0.5) * pitch

            def box(w, depth, lo, hi, mat):
                m.box(*face_box(face, along - w / 2, along + w / 2, half, half + depth), lo, hi, mat)

            if i < carved:
                box(width, 0.02, z0, z1, "granite-dark")
                box(0.18, 0.09, z0 + 0.12, z0 + 0.72, "stucco")
                box(0.34, 0.07, z0 + 0.56, z0 + 0.68, "stucco")
                box(0.14, 0.09, z0 + 0.72, z0 + 0.9, "stucco")
            else:
                box(width, 0.04, z0, z1, "granite")
            i += 1
    p.add(m)
