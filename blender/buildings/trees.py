"""Trees and shrubs: a few low-polygon models, each placed many times as shared meshes.

Positions come from docs/research/surroundings.json (sizes from courtyard-today.md, section 3); the treetops beyond
the walls are scattered over its ground-cover areas and tagged approximate. Every tree is one mesh with one cut-out
material (textures/tree-atlas.png, painted by tools/make_tree_textures.py), so it costs one draw call.
Crowns are clumps of leaf cards whose lighting normals point away from the middle, so that they shade as round masses.
Trunks inside the court get a collision post; leaves never collide.
"""
import json
import math
import random
from pathlib import Path

from buildings.ground import floor_z, in_water_or_edge
from lib.geom import Mesh

SURVEY = Path(__file__).resolve().parents[2] / "docs" / "research" / "surroundings.json"


def _cell(x0, y0, x1, y1, pad=2):
    """Atlas rectangle in pixels from the top -> (u0, v0, u1, v1) with v upwards."""
    return ((x0 + pad) / 1024, 1 - (y1 - pad) / 1024, (x1 - pad) / 1024, 1 - (y0 + pad) / 1024)


CELLS = {
    "palm": _cell(0, 0, 1024, 256, 0), "neem": _cell(0, 256, 512, 640), "broad": _cell(512, 256, 1024, 640),
    "feather": _cell(0, 640, 384, 1024), "oval": _cell(384, 640, 768, 1024), "bark": _cell(768, 640, 896, 1024),
    "palm-bark": _cell(896, 640, 960, 1024), "nut": _cell(960, 640, 1024, 768, 6),
    "stem": _cell(960, 768, 1024, 896, 6), "masonry": _cell(960, 896, 1024, 1024, 6),
}


def _add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _norm(a):
    n = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Plant(Mesh):
    """A Mesh that also keeps one lighting normal per face corner."""

    def __init__(self):
        super().__init__()
        self.normals = {}
        self.shades = {}  # face -> colour the picture is multiplied by (dark inside a crown, a tree's own tone)

    def face(self, pts, uv, normals, shade=(1.0, 1.0, 1.0)):
        self.shades[len(self.faces)] = shade
        self.normals[len(self.faces)] = [_norm(n) for n in normals]
        self.poly(pts, "tree", uv=uv, smooth=True)

    def tube(self, path, radii, cell="bark", sides=6):
        u0, v0, u1, v1 = CELLS[cell]
        rings, side = [], None
        for i, p in enumerate(path):
            t = _norm(_sub(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]))
            ref = side or ((1, 0, 0) if abs(t[0]) < 0.9 else (0, 1, 0))
            side = _norm(_add(ref, t, -sum(a * b for a, b in zip(ref, t))))
            other = _cross(t, side)
            dirs = [_add((side[0] * math.cos(a), side[1] * math.cos(a), side[2] * math.cos(a)), other, math.sin(a))
                    for a in (2 * math.pi * k / sides for k in range(sides))]
            rings.append([(_add(p, d, radii[i]), d) for d in dirs])
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            for k in range(sides):
                q = (a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k])
                ua, ub = u0 + (u1 - u0) * k / sides, u0 + (u1 - u0) * (k + 1) / sides
                self.face([c[0] for c in q], [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], [c[1] for c in q])

    def card(self, centre, facing, width, height, cell, roll, normal_of, shade=(1.0, 1.0, 1.0)):
        """A leaf picture, its front towards `facing`; lighting comes from normal_of(point), not from the card."""
        f = _norm(facing)
        right = _norm(_cross((0, 0, 1) if abs(f[2]) < 0.95 else (0, 1, 0), f))
        up = _cross(f, right)
        c, s = math.cos(roll), math.sin(roll)
        a = tuple(right[i] * c + up[i] * s for i in range(3))
        b = tuple(up[i] * c - right[i] * s for i in range(3))
        u0, v0, u1, v1 = CELLS[cell]
        pts = [_add(_add(centre, a, x * width / 2), b, y * height / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.face(pts, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [normal_of(p) for p in pts], shade)

    def crown(self, rng, lobes, cards, size, cell, middle, hang=False, tint=(1.0, 1.0, 1.0)):
        """lobes = [(centre, radius, height radius)]; cards cover each lobe's shell in proportion to its area."""
        total = sum(r * r for _, r, _ in lobes)
        for centre, r, rz in lobes:
            count = max(6, round(cards * r * r / total))
            for i in range(count):
                z = 1 - 2 * (i + 0.5) / count
                ring, a = math.sqrt(1 - z * z), i * 2.39996 + rng.random() * 0.7
                d = (ring * math.cos(a), ring * math.sin(a), z)
                k = rng.uniform(0.62, 0.98) if i % 4 else rng.uniform(0.25, 0.6)  # some inside, to close gaps
                at = (centre[0] + d[0] * r * k, centre[1] + d[1] * r * k, centre[2] + d[2] * rz * k)
                face = _norm((d[0] + rng.uniform(-0.6, 0.6), d[1] + rng.uniform(-0.6, 0.6), d[2] + rng.uniform(-0.3, 0.8)))
                if hang:
                    face = _norm((face[0], face[1], face[2] * 0.55 + rng.uniform(-0.2, 0.35)))

                def light(p, c=centre):
                    whole, own = _norm(_sub(p, middle)), _norm(_sub(p, c))
                    return (whole[0] * 0.55 + own[0] * 0.45, whole[1] * 0.55 + own[1] * 0.45,
                            whole[2] * 0.55 + own[2] * 0.45 + 0.35)

                s = size * rng.uniform(0.75, 1.2)
                roll = rng.uniform(-0.25, 0.25) if hang else rng.uniform(0, 2 * math.pi)
                dark = 0.42 if k < 0.62 else 0.72 + 0.28 * min(1.0, max(0.0, d[2] + 0.6))  # inside and underneath
                if hang:
                    dark = 0.65 + 0.35 * dark
                self.card(at, face, s, s * 0.8 if cell in ("neem", "broad") else s, cell, roll, light,
                          tuple(c * dark for c in tint))


def _trunk(m, rng, path, r0, r1, sides):
    n = len(path) - 1
    m.tube(path, [r0 * (1.35 if i == 0 else 1) + (r1 - r0) * i / n for i in range(len(path))], sides=sides)


def broadleaf(seed, height, spread, fork, cards, size, cell, lobes=7, trunk=0.45, boughs=5, sides=7,
              tint=(1.0, 1.0, 1.0)):
    """A trunk that forks into boughs, each carrying a clump of leaves; one more clump on top."""
    rng = random.Random(seed)
    m = Plant()
    r = spread / 2
    mid_z = fork + (height - fork) * 0.5
    clumps = [((rng.uniform(-0.1, 0.1) * r, rng.uniform(-0.1, 0.1) * r, height - r * 0.46), r * 0.5, r * 0.46)]
    for i in range(lobes - 1):
        a = i * 2 * math.pi / (lobes - 1) + rng.uniform(-0.3, 0.3)
        size_r = r * rng.uniform(0.38, 0.48)
        out = r - size_r * rng.uniform(0.9, 1.15)
        z = fork + (height - fork) * rng.uniform(0.3, 0.55) + (0.1 * (height - fork) if i % 2 else 0)
        clumps.append(((out * math.cos(a), out * math.sin(a), z), size_r, min(size_r * 0.82, (height - z) * 0.9)))
    top = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), fork)
    _trunk(m, rng, [(0, 0, 0), (top[0] * 0.3, top[1] * 0.3, fork * 0.5), top], trunk, trunk * 0.7, sides)
    for c, _, _ in (clumps[1:] + clumps[:1])[:boughs]:
        half = (c[0] * 0.45, c[1] * 0.45, fork + (c[2] - fork) * 0.65)
        m.tube([top, half, c], [trunk * 0.5, trunk * 0.3, trunk * 0.12], sides=max(3, sides - 2))
    m.crown(rng, clumps, cards, size, cell, (0, 0, mid_z - 0.15 * r), tint=tint)
    return m


def palm(seed, height, lean, fronds=23):
    """Coconut: a slim ringed trunk that leans and then stands up, and arching fronds. `height` = base of the crown."""
    rng = random.Random(seed)
    m = Plant()
    path = [(lean * (1 - (1 - t) ** 1.8), 0, height * t) for t in (0, 0.06, 0.18, 0.34, 0.52, 0.7, 0.86, 1.0)]
    m.tube(path, [0.27, 0.19, 0.165, 0.15, 0.14, 0.135, 0.13, 0.15], "palm-bark", 6)
    head = path[-1]
    m.tube([head, _add(head, (0, 0, 0.55)), _add(head, (0, 0, 1.1))], [0.2, 0.17, 0.05], "stem", 6)
    crown = _add(head, (0, 0, 0.8))
    u0, v0, u1, v1 = CELLS["palm"]
    for i in range(fronds):
        a = i * 2.39996 + rng.uniform(-0.2, 0.2)
        age = (i + 0.5) / fronds  # 0 young and upright, 1 old and hanging
        lift = math.radians(78 - 100 * age + rng.uniform(-8, 8))
        length = rng.uniform(4.3, 5.3) * (0.78 + 0.22 * math.sin(math.pi * min(1, age + 0.2)))
        out = (math.cos(a), math.sin(a), 0)
        side = (-math.sin(a), math.cos(a), 0)
        p, pitch, spine = crown, lift, [crown]
        for _ in range(5):
            p = _add(_add(p, out, math.cos(pitch) * length / 5), (0, 0, 1), math.sin(pitch) * length / 5)
            spine.append(p)
            pitch = max(pitch - math.radians(16 + 9 * age), -1.45)
        widths = [0.3, 0.95, 1.12, 1.05, 0.8, 0.2]
        roll = rng.uniform(-0.35, 0.35)
        rows = []
        for j, (p, w) in enumerate(zip(spine, widths)):
            edges = [_add(_add(p, side, s * w * math.cos(roll)), (0, 0, 1), -w * 0.42 + s * w * math.sin(roll))
                     for s in (1, -1)]
            u = u0 + (u1 - u0) * j / 5
            rows.append([(edges[0], (u, v0)), (p, (u, (v0 + v1) / 2)), (edges[1], (u, v1))])
        for a_row, b_row in zip(rows, rows[1:]):
            for k in (0, 1):
                q = (a_row[k], b_row[k], b_row[k + 1], a_row[k + 1])
                pts = [c[0] for c in q]
                m.face(pts, [c[1] for c in q], [_add(_norm(_sub(p, _add(crown, (0, 0, -1.2)))), (0, 0, 0.5)) for p in pts])
    for i in range(7):  # coconuts
        a = i * 2.39996
        c = _add(head, (0.3 * math.cos(a), 0.3 * math.sin(a), rng.uniform(-0.05, 0.3)))
        for k in range(4):
            a0, a1 = k * math.pi / 2, (k + 1) * math.pi / 2
            for up in (1, -1):
                tri = [_add(c, (math.cos(a0) * 0.17, math.sin(a0) * 0.17, 0)),
                       _add(c, (math.cos(a1) * 0.17, math.sin(a1) * 0.17, 0)), _add(c, (0, 0, 0.21 * up))]
                tri = tri if up > 0 else tri[::-1]
                u0n, v0n, u1n, v1n = CELLS["nut"]
                m.face(tri, [(u0n, v0n), (u1n, v0n), ((u0n + u1n) / 2, v1n)], [_sub(p, c) for p in tri])
    return m


# The vanni's old trunk: it fell and lies nearly flat on two masonry props; a newer stem stands up from it.
VANNI_TRUNK = [(0, 0, 0), (-0.6, 0, 0.75), (-2.0, 0.15, 1.25), (-4.0, -0.1, 1.4), (-5.6, 0, 1.55)]
VANNI_PROPS = [(-2.1, 0.12, 0.98), (-4.6, -0.05, 1.18)]  # x, y, top


def vanni(seed):
    rng = random.Random(seed)
    m = Plant()
    m.tube(VANNI_TRUNK, [0.55, 0.42, 0.36, 0.32, 0.2], sides=8)
    for x, y, top in VANNI_PROPS:
        u0, v0, u1, v1 = CELLS["masonry"]
        h = 0.3
        ring = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
        for i in range(4):
            a, b = ring[i], ring[(i + 1) % 4]
            n = (b[1] - a[1], a[0] - b[0], 0)
            m.face([(*a, 0), (*b, 0), (*b, top), (*a, top)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [n] * 4)
        m.face([(*p, top) for p in ring], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(0, 0, 1)] * 4)
    fork = (-1.7, 0.1, 1.2)
    stem = [fork, (-1.2, 0.3, 3.2), (-1.5, 0.2, 5.0)]
    m.tube(stem, [0.28, 0.22, 0.17], sides=7)
    clumps = [((-1.6, 0.2, 7.3), 3.0, 1.7), ((2.2, 1.0, 6.2), 2.8, 1.6), ((-5.2, -0.6, 6.0), 2.9, 1.7),
              ((-1.0, -3.3, 5.9), 2.6, 1.6), ((-2.6, 3.5, 6.1), 2.6, 1.6), ((-6.0, 0.3, 3.2), 1.5, 1.1)]
    for i, (c, _, _) in enumerate(clumps):
        start = VANNI_TRUNK[-1] if i == 5 else stem[-1]
        m.tube([start, _add(((start[0] + c[0]) / 2, (start[1] + c[1]) / 2, (start[2] + c[2]) / 2), (0, 0, 0.6)), c],
               [0.15, 0.09, 0.03], sides=4)
    m.crown(rng, clumps, 230, 1.55, "feather", (-1.6, 0, 5.4), hang=True)
    return m


def dome(seed, height, spread, cards, size, cell, squash, lean=0.0, grounded=False):
    """A small ornamental or grounded bush: short stem under a tidy head of leaves."""
    rng = random.Random(seed)
    m = Plant()
    r = spread / 2
    rz = r * squash
    # grounded bushes sit right on the soil with foliage brushing z=0 (no floating mushroom gap)
    c = (lean, 0, rz * 0.68 if grounded else height - rz)
    fork = (lean * 0.5, 0, max(0.15, c[2] - rz * 0.7))
    m.tube([(0, 0, -0.08 if grounded else 0.0), fork], [0.09 + spread * 0.015, 0.07], sides=5)
    for k in (-1, 1):
        m.tube([fork, (c[0] + k * r * 0.4, 0, c[2])], [0.06, 0.03], sides=4)
    if grounded:
        lobes = [
            (c, r * 0.85, rz * 0.9),
            ((c[0] + r * 0.42, r * 0.25, rz * 0.48), r * 0.55, rz * 0.58),
            ((c[0] - r * 0.38, -r * 0.28, rz * 0.45), r * 0.55, rz * 0.55),
        ]
        m.crown(rng, lobes, cards, size, cell, c)
    else:
        m.crown(rng, [(c, r, rz)], cards, size, cell, c)
    return m


def prototypes():
    """key -> (mesh, reference height, reference crown, trunk radius)."""
    out = {
        "neem-a": (broadleaf(11, 13, 16, 6.2, 330, 2.3, "neem", lobes=8), 13, 16, 0.45),  # high fork: it clears the shrine roof
        "neem-b": (broadleaf(23, 13, 15.5, 3.8, 290, 2.3, "neem", lobes=8), 13, 15.5, 0.45),
        "round-a": (broadleaf(31, 13.5, 18, 2.8, 350, 2.6, "broad", lobes=8, trunk=0.55), 13.5, 18, 0.55),
        "round-b": (broadleaf(47, 9, 9, 2.4, 230, 1.7, "broad", lobes=7, trunk=0.28), 9, 9, 0.28),
        "young": (broadleaf(59, 5.5, 5.5, 1.9, 120, 1.25, "oval", lobes=6, trunk=0.13, boughs=4, sides=6), 5.5, 5.5, 0.13),
        "cassia": (broadleaf(61, 7, 7, 1.3, 150, 1.6, "oval", lobes=6, trunk=0.22, boughs=4, sides=6), 7, 7, 0.22),
        "vanni": (vanni(71), 9, 13, 0.5),
        "umbrella": (dome(83, 2.5, 2.6, 80, 0.85, "oval", 0.55, lean=0.35), 2.5, 2.6, 0.13),
        "shrub": (dome(89, 1.6, 1.7, 92, 0.65, "broad", 0.82, grounded=True), 1.6, 1.7, 0.1),
    }
    # Beyond the walls: four shapes and greens near by, three cheaper ones for the skyline.
    olive, dark, grey = (1.3, 1.12, 0.75), (0.62, 0.7, 0.72), (1.05, 1.08, 1.35)
    for key, seed, h, d, fork, cards, size, cell, lobes, tint in (
            ("far-a", 97, 11, 11, 3.0, 80, 3.3, "broad", 5, (1.0, 1.0, 1.0)),
            ("far-b", 101, 11, 12, 3.2, 80, 3.5, "neem", 5, olive),
            ("far-c", 113, 13, 8, 3.6, 72, 2.8, "broad", 4, dark),
            ("far-d", 127, 8.5, 13, 2.6, 82, 3.2, "neem", 6, grey)):
        out[key] = (broadleaf(seed, h, d, fork, cards, size, cell, lobes=lobes, trunk=0.3, boughs=3, sides=4, tint=tint), h, d, 0.3)
    for key, seed, h, d, size, lobes, tint in (("tiny-a", 103, 10, 10, 4.2, 3, (0.9, 0.95, 0.9)),
                                              ("tiny-b", 131, 11, 8, 3.6, 2, olive), ("tiny-c", 137, 8, 12, 4.4, 4, dark)):
        out[key] = (broadleaf(seed, h, d, h * 0.28, 34, size, "broad", lobes=lobes, trunk=0.3, boughs=0, sides=4, tint=tint),
                    h, d, 0.3)
    for key, seed, lean in (("palm-a", 3, 0.4), ("palm-b", 5, 1.5), ("palm-c", 8, 2.6), ("palm-d", 19, 3.5)):
        out[key] = (palm(seed, 13.0, lean), 14.5, 9.0, 0.19)
    return out


# id in surroundings.json -> model
COURT = {
    "court-neem-amman": "neem-a", "court-karuvurar": "neem-b", "court-south-west-large": "round-a",
    "court-south-west-small": "round-b", "court-prosopis": "vanni", "court-cassia": "cassia",
    "court-guettarda": "shrub", "court-couroupita": "round-b", "court-lawn-shrub": "round-b",
    "court-north-lawn": "young", "court-south-umbrella": "umbrella", "court-cassia-shrub": "shrub",
}
# Turns (degrees) that keep a model's long side clear of buildings; other trees turn by chance.
TURN = {"court-prosopis": 180}
# Nudges in metres, within the survey's error, that keep a crown off a roof.
NUDGE = {"court-neem-amman": (1.6, 0.0)}
# Round clipped bushes on the lawn between the two east gates (photos of November 2026).
GATE_BUSHES = [(190, 12), (190, -12), (203, 9.5), (203, -9.5), (213, 11), (213, -11), (226, 9), (226, -9)]
# area id -> (spacing in metres, height range, bounds that replace the area's own where walls would be hit)
SCATTER = {
    "sivaganga-park": (13.0, (10, 17), (-60, 235, 70, 215)),
    "west-yard": (13.0, (7, 13), (-135, -74, -58, 88)),
    "strip-south-scrub": (9.0, (5, 9), (-140, 245, -92, -80)),
    "canal-bank-trees-north": (11.0, (6, 10), (-163, 248, -119, -103)),
    "canal-bank-trees-south": (14.0, (7, 11), (-163, 248, -162, -147)),
    "statue-park": (19.0, (6, 11), (272, 335, 26, 270)),
    "east-ditch": (13.0, (2, 4), (288, 308, -104, -30)),  # scrub in the dry moat
}


def _near_wall(x, y, wall, reach):
    for (ax, ay), (bx, by) in zip(wall, wall[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - ax - t * dx, y - ay - t * dy) < reach:
            return True
    return False


def _inside(x, y, ring):
    inside = False
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            inside = not inside
    return inside


def placements(survey, walls):
    """(id, model, x, y, height, crown, turn in radians, confidence)."""
    rng = random.Random(2026)
    water = [w["polygon"] for w in survey["water"]]
    houses = [b["polygon"] for b in survey["context"] if b["kind"] == "building"]
    trees = {t["id"]: t for t in survey["trees"]}
    out = []

    def put(name, key, x, y, h, crown, confidence, turn=None):
        turn = rng.uniform(0, 2 * math.pi) if turn is None else math.radians(turn)
        out.append((name, key, x, y, h, crown, turn, confidence))

    palms = 0
    for name, t in trees.items():
        h, crown, conf = t["height"], t["crown_diameter"], t["confidence"]
        if name in COURT:
            dx, dy = NUDGE.get(name, (0, 0))
            put(name, COURT[name], t["x"] + dx, t["y"] + dy, h, crown, conf, TURN.get(name))
        elif "Cocos" in t["species"]:
            key = ("palm-a", "palm-b", "palm-c", "palm-d")[rng.randrange(4)]
            py = min(-65.0, t["y"] + rng.uniform(-6.0, 3.5)) if t["y"] < -60 else t["y"] + rng.uniform(-2.5, 2.5)
            px = t["x"] + rng.uniform(-2.5, 2.5)
            put(name, key, px, py, h * rng.uniform(0.76, 1.24), rng.uniform(7.8, 11.0), conf)
            palms += 1
        elif "Plumeria" in t["species"]:
            put(name, "round-b", t["x"], t["y"], h, crown, conf)
        else:
            crown = min(crown, 14)
            if not any(_near_wall(t["x"], t["y"], w, crown / 2 + 2) for w in walls):
                put(name, ("far-a", "far-b", "far-c", "far-d")[rng.randrange(4)], t["x"], t["y"], h, crown, conf)
    # Irregular groves and scattered groups of palms behind the south wall (col-rh19, col-09): varied depth, height, lean & gaps
    x = -56.0
    while x < 178:
        cluster = rng.choice((1, 2, 2, 3, 4))
        for _ in range(cluster):
            key = ("palm-a", "palm-b", "palm-c", "palm-d")[rng.randrange(4)]
            px = x + rng.uniform(-3.5, 3.5)
            py = rng.uniform(-92.0, -68.0)
            ph = rng.uniform(9.5, 19.0)
            put(f"south-palm-back-{palms:02d}", key, px, py, ph, rng.uniform(7.6, 11.2), "approximate")
            palms += 1
        x += rng.uniform(11.0, 26.0)
    for i, (x, y) in enumerate(GATE_BUSHES):
        put(f"gate-bush-{i + 1}", "shrub", x, y, 1.5, 1.7, "approximate")
    for area, (step, (h0, h1), (x0, x1, y0, y1)) in SCATTER.items():
        n, y = 0, y0 + min(step, y1 - y0) / 2
        while y <= y1:
            x = x0 + rng.uniform(0, step)
            while x <= x1:
                px, py = x + rng.uniform(-0.4, 0.4) * step, y + rng.uniform(-0.4, 0.4) * min(step, y1 - y0)
                h = rng.uniform(h0, h1)
                h *= rng.choice((0.72, 0.9, 1.0, 1.0, 1.12, 1.25))
                crown = min(h * rng.uniform(0.6, 1.4) * (1.6 if area == "east-ditch" else 1.0), 5.0 if area == "east-ditch" else 99.0)
                x += step * rng.uniform(0.75, 1.35)
                # gaps, and nothing standing in a wall, in water, or on the east ditch coping
                if (rng.random() < 0.12 or in_water_or_edge(px, py)
                        or any(_near_wall(px, py, w, crown / 2 + 3) for w in walls)
                        or any(_inside(px, py, ring) for ring in water)
                        or any(_inside(px, py, ring) or _near_wall(px, py, ring + ring[:1], crown / 2 + 1) for ring in houses
                               if abs(ring[0][0] - px) < 60 and abs(ring[0][1] - py) < 60)):
                    continue
                if area == "east-ditch":
                    key = "shrub" if rng.random() < 0.7 else "young"
                elif py > 135 or py < -155 or px > 360 or px < -165:
                    key = ("tiny-a", "tiny-b", "tiny-c")[rng.randrange(3)]
                else:
                    key = ("far-a", "far-b", "far-c", "far-d")[rng.randrange(4)]
                put(f"{area}-{n:03d}", key, px, py, h, crown, "approximate")
                n += 1
            y += step
    return out


def instance(name, model, models, x, y, z, height, crown, turn, confidence="approximate", part="trees"):
    """One entry for ctx.instances: `model` from prototypes(), sized to `height` and `crown`, turned `turn` radians.
    Other modules use this to plant more of the same trees; copies of one model share one mesh."""
    mesh, ref_h, ref_crown, _ = models[model]
    return dict(name=f"tree-{name}", key=f"tree-{model}", mesh=mesh, position=(x, y, z), turn=turn,
                scale=(crown / ref_crown, crown / ref_crown, height / ref_h),
                props=dict(era="modern", part=part, confidence=confidence, shared=1))


def build(ctx):
    survey = json.loads(SURVEY.read_text())
    models = prototypes()
    fort = [ctx.D.v("fort_wall.polyline_xy"), ctx.D.v("fort_wall.east_face_polyline_xy")]
    posts = ctx.part("tree-trunks", "trees", "modern", "approximate")
    ctx.instances = getattr(ctx, "instances", [])  # other modules may share meshes too
    for name, key, x, y, h, crown, turn, confidence in placements(survey, fort):
        _, ref_h, ref_crown, trunk = models[key]
        sz, sxy = h / ref_h, crown / ref_crown
        z = floor_z(x, y) - (0.08 if key == "shrub" else 0.0)
        ctx.instances.append(instance(name, key, models, x, y, z, h, crown, turn, confidence))
        if not name.startswith("court-") or key == "shrub":
            continue
        solid = Mesh()
        if key == "vanni":  # the low trunk and its props block the way
            c, s = math.cos(turn), math.sin(turn)
            for (ax, ay, _), (bx, by, _) in zip(VANNI_TRUNK, VANNI_TRUNK[1:]):
                for t in (0.0, 0.34, 0.67, 1.0):
                    lx, ly = (ax + (bx - ax) * t) * sxy, (ay + (by - ay) * t) * sxy
                    solid.cylinder(x + c * lx - s * ly, y + s * lx + c * ly, 0.35, 0, 1.9 * sz, "granite", n=6)
        else:
            solid.cylinder(x, y, max(0.12, trunk * sxy * 1.1), 0, min(2.5, h), "granite", n=8)
        posts.add(solid, vis=False, col=True)
