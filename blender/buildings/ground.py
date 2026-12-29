"""Ground, paving, lawns, moat, canal and causeway. One closed rectilinear solid, so nothing z-fights."""
import json
import math
import random
from pathlib import Path

from lib.geom import Mesh, Solid

EDGE = (-1500.0, 1600.0, -1500.0, 1600.0)  # flat land well past the site, so no edge shows on the horizon
MOAT_NORTH = 360.0  # the east and west moats are not modelled beyond the fort wall
SKIN = -0.2  # depth of the surface layer that carries the paving material
EAST_DEPTH = -3.0    # floor of the dry east ditch (approximate; the published 4.57 m is for the larger fort moat)
WEST_WATER = -1.8    # the west moat stands high and is mostly covered by plants
FORECOURT = 13.7     # half width of the paved forecourt across the ditch
SURVEY = Path(__file__).resolve().parents[2] / "docs" / "research" / "surroundings.json"
_MODELS = None       # trees.py's prototypes, built once


def build(ctx):
    D = ctx.D
    p = ctx.part("ground", "ground", "unknown", "approximate")
    s = Solid()
    x0, x1, y0, y1 = EDGE
    s.add(x0, x1, y0, y1, -6, 0, "fort-earth")

    def cover(ax0, ax1, ay0, ay1, mat):
        s.add(ax0, ax1, ay0, ay1, SKIN, 0, mat)

    def bounds(path):
        return [D.v(f"{path}.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]

    cover(*bounds("enclosure"), "court-brick")
    # granite flag walks over the brick (docs/research/courtyard-today.md)
    cover(-45, 169, -23.6, -20.4, "walk-granite")  # south of the hall and platform
    cover(-50, 170, 51.0, 54.4, "walk-granite")    # along the north cloister
    for wx0, wx1, wy0, wy1 in ((68.0, 71.0, -20.4, 20.4), (68.0, 71.0, 20.4, 51.0),   # before the hall steps
                               (13.2, 15.8, 15.2, 51.0),                             # east of Chandikeshvara
                               (111.6, 114.2, 15.9, 51.0)):                          # by the Amman shrine
        cover(wx0, wx1, wy0, wy1, "walk-granite-ns")
    for lawn in ("lawn_north", "lawn_south"):
        cover(*bounds(f"site.paving.{lawn}"), "lawn")
    gap0, gap1 = D.v("space_between_gopurams.x_min"), D.v("space_between_gopurams.x_max")
    # green lawn fills the space between the two gates along the east courtyard outer wall (ye010, ye012)
    cover(gap0, gap1, -58.0, -3.5, "lawn")
    cover(gap0, gap1, 3.5, 58.0, "lawn")
    # axial flags, from the porch stair to the causeway
    half = D.v("site.paving.path_width") / 2
    cover(D.v("mukhamandapa_porch.front_stair.x_bottom") - 1, D.v("moat.causeway.x_min"), -half, half, "walk-granite")
    half = D.v("space_between_gopurams.approach_path_width") / 2
    cover(gap0, gap1, -half, half, "granite")

    # the walk between the gates has a brick-red runner (ye007, ye010)
    cover(gap0, D.v("moat.causeway.x_min"), -0.9, 0.9, "brick")
    depth = -D.v("moat.depth")
    water = D.v("moat.south_canal.water_z")
    north, south = D.v("moat.south_canal.y_north_bank"), D.v("moat.south_canal.y_south_bank")
    east0, east1 = D.v("moat.east.x_min"), D.v("moat.east.x_max")
    west0, west1 = D.v("moat.west.x_min"), D.v("moat.west.x_max")
    pools = [(x0, x1, south, north), (east0, east1, north, MOAT_NORTH), (west0, west1, north, MOAT_NORTH)]
    canal, east, west = pools
    s.cut(*canal, depth, 0)
    s.add(*canal, depth, water, "water")
    # the east moat is a dry ditch with patchy dry grass/bare earth and dark stone sides (surroundings.md, moat.jpg)
    s.cut(*east, EAST_DEPTH, 0)
    s.add(*east, -6, EAST_DEPTH, "fort-earth")
    s.add(east0, east0 + 0.6, north, MOAT_NORTH, EAST_DEPTH, 0, "moat-granite-floor-dark")
    s.add(east1 - 0.6, east1, north, MOAT_NORTH, EAST_DEPTH, 0, "moat-granite-floor-dark")
    s.cut(*west, depth, 0)
    s.add(*west, depth, WEST_WATER, "water")
    cy = D.v("maratha_entrance.centre_y")
    # the forecourt before the outer gate is much wider than the walkable causeway (ye007)
    s.add(east0, east1, cy - FORECOURT, cy + FORECOURT, -6, 0, "moat-granite-floor-dark")
    cover(D.v("moat.causeway.x_min"), D.v("moat.causeway.x_max"), cy - FORECOURT, cy + FORECOURT, "granite")
    cover(D.v("moat.causeway.x_min"), D.v("moat.causeway.x_max"), cy - 1.1, cy + 1.1, "brick")
    p.solid(s)

    moat_revetment(ctx, east0, east1, north, cy)
    banks(ctx, (west0, west1, north), depth, water)
    fences(ctx)
    west_plants(ctx, west0, west1, north)
    yard(ctx)
    skyline(ctx)


def moat_revetment(ctx, east0, east1, north, cy):
    """Rough dark brown-black stone retaining walls with small uneven blocks, subtle vertical water stains and a slight
    step near the top (wall.jpg, moat.jpg). Uses dust-free dark stone materials so faces below z=0 keep dark tone."""
    p = ctx.part("moat-walls", "fort-wall", "maratha", "approximate")
    m = Mesh()
    rng = random.Random(53)
    spans = [(north + 1.0, cy - FORECOURT), (cy + FORECOURT, 180.0)]
    block_mats = ("moat-granite-upper", "moat-granite-upper", "moat-granite-ceiling", "moat-granite-floor", "moat-granite-flake")
    for x, sign in ((east0 + 0.6, 1.0), (east1 - 0.6, -1.0)):
        for y0, y1 in spans:
            # slight step/coping near the top only; main wall stays one continuous dark rough stone (hall-floor-dark)
            xa, xb = sorted((x - sign * 0.04, x + sign * 0.10))
            m.box(xa, xb, y0, y1, -0.26, -0.02, "moat-granite-upper")
            # small uneven dark blocks and subtle vertical water-stain patches across the wall face (wall.jpg, moat.jpg)
            y = y0 + 0.6
            while y < y1 - 1.2:
                # 1-2 small proud blocks per metre, varied heights and close dark tones (no horizontal banding)
                for _ in range(rng.randrange(1, 3)):
                    bw = rng.uniform(0.32, 0.88)
                    bh = rng.uniform(0.18, 0.34)
                    bz = rng.uniform(EAST_DEPTH + 0.12, -0.62)
                    proud = rng.uniform(0.02, 0.055)
                    xa, xb = sorted((x - sign * 0.02, x + sign * proud))
                    m.box(xa, xb, y, min(y + bw, y1 - 0.15), bz, bz + bh, block_mats[rng.randrange(len(block_mats))])
                # subtle vertical damp/water-stain run hanging below the top step (close dark value, no hard stripes)
                if rng.random() < 0.42:
                    sw = rng.uniform(0.18, 0.55)
                    drop = rng.uniform(0.45, 1.85)
                    xa, xb = sorted((x - sign * 0.01, x + sign * 0.018))
                    m.box(xa, xb, y, min(y + sw, y1 - 0.15), -0.26 - drop, -0.26, "moat-granite-ceiling")
                y += rng.uniform(0.75, 1.65)
            # rough dark stone buttresses along the retaining wall
            by = y0 + 12.0
            while by < y1 - 10.0:
                xa, xb = sorted((x - sign * 0.05, x + sign * 0.46))
                first = len(m.faces)
                m.box(xa, xb, by - 0.8, by + 0.8, EAST_DEPTH, -0.22, "moat-granite-floor-dark")
                for i in range(first, len(m.faces)):  # darkest sides: lit edge-on they show as a pale sliver
                    if len({m.verts[v][1] for v in m.faces[i]}) == 1:
                        m.mats[i] = "moat-granite-ceiling"
                by += 22.0
    # matching dark rough stone + slight top step + uneven blocks on the forecourt side retaining walls (y = cy +- FORECOURT)
    for side in (-1.0, 1.0):
        yf = cy + side * FORECOURT
        ya, yb = sorted((yf - side * 0.04, yf + side * 0.10))
        m.box(east0 + 0.5, east1 - 0.5, ya, yb, -0.26, -0.02, "moat-granite-upper")
        x = east0 + 1.0
        while x < east1 - 1.5:
            for _ in range(rng.randrange(1, 3)):
                bw = rng.uniform(0.35, 0.85)
                bh = rng.uniform(0.18, 0.34)
                bz = rng.uniform(EAST_DEPTH + 0.12, -0.62)
                ya, yb = sorted((yf - side * 0.02, yf + side * rng.uniform(0.02, 0.05)))
                m.box(x, min(x + bw, east1 - 0.6), ya, yb, bz, bz + bh, block_mats[rng.randrange(len(block_mats))])
            if rng.random() < 0.45:
                sw = rng.uniform(0.18, 0.5)
                drop = rng.uniform(0.45, 1.7)
                ya, yb = sorted((yf - side * 0.01, yf + side * 0.018))
                m.box(x, min(x + sw, east1 - 0.6), ya, yb, -0.26 - drop, -0.26, "moat-granite-ceiling")
            x += rng.uniform(0.85, 1.8)
    p.add(m)


def banks(ctx, west, depth, water):
    """Earth slopes down to the water on both banks of the canal and the west moat."""
    D = ctx.D
    p = ctx.part("water-banks", "ground", "unknown", "approximate")
    m = Mesh()
    north, south = D.v("moat.south_canal.y_north_bank"), D.v("moat.south_canal.y_south_bank")
    x0, x1 = EDGE[0], EDGE[1]

    def slope(a, b, c, d, mat):
        """a-b is the top edge, c-d the foot; chooses the winding that faces upward."""
        pts = [a, b, d, c]
        u = [pts[1][i] - pts[0][i] for i in range(3)]
        v = [pts[2][i] - pts[0][i] for i in range(3)]
        m.poly(pts if u[0] * v[1] - u[1] * v[0] > 0 else pts[::-1], mat)

    foot = water - 0.4
    for bank, toward in ((north, -1), (south, 1)):
        mid = (x0, bank + toward * 2.2, -1.8), (x1, bank + toward * 2.2, -1.8)
        slope((x0, bank, 0.02), (x1, bank, 0.02), *mid, "lawn")
        slope(*mid, (x0, bank + toward * 5.5, foot), (x1, bank + toward * 5.5, foot), "fort-earth")
    w0, w1, y0 = west
    for bank, toward in ((w0, 1), (w1, -1)):
        foot = WEST_WATER - 0.4
        slope((bank, y0, 0.02), (bank, MOAT_NORTH, 0.02), (bank + toward * 4, y0, foot),
              (bank + toward * 4, MOAT_NORTH, foot), "lawn")
    p.add(m)


def floor_z(x, y):
    """Ground height for anything placed outside the court (trees.py uses this): the dry east ditch is sunk."""
    if 284.6 < x < 311.4 and -119.6 < y < MOAT_NORTH and abs(y - 0.8) > FORECOURT:
        return EAST_DEPTH
    if -145.5 < y < -119.6:
        return -4.0
    if -195.0 < x < -163.0 and -119.6 < y < MOAT_NORTH:
        return WEST_WATER
    return 0.0


def in_water_or_edge(x, y):
    """True inside the canal, west moat, or right on the east ditch's 0.6 m stone coping walls."""
    if -148.0 < y < -117.5:
        return True
    if -197.5 < x < -160.5 and -121.0 < y < MOAT_NORTH + 2.0:
        return True
    if -121.0 < y < MOAT_NORTH + 2.0 and abs(y - 0.8) > FORECOURT - 1.0:
        if 283.2 < x < 286.2 or 309.8 < x < 313.2:
            return True
    return False


def plant(ctx, name, key, x, y, z, height, crown, turn):
    """One of TREES' models, shared with theirs (docs/briefs/final/shared-meshes.md)."""
    global _MODELS
    if _MODELS is None:
        from buildings.trees import prototypes
        _MODELS = prototypes()
    mesh, ref_h, ref_crown, _ = _MODELS[key]
    ctx.instances = getattr(ctx, "instances", [])
    ctx.instances.append(dict(
        name=f"tree-{name}", key=f"tree-{key}", mesh=mesh, position=(x, y, z), turn=turn,
        scale=(crown / ref_crown, crown / ref_crown, height / ref_h),
        props=dict(era="modern", part="trees", confidence="approximate", shared=1)))


def west_plants(ctx, west0, west1, north):
    """Shrubs covering most of the west moat, and scrub on the floor of the east ditch."""
    rng = random.Random(7)
    n, y = 0, north + 7
    while y < 165:
        x = west0 + 5
        while x < west1 - 4:
            if rng.random() < 0.8:
                plant(ctx, f"moat-w-{n:03d}", "shrub", x + rng.uniform(-2, 2), y + rng.uniform(-3, 3), WEST_WATER - 0.2,
                      rng.uniform(0.8, 2.2), rng.uniform(6.5, 9.5), rng.uniform(0, 6.3))
                n += 1
            x += 7.0
        y += 8.0
    cy = ctx.D.v("maratha_entrance.centre_y")
    n = 0
    while n < 120:
        # bias scrub hugging the foot of the west ditch retaining wall like moat.jpg
        x = rng.uniform(285.2, 288.2) if n % 3 == 0 else rng.uniform(286.8, 309.2)
        y = rng.uniform(-114, 150)
        if abs(y - cy) < FORECOURT + 2.0:
            continue
        z = floor_z(x, y) - 0.14
        h = rng.uniform(1.1, 2.5)
        if math.hypot(x - 290.0, y - 55.0) < 4.0:  # keep the view along the long wall open from the bank
            y += 14.0
            z = floor_z(x, y) - 0.14
        plant(ctx, f"ditch-{n:03d}", "shrub", x, y, z, h, h * rng.uniform(1.25, 1.75), rng.uniform(0, 6.3))
        n += 1
    # a few small plants right at the foot of the forecourt retaining walls (moat.jpg)
    for side in (-1, 1):
        for fx in (286.5, 291.0, 297.5, 303.5):
            fy = cy + side * (FORECOURT + 1.1)
            h = rng.uniform(0.9, 1.7)
            plant(ctx, f"ditch-{n:03d}", "shrub", fx, fy, floor_z(fx, fy) - 0.14, h, h * rng.uniform(1.3, 1.7),
                  rng.uniform(0, 6.3))
            n += 1


def yard(ctx):
    """Stone slabs laid and strewn in the fort yard (ye004), and clipped hedges on the lawns between the gates
    (ye012)."""
    D = ctx.D
    rng = random.Random(23)
    p = ctx.part("yard-slabs", "ground", "modern", "approximate")
    m = Mesh()

    def slab(x, y, z, turn, lx, ly, high):
        c, s = math.cos(turn), math.sin(turn)
        ring = [(x + c * u - s * v, y + s * u + c * v) for u, v in
                ((-lx, -ly), (lx, -ly), (lx, ly * rng.uniform(0.7, 1.0)), (-lx * rng.uniform(0.8, 1.0), ly))]
        m.loft(ring, z, ring, z + high, "path-granite")
        m.cap(ring, z + high, "path-granite")

    # two broken lines of flags along the yard south and north of the courtyard wall
    for x0, x1, y in ((-75.0, 180.0, -76.0), (-75.0, 180.0, 76.0)):
        x = x0
        while x < x1:
            if rng.random() < 0.85:
                slab(x, y + rng.uniform(-0.15, 0.15), 0.0, rng.uniform(-0.08, 0.08), 0.55, 0.38, 0.035)
            x += 1.5
    # spare slabs lying near the fort wall, some stacked
    for cx, cy in ((-60, -88), (-8, -89), (55, -88), (118, -90), (196, -89), (-120, -30), (-125, 40), (30, 90)):
        for i in range(rng.randrange(5, 10)):
            slab(cx + rng.uniform(-6, 6), cy + rng.uniform(-2.5, 2.5), 0.02 * (i % 3), rng.uniform(-0.5, 0.5),
                 rng.uniform(0.7, 1.5), rng.uniform(0.3, 0.55), rng.uniform(0.08, 0.2))
    p.add(m)

    gap0, gap1 = D.v("space_between_gopurams.x_min"), D.v("space_between_gopurams.x_max")
    n = 0
    for x in (gap0 + 2.0, gap1 - 2.0):  # short rows of hedge against both gates' walls (ye012)
        for side in (-1, 1):
            for first, count in ((14.5, 3), (20.5, 5), (34.0, 4), (44.0, 3)):
                for i in range(count):
                    plant(ctx, f"hedge-{n:02d}", "shrub", x, side * (first + i * 0.9), -0.15, 1.15, 1.4,
                          rng.uniform(0, 6.3))
                    n += 1


def fences(ctx):
    """Muted beige-grey spear-headed iron fences along the walk between the two east gates (ye010, ye012)."""
    D = ctx.D
    p = ctx.part("gate-fences", "ground", "modern", "approximate")
    m = Mesh()
    x0, x1 = D.v("space_between_gopurams.x_min") + 1.0, D.v("space_between_gopurams.x_max") - 1.0
    half = D.v("space_between_gopurams.approach_path_width") / 2 + 0.3
    for y in (-half, half):
        for z in (0.2, 0.78):
            m.box(x0, x1, y - 0.015, y + 0.015, z, z + 0.04, "cloister-weathered")
        x = x0
        while x <= x1:
            m.cylinder(x, y, 0.016, 0.0, 0.95, "cloister-weathered", n=3, r_top=0.004)
            x += 0.36
    p.add(m)


def skyline(ctx):
    """Distant muted town silhouettes well behind the tree canopy, and layered belts of trees to the horizon."""
    rng = random.Random(11)
    p = ctx.part("town", "town", "modern", "approximate")
    m = Mesh()
    survey = json.loads(SURVEY.read_text())
    houses = []
    for b in survey["context"]:
        if b["kind"] != "building":
            continue
        pts = b["polygon"]
        if pts[0] == pts[-1]:
            pts = pts[:-1]
        cx, cy = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
        # keep blocky houses well back behind the canal/moat tree canopy so none stick out nakedly in view
        if -340 < cx < 460 and -320 < cy < 360:
            continue
        area = sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(pts, pts[1:] + pts[:1]))
        if area < 0:
            pts = pts[::-1]
        houses.append((cx, cy))
        h = min(6.5, b.get("height", 5.0) * rng.uniform(0.65, 0.9))
        wall = ("town-grey", "town-grey", "town-ochre", "town-cream")[rng.randrange(4)]
        m.loft(pts, 0.0, pts, h, wall)
        mid = (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts))
        if rng.random() < 0.35 and len(pts) <= 6:  # low tiled roof
            top = [(mid[0] + (x - mid[0]) * 0.3, mid[1] + (y - mid[1]) * 0.3) for x, y in pts]
            m.loft(pts, h, top, h + 1.2, "town-tile")
            m.cap(top, h + 1.2, "town-tile")
        else:  # flat roof behind a low parapet line
            m.cap(pts, h, "town-roof")
            m.loft(pts, h, pts, h + 0.35, "town-roof")
    p.add(m)

    n = 0

    def tree(x, y, low, high, near=False):
        nonlocal n
        if in_water_or_edge(x, y):
            return
        h = rng.uniform(low, high)
        pool = ("far-a", "far-b", "far-c", "far-d") if near else ("tiny-a", "tiny-b", "tiny-c")
        z = floor_z(x, y) - 0.2
        plant(ctx, f"horizon-{n:03d}", pool[rng.randrange(len(pool))], x, y, z, h,
              h * rng.uniform(0.95, 1.55), rng.uniform(0, 6.3))
        n += 1

    # lush mid-distance canopy & understory screening the south canal bank and east approach edge
    for x in range(-190, 410, 11):
        tree(x + rng.uniform(-4, 4), rng.uniform(-176, -151), 9, 16, near=True)
        if rng.random() < 0.65:
            sx, sy = x + rng.uniform(-4, 4), rng.uniform(-162, -149)
            if not in_water_or_edge(sx, sy):
                plant(ctx, f"canal-bush-{n:03d}", "shrub", sx, sy, floor_z(sx, sy) - 0.15,
                      rng.uniform(2.2, 4.2), rng.uniform(3.5, 6.5), rng.uniform(0, 6.3))
                n += 1
    for y in range(-165, 165, 14):
        if abs(y - 0.8) < 18:  # keep the main east approach clear
            continue
        tree(rng.uniform(336, 385), y + rng.uniform(-5, 5), 9, 16, near=True)
    # crowns standing among the distant houses
    for i, (x, y) in enumerate(houses):
        if i % 2 == 0:
            tree(x + rng.choice((-1, 1)) * rng.uniform(6, 12), y + rng.uniform(-8, 8), 9, 15)
    # layered belts further out, so that the flat land never meets the sky in a hard line
    for radius, count, low, high in ((390.0, 130, 10, 16), (560.0, 150, 14, 21), (820.0, 160, 18, 28)):
        for i in range(count):
            a = 2 * math.pi * (i + rng.uniform(-0.35, 0.35)) / count
            r = radius * rng.uniform(0.88, 1.12)
            x, y = 60.0 + r * math.cos(a), 30.0 + r * math.sin(a)
            tree(x, y, low, high)
