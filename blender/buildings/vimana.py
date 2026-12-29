"""Vimana walls: the double wall, both passages, openings, niches, dance panels and the carved exterior.

The collision mesh is the plain block it always was (collision_solid); everything a visitor only
looks at is built separately into Part.vis.
"""
import importlib
import math

from lib.geom import Mesh, Solid

PILASTERS = (1.35, 3.05, 5.65, 7.35, 9.95, 11.95)  # distance from face centre; 12 per face as sourced
# As drawn: the central pairs stand apart so the guardians fill the whole recess between them.
# (The collision strips keep PILASTERS.)
DRAWN_PILASTERS = (1.18, 3.14, 5.65, 7.35, 9.95, 11.95)
GUARDIAN_WIDTH, GUARDIAN_ALONG, GUARDIAN_HEIGHT = 1.64, 2.16, 3.9
CAPITAL = 0.75  # where the pilaster capitals begin, as a fraction of the clear wall
CORNICE = 0.45
FACES = ("south", "north", "west", "east")
RIGHT = {"south": 1, "east": 1, "north": -1, "west": -1}  # along-axis sign toward a viewer's right
HIDDEN_EAST = 8.4  # |y| below this on the east face is inside the inner hall (ardhamandapa)
# Widening of the cornices sideways into the recesses, at most this much.
SIDE = 0.22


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
                return half - D.v("vimana_walls.recess_depth")
            if bay["kind"] == "bhadra" and face != "east":
                return half + D.v("vimana_walls.bhadra_projection")
            return half
    raise ValueError(f"no bay at {along}")


def carving(name, standin):
    """The carving module's add(), or a plain stand-in while it is not there."""
    try:
        return importlib.import_module(f"lib.carvings.{name}").add
    except ModuleNotFoundError as err:
        if err.name not in ("lib.carvings", f"lib.carvings.{name}"):
            raise
        return standin


def _standin_block(mesh, place, w, h, d, mat):
    """A blunt tapered block: back w wide, front narrower."""
    b = [place(-w / 2, 0, 0), place(w / 2, 0, 0), place(w / 2, 0, h), place(-w / 2, 0, h)]
    f = [place(-w * .3, d, h * .1), place(w * .3, d, h * .1), place(w * .3, d, h * .85), place(-w * .3, d, h * .85)]
    mesh.poly(f, mat)
    for i in range(4):
        j = (i + 1) % 4
        mesh.poly([b[i], b[j], f[j], f[i]], mat)


def xy(face, along, d):
    """World x, y of a point `d` from the centre on a face."""
    if face == "south":
        return along, -d
    if face == "north":
        return along, d
    if face == "east":
        return d, along
    return -d, along


def placer(face, along, d, z):
    """The carving interface: u to the viewer's right, v outward, z up."""
    sign = RIGHT[face]

    def place(u, v, h):
        return (*xy(face, along + sign * u, d + v), z + h)
    return place


def outline(D, e, side=None, scale=1.0, east=True):
    """The nine-bay plan offset `e` outward from the wall, as one open polyline running anticlockwise
    from the north edge of the inner hall round to its south edge. The number of points never changes."""
    bays = D.v("vimana_walls.bays_along_face")
    half = D.v("vimana_walls.outer_width") / 2
    offs = {"recess": -D.v("vimana_walls.recess_depth"), "bhadra": D.v("vimana_walls.bhadra_projection")}
    side = max(0.0, min(e, SIDE)) if side is None else side
    pts = []

    def run(face, spans, reverse):
        seq = []  # (along, d) in increasing along
        for i, (a0, a1, kind) in enumerate(spans):
            d = half + offs.get(kind, 0.0) * scale + e
            if i:
                prev = spans[i - 1][2]
                shift = side if kind == "recess" else (-side if prev == "recess" else 0.0)
                a0 = a0 + shift
                seq.append((a0, seq[-1][1]))
                seq.append((a0, d))
            else:
                seq.append((a0, d))
            if i == len(spans) - 1:
                seq.append((a1, d))
        pts.extend(xy(face, a, d) for a, d in (seq[::-1] if reverse else seq))

    full = [(b["from"], b["to"], b["kind"]) for b in bays]
    full[0] = (-(half + e), full[0][1], full[0][2])
    full[-1] = (full[-1][0], half + e, full[-1][2])
    # east: only the two corner wings show
    north = [(HIDDEN_EAST, 9.7, "recess"), (9.7, half + e, "karna")]
    south = [(-(half + e), -9.7, "karna"), (-9.7, -HIDDEN_EAST, "recess")]
    if east:
        run("east", north, False)
    run("north", full, True)
    run("west", full, True)
    run("south", full, False)
    if east:
        run("east", south, False)
    return pts


def sweep(mesh, rings, mat):
    """Faces between successive (points, z) polylines. Going up, or inward, faces outward and up."""
    for (a, za), (b, zb) in zip(rings, rings[1:]):
        for i in range(len(a) - 1):
            q = [(*a[i], za), (*a[i + 1], za), (*b[i + 1], zb), (*b[i], zb)]
            uniq = [p for k, p in enumerate(q) if math.dist(p, q[k - 1]) > 1e-4]
            if len(uniq) >= 3:
                mesh.poly(uniq, mat)


def moulding(mesh, D, profile, mat="granite"):
    """profile = [(offset from the wall, z), ...] swept round the nine-bay plan."""
    sweep(mesh, [(outline(D, e), z) for e, z in profile], mat)


def runs(D, pitch, margin=0.0):
    """(face, along) for things strung along every visible bay at about `pitch`."""
    for face in FACES:
        for bay in D.v("vimana_walls.bays_along_face"):
            a0, a1 = bay["from"], bay["to"]
            if face == "east":
                if abs(a0 + a1) / 2 < HIDDEN_EAST - 1:
                    continue
                a0, a1 = (max(a0, HIDDEN_EAST), a1) if a0 > 0 else (a0, min(a1, -HIDDEN_EAST))
            a0, a1 = a0 + margin, a1 - margin
            n = max(1, round((a1 - a0) / pitch))
            for k in range(n):
                yield face, a0 + (k + 0.5) * (a1 - a0) / n, bay


def critter(mesh, place, w, h, d, mat="granite"):
    """A cheap crouching animal for the friezes on the cornices: a rounded haunch and a head."""
    def hump(u, v0, v1, z0, z1, width):
        arch = ((-0.5, 0.0), (0.5, 0.0), (0.48, 0.74), (0.0, 0.94), (-0.48, 0.74))
        back = [place(u + a * width, v0, z0 + b * (z1 - z0)) for a, b in arch]
        front = [place(u + a * width * 0.7, v1, z0 + b * (z1 - z0) * 0.9) for a, b in arch]
        mesh.poly(front, mat)
        for i in range(5):
            j = (i + 1) % 5
            mesh.poly([back[i], back[j], front[j], front[i]], mat)

    hump(0.0, -0.02, d * 0.62, 0.0, h * 0.72, w)
    hump(w * 0.06, d * 0.2, d, h * 0.38, h, w * 0.74)


def quad_box(mesh, place, u0, u1, v0, v1, z0, z1, mat, top=None):
    """A box in wall coordinates; `top` = (u0, u1, v1) gives a tapered one."""
    t0, t1, tv = top or (u0, u1, v1)
    lo = [place(u0, v0, z0), place(u1, v0, z0), place(u1, v1, z0), place(u0, v1, z0)]
    hi = [place(t0, v0, z1), place(t1, v0, z1), place(t1, tv, z1), place(t0, tv, z1)]
    # (u, v) is left-handed seen from above, so the order is reversed
    mesh.poly(lo, mat)
    mesh.poly(hi[::-1], mat)
    for i in range(4):
        if i == 0 and v0 <= 0:
            continue  # the back, buried in the wall
        j = (i + 1) % 4
        mesh.poly([lo[j], lo[i], hi[i], hi[j]], mat)


def storeys(D):
    """(base, top of clear wall, top of cornice, top of ledge) per storey.

    The model keeps mid_cornice_z (it matches the painted passage inside); the study's storey
    fractions are applied to the heights that follow from it."""
    z0, z1 = D.v("vimana_walls.wall_base_z"), D.v("vimana_walls.wall_top_z")
    mid0, mid1 = D.v("vimana_walls.mid_cornice_z")
    up = mid1 + (z1 - mid1) * 4.85 / (4.85 + 2.01)
    return ((z0, mid0, mid0 + 0.98, mid1), (mid1, up, up + 1.16, z1))


def build(ctx):
    walls(ctx)
    niches(ctx)


def interior(s, D, z0, z1):
    """Cuts and additions that shape the inside of the wall block; shared by both meshes."""
    v = "vimana_walls"
    ho = D.v(f"{v}.outer_width") / 2
    hi = D.v(f"{v}.outer_wall_inner_width") / 2
    io = D.v(f"{v}.inner_wall_outer_width") / 2
    san = D.v(f"{v}.sanctum_width") / 2
    low_ceil = D.v("lower_ambulatory.ceiling_z")
    up_floor, up_ceil = D.v("upper_ambulatory.floor_z"), D.v("upper_ambulatory.ceiling_z")
    far = ho + D.v(f"{v}.bhadra_projection") + 0.6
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


def wall_block(D):
    """The bare nine-bay block."""
    v = "vimana_walls"
    ho = D.v(f"{v}.outer_width") / 2
    z0, z1 = D.v(f"{v}.wall_base_z"), D.v(f"{v}.wall_top_z")
    proj = D.v(f"{v}.bhadra_projection")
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
    return s


def collision_solid(D):
    """What the visitor collides with: the block with flat pilaster strips and cornice slabs."""
    v = "vimana_walls"
    ho = D.v(f"{v}.outer_width") / 2
    z0, z1 = D.v(f"{v}.wall_base_z"), D.v(f"{v}.wall_top_z")
    mid0, mid1 = D.v(f"{v}.mid_cornice_z")
    reach = ho + D.v(f"{v}.bhadra_projection") + CORNICE
    s = wall_block(D)
    for face in ("south", "north", "west"):
        for a in PILASTERS:
            for side in (-1, 1):
                along = side * a
                d = surface(D, face, along)
                for lo, up in ((z0, mid0), (mid1, z1 - 0.6)):
                    s.add(*face_box(face, along - 0.2, along + 0.2, d, d + 0.14), lo, up, "granite")
        for lo, up in ((mid0, mid0 + 0.5), (mid1 - 0.3, mid1), (z1 - 0.6, z1)):
            s.add(*face_box(face, -ho - CORNICE, ho + CORNICE, ho - 0.7, ho + CORNICE), lo, up, "granite")
            s.add(*face_box(face, -3.3, 3.3, ho, reach), lo, up, "granite")
    interior(s, D, z0, z1)
    return s


def niche_list(D, storey):
    """Sizes of each niche: (spec, kind, clear width, depth, sill z, head z)."""
    base, top = storeys(D)[0 if storey == "lower" else 1][:2]
    H = top - base
    out = []
    for spec in D.v(f"niches.{storey}"):
        a = abs(spec["along"])
        if spec["face"] == "south" and storey == "lower" and abs(spec["along"] + 4.2) < 0.1:
            out.append((spec, "shrine", 1.3, 0.0, base, base + 0.55 * H))
        elif storey == "lower" and a < 3:
            # from the block at the foot to just under the capitals
            head = base + CAPITAL * H - 0.03
            spec = dict(spec, along=math.copysign(GUARDIAN_ALONG, spec["along"]))
            out.append((spec, "guardian", GUARDIAN_WIDTH, 0.45, head - GUARDIAN_HEIGHT - 0.05, head))
        elif storey == "lower":
            out.append((spec, "deity", 0.90, 0.40, base + 0.11 * H, base + 0.53 * H))
        else:
            out.append((spec, "deity", 0.76, 0.30, base + 0.15 * H, base + 0.58 * H))
    return out


def walls(ctx):
    D = ctx.D
    v = "vimana_walls"
    z0, z1 = D.v(f"{v}.wall_base_z"), D.v(f"{v}.wall_top_z")
    p = ctx.part("vimana-walls", "vimana", "chola", D.conf(f"{v}.outer_width", f"{v}.sanctum_width",
                                                          "vimana_openings", "upper_ambulatory", "lower_ambulatory"))
    p.solid(collision_solid(D), vis=False)

    s = wall_block(D)
    for storey in ("lower", "upper"):
        for spec, kind, w, depth, sill, head in niche_list(D, storey):
            if not depth:
                continue
            face, along = spec["face"], spec["along"]
            d = surface(D, face, along)
            s.cut(*face_box(face, along - w / 2, along + w / 2, d - depth, d + 0.01), sill, head)
            s.add(*face_box(face, along - w / 2, along + w / 2, d - depth - 0.05, d - depth), sill, head, "granite")
    interior(s, D, z0, z1)
    p.solid(s, col=False)

    m = Mesh()
    for index, (base, top, eave, ledge) in enumerate(storeys(D)):
        entablature(m, D, index, base, top, eave, ledge)
        pilasters(m, D, base, top)
        recesses(m, D, index, base, top)
    p.add(m)
    windows(ctx)


# The heavy roll cornice: (offset from the wall, fraction of its height).
# Roll cornice as (reach, fraction of its height): a heavy slab, curved on top, with a sharp
# straight lower edge and a deep shadow under it. The animals stand on its flat top.
KAPOTA = ((-0.02, 0.17), (0.04, 0.17), (0.86, 0.0), (0.86, 0.13), (0.79, 0.36), (0.68, 0.57),
          (0.55, 0.75), (0.44, 0.86), (0.42, 1.0), (0.10, 1.0))


def kapota_reach(t):
    slope = KAPOTA[2:9]
    for (e0, t0), (e1, t1) in zip(slope, slope[1:]):
        if t <= t1:
            return e0 + (e1 - e0) * max(0.0, t - t0) / (t1 - t0)
    return slope[-1][0]


def entablature(m, D, index, base, top, eave, ledge):
    """Base fillet, architrave, roll cornice with horseshoe arches, row of lions."""
    H = top - base
    arch = base + 0.89 * H
    frieze = base + 0.94 * H
    moulding(m, D, [(-0.02, base), (0.07, base), (0.07, base + 0.09), (-0.02, base + 0.13)])
    moulding(m, D, [(-0.02, arch), (0.12, arch), (0.12, frieze - 0.03), (0.17, frieze - 0.03), (0.17, frieze),
                    (0.04, frieze), (0.04, top - 0.06), (0.14, top - 0.06), (0.14, top), (-0.02, top)])
    h = eave - top
    moulding(m, D, [(e, top + t * h) for e, t in KAPOTA])
    moulding(m, D, [(0.14, eave), (0.10, ledge - 0.05), (0.15, ledge - 0.05), (0.15, ledge), (-0.02, ledge)])
    ledge_animals(m, D, eave, ledge)

    kudu = carving("kudu", _standin_block)
    tall = h * 0.98
    for face in FACES:
        for a in DRAWN_PILASTERS:
            for along in (-a, a):
                if face == "east" and a < HIDDEN_EAST:
                    continue
                d = surface(D, face, along)
                z = top + h * 0.09  # the arch rises a little above the slab and breaks its outline

                def place(u, out, up, face=face, along=along, d=d, z=z):
                    reach = max(0.46, kapota_reach(min(1.0, (z + up - top) / h))) - 0.04
                    return (*xy(face, along + RIGHT[face] * u, d + reach + out), z + up)

                kudu(m, place, tall * 1.1, tall, 0.22, "granite")


LEDGE_PITCH = 0.50


def crouching(mesh, place, w, h, d, mat, side):
    """A very simple animal for the upper rows: a sloping back, a round head, ears and a snout (under 80 triangles)."""
    def section(v, half, top):
        return [place(a * half, v, b * top) for a, b in
                ((-1.0, 0.0), (-0.86, 0.66), (-0.42, 1.0), (0.42, 1.0), (0.86, 0.66), (1.0, 0.0))]

    rear, front = section(0.0, 0.34 * w, 0.34 * h), section(0.62 * d, 0.44 * w, 0.70 * h)
    for i in range(5):
        mesh.poly([rear[i + 1], rear[i], front[i], front[i + 1]], mat)
    mesh.poly(front[::-1], mat)

    cu, cv, cz = 0.09 * w * side, 0.64 * d, 0.66 * h
    ru, rv, rz, n = 0.37 * w, 0.22 * d, 0.34 * h, 7
    verts = [(cu, cv - rv, cz)]
    for lat in (-0.6, 0.6):  # rings round the front-to-back axis
        verts += [(cu + ru * math.cos(lat) * math.cos(2 * math.pi * i / n), cv + rv * math.sin(lat),
                   cz + rz * math.cos(lat) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    verts.append((cu, cv + rv, cz))
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces += [[0, 1 + i, 1 + j], [1 + i, 1 + n + i, 1 + n + j, 1 + j], [1 + n + i, 2 * n + 1, 1 + n + j]]
    rounded(mesh, place, verts, faces, (cu, cv, cz), mat)
    # a long low snout and two pointed ears, so the outline is an animal's from below
    su = cu + 0.07 * w * side
    quad_box(mesh, place, su - 0.18 * w, su + 0.18 * w, 0.76 * d, 1.10 * d, cz - 0.30 * h, cz - 0.04 * h, mat,
             (su - 0.11 * w, su + 0.11 * w, 1.04 * d))
    for ear in (-1, 1):
        a, b, tip = cu + ear * 0.34 * w, cu + ear * 0.10 * w, cu + ear * 0.34 * w
        corners = [(min(a, b), cv, cz + 0.22 * h), (max(a, b), cv, cz + 0.22 * h), (tip, cv, cz + 0.50 * h),
                   ((a + b) / 2, cv + 0.14 * d, cz + 0.24 * h)]
        for f in ((0, 1, 3), (1, 2, 3), (2, 0, 3)):
            pts = [corners[i] for i in f]
            (u0, _, z0), (u1, _, z1), (u2, _, z2) = pts
            if (u1 - u0) * (z2 - z0) - (z1 - z0) * (u2 - u0) < 0:
                pts.reverse()
            mesh.poly([place(*p) for p in pts], mat)


def ledge_animals(m, D, eave, ledge):
    """The upper animal rows, as close together as the row on the base."""
    for k, (face, along, bay) in enumerate(runs(D, LEDGE_PITCH, 0.04)):
        place = placer(face, along, surface(D, face, along) + 0.12, eave - 0.02)
        crouching(m, place, 0.46, ledge - eave + 0.18, 0.38, "granite", 1 if k % 2 else -1)


def pilasters(m, D, base, top):
    """Square pilasters: base block, shaft with carved band, necking, cushion, capital plank, double bracket."""
    H = top - base
    half = D.v("vimana_walls.outer_width") / 2
    for face in FACES:
        for a in DRAWN_PILASTERS:
            for side in (-1, 1):
                if face == "east" and a < HIDDEN_EAST:
                    continue
                along = side * a
                place = placer(face, along, surface(D, face, along), base)

                def box(w, v1, z0, z1, taper=None, mat="granite"):
                    # widths are clipped at the tower's corners so two faces never overlap there
                    def clip(width):
                        u0, u1 = -width / 2, width / 2
                        lo, hi = sorted(((-half - along) * RIGHT[face], (half - along) * RIGHT[face]))
                        return max(u0, lo), min(u1, hi)
                    u0, u1 = clip(w)
                    top_ = None
                    if taper:
                        t0, t1 = clip(taper[0])
                        top_ = (t0, t1, taper[1])
                    quad_box(m, place, u0, u1, -0.02, v1, z0 * H, z1 * H, mat, top_)

                box(0.46, 0.27, 0.000, 0.060)
                box(0.40, 0.23, 0.060, 0.080)
                box(0.44, 0.27, 0.080, 0.100)
                box(0.30, 0.20, 0.100, 0.610)                  # shaft
                box(0.35, 0.23, 0.610, 0.625)
                box(0.30, 0.21, 0.625, 0.690)                  # carved band
                box(0.21, 0.235, 0.635, 0.680)
                box(0.27, 0.18, 0.690, CAPITAL)                # neck
                box(0.30, 0.20, CAPITAL, 0.778, taper=(0.52, 0.30))
                box(0.52, 0.30, 0.778, 0.795)
                box(0.33, 0.22, 0.795, 0.815)
                box(0.36, 0.24, 0.815, 0.835, taper=(0.70, 0.38))
                box(0.72, 0.40, 0.835, 0.855)                  # abacus
                box(0.30, 0.23, 0.855, 0.875)
                box(0.42, 0.27, 0.875, 0.905, taper=(0.90, 0.33))  # double bracket
                box(0.90, 0.33, 0.905, 0.928)
                box(0.30, 0.32, 0.928, 0.985)                  # beam end up to the cornice


def rounded(m, place, verts, faces, centre, mat="granite"):
    """Adds a convex smooth solid given in (u, v, z) of `place`, turning every face outward."""
    out = []
    for f in faces:
        a, b, c = (verts[i] for i in f[:3])
        p, q = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
        normal = (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])
        mid = [sum(verts[i][k] for i in f) / len(f) - centre[k] for k in range(3)]
        # (u, v, z) is left-handed in the world, so the outward order is reversed
        out.append(f[::-1] if sum(n * d for n, d in zip(normal, mid)) > 0 else f)
    m.indexed([place(*p) for p in verts], out, mat, smooth=True)


def ball(m, place, u, v, z, ru, rv, rz):
    """The front half of a squashed sphere standing on the wall."""
    n = 6
    verts = [(u + ru * c * math.cos(2 * math.pi * k / n), v + rv * s, z + rz * c * math.sin(2 * math.pi * k / n))
             for c, s in ((1.0, 0.0), (0.74, 0.68)) for k in range(n)]
    verts.append((u, v + rv, z))
    faces = [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
    faces += [[n + k, n + (k + 1) % n, 2 * n] for k in range(n)]
    rounded(m, place, verts, faces, (u, v, z))


def capsule(m, place, a, b, v, r):
    """A rounded limb from a to b, each (u, z)."""
    du, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(du, dz) or 1.0
    du, dz = du / n, dz / n
    verts = [(a[0] - du * r, v, a[1] - dz * r)]
    for u, z in (a, b):
        verts += [(u - dz * r, v, z + du * r), (u, v + r, z), (u + dz * r, v, z - du * r), (u, v - r, z)]
    verts.append((b[0] + du * r, v, b[1] + dz * r))
    faces = []
    for k in range(4):
        j = (k + 1) % 4
        faces += [[0, 1 + j, 1 + k], [1 + k, 1 + j, 5 + j, 5 + k], [5 + k, 5 + j, 9]]
    rounded(m, place, verts, faces, ((a[0] + b[0]) / 2, v, (a[1] + b[1]) / 2))


def dancer(m, place, u, z, h, lean):
    """A small relief figure mid-step: head, trunk, hips, two bent legs and two arms."""
    def at(a, b):
        return (u + lean * a * h, z + b * h)

    for a, b, ru, rz in ((-0.05, 0.86, 0.11, 0.12), (-0.01, 0.63, 0.12, 0.17), (0.02, 0.44, 0.13, 0.11)):
        cu, cz = at(a, b)
        ball(m, place, cu, 0.035, cz, ru * h, 0.085, rz * h)
    for points, r in ((((0.04, 0.42), (0.24, 0.28), (0.13, 0.06)), 0.065),
                      (((0.00, 0.42), (-0.21, 0.23), (-0.14, 0.05)), 0.065),
                      (((0.05, 0.70), (0.25, 0.60), (0.30, 0.84)), 0.047),
                      (((-0.08, 0.70), (-0.25, 0.54), (-0.08, 0.49)), 0.047)):
        for p, q in zip(points, points[1:]):
            capsule(m, place, at(*p), at(*q), 0.08, r * h)


def recesses(m, D, index, base, top):
    """Pot-and-pillar ornaments in the recesses, with dancing figures beside the lower ones."""
    from lib.carvings import kumbha_panjara
    H = top - base
    width = 1.70 if index == 0 else 1.24
    height = (0.66 if index == 0 else 0.64) * H
    sill = base + 0.10 * H
    half = D.v("vimana_walls.outer_width") / 2
    for face in FACES:
        for along in (-8.65, -4.35, 4.35, 8.65):
            if face == "east":
                if abs(along) < 8:
                    continue
                along = math.copysign(9.05, along)
            if face == "south" and index == 0 and along == -4.35:
                continue  # the added Dakshinamurti shrine stands here
            d = half - D.v("vimana_walls.recess_depth")
            quad_box(m, placer(face, along, d, sill - 0.22), -0.56, 0.56, -0.02, 0.30, 0, 0.22, "granite")
            wide = 1.1 if face == "east" else width  # the inner hall takes part of the east recess
            kumbha_panjara.add(m, placer(face, along, d, sill), wide, height, 0.34, "granite")
            if face == "east" or index:
                continue
            place = placer(face, along, d, sill + 0.30 * height)
            for side in (-1, 1):
                u = side * 0.64
                quad_box(m, place, u - 0.27, u + 0.27, -0.02, 0.10, -0.08, 0.0, "granite")
                for row in (0.0, 0.92):
                    for k, lean in ((-0.13, 1), (0.13, -1)):
                        dancer(m, place, u + k, row, 0.80, lean)


def windows(ctx):
    """The barred cardinal openings: painted steel frames and mesh, lintel and lion brackets."""
    D = ctx.D
    ho = D.v("vimana_walls.outer_width") / 2
    proj = D.v("vimana_walls.bhadra_projection")
    hi = D.v("vimana_walls.outer_wall_inner_width") / 2
    low_w, up_w = D.v("vimana_openings.lower_width") / 2, D.v("vimana_openings.upper_width") / 2
    low_z, up_z = D.v("vimana_openings.lower_z"), D.v("vimana_openings.upper_z")
    bars = ctx.part("vimana-opening-bars", "vimana", "chola", "approximate")
    m = Mesh()
    d = (ho + hi) / 2
    for face in D.v("vimana_openings.cardinal"):
        for index, (w2, (a, b)) in enumerate(((low_w, low_z), (up_w, up_z))):
            bars.col.box(*face_box(face, -w2, w2, d - 0.05, d + 0.05), a, b, "granite")
            base, top = storeys(D)[index][:2]
            head = min(b, base + 0.93 * (top - base))
            front = ho + proj - 0.16
            place = placer(face, 0.0, front, 0.0)

            def bar(u0, u1, v0, v1, z0, z1):
                quad_box(m, place, u0, u1, v0, v1, z0, z1, "mast-copper-dark")

            for i in range(5):
                u = -w2 + 0.045 + i * (2 * w2 - 0.09) / 4
                bar(u - 0.045, u + 0.045, -0.04, 0.04, a, head)
            for i in range(10):
                z = a + 0.045 + i * (head - a - 0.09) / 9
                bar(-w2, w2, -0.03, 0.03, z - 0.045, z + 0.045)

            def sheet(u0, u1, v, z0, z1, mat):  # faces outward only, so it is not there from inside
                m.poly([place(u0, v, z0), place(u1, v, z0), place(u1, v, z1), place(u0, v, z1)], mat)

            sheet(-w2, w2, -0.14, a, head, "granite-dark")
            n = round(2 * w2 / 0.08)
            for i in range(1, n):
                u = -w2 + i * 2 * w2 / n
                sheet(u - 0.008, u + 0.008, -0.09, a, head, "mast-copper-dark")
            n = round((head - a) / 0.16)
            for i in range(1, n):
                z = a + i * (head - a) / n
                sheet(-w2, w2, -0.10, z - 0.008, z + 0.008, "mast-copper-dark")
            # lintel over the top of the opening, and a lion bracket in each corner
            quad_box(m, place, -w2 - 0.02, w2 + 0.02, -0.25, 0.20, head, b + 0.02, "granite")
            for side in (-1, 1):
                u0, u1 = sorted((side * (w2 + 0.14), side * (w2 - 0.22)))
                quad_box(m, place, u0, u1, 0.0, 0.42, head - 0.30, head - 0.02, "granite", (u0, u1, 0.48))
                critter(m, placer(face, side * RIGHT[face] * (w2 - 0.04), front + 0.3, head - 0.30), 0.26, 0.30, 0.24)
    bars.add(m)


def column(m, place, u, v, z0, z1, r, mat="granite"):
    """A slim round column with cushion and square capital."""
    x, y, _ = place(u, v, 0)
    base = place(u, v, z0)[2]
    h = z1 - z0
    m.revolve(x, y, [(base, r * 1.35), (base + 0.07 * h, r * 1.2), (base + 0.09 * h, r), (base + 0.76 * h, r * 0.85),
                     (base + 0.80 * h, r * 0.65), (base + 0.86 * h, r * 1.3), (base + 0.90 * h, r * 0.8)], mat, n=6)
    quad_box(m, place, u - r * 1.6, u + r * 1.6, v - r * 1.6, v + r * 1.6, z0 + 0.90 * h, z1, mat)


def relief_arch(m, place, w, z, h, v, mat="granite"):
    """The solid carved gable above a niche: a leaf-edged slab, a raised field and a round medallion."""
    half = ((0.40, 0.0), (0.47, 0.20), (0.43, 0.42), (0.31, 0.63), (0.15, 0.80), (0.0, 0.95))
    edge = []
    for (a0, b0), (a1, b1) in zip(half, half[1:]):
        # one pointed leaf per step along the edge
        nx, ny = b1 - b0, a0 - a1
        n = math.hypot(nx, ny)
        edge += [(a0, b0), (a0 + 0.6 * (a1 - a0) + 0.09 * nx / n, b0 + 0.6 * (b1 - b0) + 0.09 * ny / n)]
    shape = edge + [(0.0, 1.0)] + [(-a, b) for a, b in reversed(edge)]

    def slab(points, v0, v1, centre):
        front = [place(a * w, v1, z + b * h) for a, b in points]
        back = [place(a * w, v0, z + b * h) for a, b in points]
        mid = place(0.0, v1, z + centre * h)
        for i in range(len(points)):
            j = (i + 1) % len(points)
            m.poly([mid, front[i], front[j]], mat)
            m.poly([back[i], back[j], front[j], front[i]], mat)

    slab(shape, -0.02, v, 0.40)
    for (a0, b0), (a1, b1), (a2, b2) in zip(shape[::2], shape[1::2], shape[2::2]):
        leaf = [(a1 * 0.97, b1 * 0.99), (a0 * 0.74 + a2 * 0.06, b0 * 0.74 + b2 * 0.06 + 0.07),
                (a2 * 0.74 + a0 * 0.06, b2 * 0.74 + b0 * 0.06 + 0.07)]
        tip = place(sum(a for a, b in leaf) / 3 * w, v + 0.06, z + sum(b for a, b in leaf) / 3 * h)
        pts = [place(a * w, v - 0.005, z + b * h) for a, b in leaf]
        turn = (leaf[1][0] - leaf[0][0]) * (leaf[2][1] - leaf[0][1]) - (leaf[1][1] - leaf[0][1]) * (leaf[2][0] - leaf[0][0])
        if turn < 0:
            pts.reverse()
        for i in range(3):
            m.poly([pts[i], pts[(i + 1) % 3], tip], mat)
    slab([(a * 0.60, 0.07 + b * 0.60) for a, b in half] + [(-a * 0.60, 0.07 + b * 0.60) for a, b in half[-2::-1]],
         v - 0.01, v + 0.025, 0.34)
    r = min(0.13 * w, 0.20 * h)
    disc = [(r * math.cos(math.pi * k / 5) / w, 0.34 + r * math.sin(math.pi * k / 5) / h) for k in range(10)]
    slab(disc, v + 0.012, v + 0.055, 0.34)
    slab([(a * 0.5, 0.34 + (b - 0.34) * 0.5) for a, b in disc], v + 0.045, v + 0.085, 0.34)


def dakshinamurti_shrine(m, D, face, along, d, base, kudu):
    """The later small shrine built against the south wall (vimana-south-wall-dakshinamurti.jpg)."""
    from lib.carvings import figures
    place = placer(face, along, d, base)

    def box(u0, u1, v0, v1, z0, z1, mat="granite", top_=None):
        quad_box(m, place, u0, u1, v0, v1, z0, z1, mat, top_)

    box(-1.18, 1.18, -0.02, 1.70, 0.0, 0.35)
    box(-1.10, 1.10, -0.02, 1.62, 0.35, 0.55)
    for side in (-1, 1):
        u0, u1 = sorted((side * 1.05, side * 0.50))
        box(u0, u1, -0.02, 1.48, 0.55, 3.0)
        for u in (0.60, 0.98):
            column(m, place, side * u, 1.54, 0.55, 3.0, 0.08)
    box(-0.50, 0.50, -0.02, 0.85, 0.55, 2.55, "granite-dark")
    box(-0.50, 0.50, -0.02, 1.48, 2.55, 3.0)
    figures.add(m, "deity_four_arm", placer(face, along, d + 0.9, base + 0.55), 1.8, "stucco")
    box(-1.10, 1.10, -0.02, 1.62, 3.0, 3.15)
    box(-1.38, 1.38, -0.02, 1.92, 3.15, 3.35, top_=(-1.36, 1.36, 1.90))
    box(-1.36, 1.36, -0.02, 1.90, 3.35, 3.68, top_=(-0.98, 0.98, 1.50))
    for u in (-0.75, 0.0, 0.75):
        kudu(m, placer(face, along + RIGHT[face] * u, d + 1.78, base + 3.14), 0.55, 0.50, 0.14, "granite")
    for side in (-1, 1):  # little corner roofs on the parapet
        x, y, _ = place(side * 0.80, 1.28, 0)
        m.revolve(x, y, [(base + 3.68, 0.17), (base + 3.90, 0.19), (base + 4.02, 0.24), (base + 4.22, 0.15),
                         (base + 4.34, 0.03)], "granite", n=8)
    x, y, _ = place(0, 0.75, 0)
    m.revolve(x, y, [(base + 3.68, 0.68), (base + 4.25, 0.68), (base + 4.30, 0.90), (base + 4.62, 0.95),
                     (base + 4.95, 0.78), (base + 5.20, 0.40), (base + 5.30, 0.12), (base + 5.45, 0.18),
                     (base + 5.70, 0.03)], "granite", n=8, phase=math.pi / 8)


def niches(ctx):
    """Frames, canopies, pedestals and figures."""
    D = ctx.D
    kudu = carving("kudu", _standin_block)
    from lib.carvings import figures
    for storey in ("lower", "upper"):
        p = ctx.part(f"vimana-niches-{storey}", "vimana-niche", "chola", "approximate")
        base, top = storeys(D)[0 if storey == "lower" else 1][:2]
        H = top - base
        m = Mesh()
        for i, (spec, kind, w, depth, sill, head) in enumerate(niche_list(D, storey)):
            face, along = spec["face"], spec["along"]
            d = surface(D, face, along)
            place = placer(face, along, d, 0.0)

            def box(u0, u1, v0, v1, z0, z1, mat="granite", top_=None):
                quad_box(m, place, u0, u1, v0, v1, z0, z1, mat, top_)

            h2 = w / 2
            if kind == "shrine":
                dakshinamurti_shrine(m, D, face, along, d, base, kudu)
                continue
            # pedestal course under the recess
            out = 0.0 if kind == "guardian" else 0.14
            if kind == "guardian":
                box(-h2, h2, -0.02, 0.30, base, base + 0.22)
            box(-h2 - out, h2 + out, -0.02, 0.22, base, sill - 0.20)
            box(-h2 - out - 0.03, h2 + out + 0.03, -0.02, 0.32, sill - 0.20, sill)
            if kind == "guardian":
                # the guardian to the viewer's left of the window, or to the right
                side = "left" if RIGHT[face] * along < 0 else "right"
                figures.add(m, f"dvarapala_{side}", placer(face, along, d - depth, sill), GUARDIAN_HEIGHT, "stucco")
                continue
            # lotus seat, slim columns, porch lintel and the rounded arch relief over it
            seat = 0.30 if storey == "lower" else 0.20
            box(-w * 0.30, w * 0.30, -depth, 0.02, sill, sill + seat * 0.55, top_=(-w * 0.44, w * 0.44, 0.10))
            box(-w * 0.44, w * 0.44, -depth, 0.10, sill + seat * 0.55, sill + seat, top_=(-w * 0.34, w * 0.34, 0.03))
            for side in (-1, 1):
                column(m, place, side * (h2 + 0.11), 0.10, sill, head, 0.085)
            lintel = 0.68
            box(-h2 - 0.02, h2 + 0.02, -0.02, 0.14, head - 0.12, head)
            box(-lintel + 0.04, lintel - 0.04, -0.02, 0.28, head, head + 0.10)
            box(-lintel, lintel, -0.02, 0.36, head + 0.10, head + 0.22, top_=(-lintel + 0.04, lintel - 0.04, 0.24))
            # a broad leaf-shaped arch fills the wall up to the capitals
            crest = head + 0.22
            rise = base + (CAPITAL + 0.07) * H - crest
            relief_arch(m, place, lintel * 2.1, crest, rise, 0.13)
            name = ("deity_four_arm", "deity_slim")[i % 2]
            tall = min((head - 0.12 - sill - seat) * 0.99, (w + 0.06) / figures.WIDTH[name])
            figures.add(m, name, placer(face, along, d - depth, sill + seat), tall, "stucco",
                        detail="near" if storey == "lower" else "far")
        p.add(m)
