"""Surfaces: which scan, tile size and viewer-side effects each material gets, plus box-projected UVs.

Building modules only name a material. export.py asks this module for the UVs; the glb carries
base colour x scan texture (plain glTF) and material extras `surface`, which web/src/loaders.ts turns
into block joints, per-block colour, patches, staining and dust.

UV layer 0: metres / tile (box projection). UV layer 1: x = metres below a ledge or coping (NO_LEDGE
if none), y = 1 on narrow upright faces (pillars), which are not divided into courses.
For sculpture (`sculpt`) there are no courses or ledges, and UV layer 1 x = how hollow the surface is
(1 = bottom of a groove, -1 = top of a ridge), for dust and wear.
"""
import numpy as np

NO_LEDGE = 10.0
MEAN, ROUGH = 0.75, 0.85  # what tools/make_textures.py normalises the scans to

# ---- Strengths: tune these. Each build reads them; nothing else to edit. ----
COURSE_HEIGHT = (0.40, 0.65)   # metres, shortest and tallest course
BLOCK_LENGTH = (0.50, 1.30)    # metres
JOINT_DARKNESS = 0.2           # 0 = no line, 1 = black
JOINT_WIDTH = 0.006            # metres
EDGE_SHADE = 0.05              # darkening of the 5 cm margin round each block
BLOCK_TINT = 0.5               # colour difference from block to block
DRIFT = 0.85                   # broad drift between honey, pink-brown and grey-brown
DRIFT_SIZE = 5.0               # metres
STAIN = 0.55                   # under ledges and on copings
DUST = 0.45                    # foot of walls
PATCH = 0.18                   # soft light and dark

# Viewer effects, per material (all optional):
#   blocks: (course min, max, block length min, max)   joint, tint, drift, stain, dust, patch: see above
#   gloss: roughness variation
#   coping: (build time) streak from every top edge, for plaster that stops flush under a stone coping
# A free-standing pillar (part name with "pillars", or any narrow tall face) is one stone: no blocks.
_STONE = dict(set="stone", tile=2.0, normal=0.6)
_WEATHER = dict(patch=PATCH, stain=STAIN, dust=DUST, drift=DRIFT)
_DRESSED = dict(_WEATHER, blocks=(*COURSE_HEIGHT, *BLOCK_LENGTH), joint=JOINT_DARKNESS, tint=BLOCK_TINT,
                jointWidth=JOINT_WIDTH, edge=EDGE_SHADE, driftSize=DRIFT_SIZE)
_PLASTER = dict(set="plaster", tile=2.0, normal=0.7)

SURFACES = {
    "granite": dict(_STONE, **_DRESSED),
    "granite-tier": dict(_STONE, **dict(_DRESSED, normal=0.8, tint=BLOCK_TINT * 0.7, stain=STAIN * 1.3)),
    "granite-base": dict(_STONE, **dict(_DRESSED, blocks=(*COURSE_HEIGHT, 0.7, 1.6), tint=BLOCK_TINT * 0.6)),
    "granite-dark": dict(_STONE, **dict(_DRESSED, tint=BLOCK_TINT * 0.5, drift=DRIFT * 0.5)),
    # beams and pillars are long single stones: no courses at all
    "pavilion-granite": dict(_STONE, **_WEATHER, driftSize=DRIFT_SIZE * 0.6),
    "fort-stone": dict(_STONE, **dict(_DRESSED, normal=1.3, blocks=(0.2, 0.27, 0.3, 0.6), joint=JOINT_DARKNESS * 1.6,
                                      tint=BLOCK_TINT * 1.2, patch=0.3, stain=0.8, dust=0.6)),
    # dark polished stone: grain, mottling, pits, wear and dust are all made in the viewer from world position
    "nandi-stone": dict(sculpt=1.0),
    "mast-bronze": dict(patch=0.3, gloss=0.12),
    "mast-copper": dict(patch=0.22, gloss=0.18),
    "mast-copper-dark": dict(patch=0.25, gloss=0.12),
    "mast-brass": dict(patch=0.3, gloss=0.16),
    "mast-relief": dict(patch=0.45, gloss=0.2),
    "path-granite": dict(set="pavers", tile=2.0, normal=0.8, patch=0.25),
    "brick": dict(set="brick", tile=2.16, normal=0.8, patch=0.4),
    "stucco": dict(_PLASTER, patch=0.3, stain=0.6, dust=0.35),
    "whitewash": dict(_PLASTER, patch=0.3, stain=0.9, dust=0.45, coping=True),
    "painted": dict(_PLASTER, patch=0.25, stain=0.55, dust=0.3),
    "sand": dict(patch=0.3),
    "grass": dict(patch=0.45),
}

# Ground, drawn entirely in the viewer from world position (no scan, so no tile to repeat).
#   pave: 1 flat clay bricks, running bond; 2 granite flags on an east-west walk; 3 the same on a north-south walk
#   meadow: patchy grass, straw and bare red earth
SURFACES["court-brick"] = dict(pave=1.0)
SURFACES["walk-granite"] = dict(pave=2.0)
SURFACES["walk-granite-ns"] = dict(pave=3.0)
SURFACES["lawn"] = dict(meadow=1.0)
# Inscribed stone. UV layer 1: x = metres below the face's top, y = minus the face's height.
SURFACES["granite-inscribed"] = dict(SURFACES["granite-base"], inscribe=1.0, tint=BLOCK_TINT * 0.4)

# Inside the halls: long single stones, so no block courses.
SURFACES["hall-granite"] = dict(_STONE, patch=PATCH * 1.4, dust=DUST * 0.6, drift=DRIFT * 0.3, driftSize=DRIFT_SIZE * 0.4)
SURFACES["hall-ceiling"] = dict(_STONE, patch=0.3)
SURFACES["hall-upper"] = dict(_STONE, patch=0.3, gloss=0.1)
SURFACES["hall-inscribed"] = dict(SURFACES["hall-granite"], inscribe=1.0)
SURFACES["hall-floor"] = dict(_STONE, patch=0.35, gloss=0.16)
SURFACES["hall-floor-dark"] = dict(_STONE, patch=0.35, gloss=0.16)
for _n in ("floor-dark", "upper", "ceiling", "floor", "flake"):  # moat walls: same grain, no gloss
    SURFACES[f"moat-granite-{_n}"] = dict(_STONE, patch=0.35, normal=0.35)
SURFACES["shrine-buff"] = dict(SURFACES["granite-tier"])
SURFACES["shrine-weathered"] = dict(SURFACES["granite-tier"], stain=0.95)

# The gate towers: stucco streaked grey-black from every top edge, base stone in courses.
SURFACES["gate-stucco"] = dict(_PLASTER, patch=0.45, stain=1.0, dust=0.3, coping=True)
SURFACES["gate-shade"] = dict(_PLASTER, patch=0.5, stain=1.0, dust=0.3, coping=True)
SURFACES["gate-stone"] = dict(SURFACES["granite"], stain=STAIN * 1.4, patch=0.3)
SURFACES["gate-guardian"] = dict(_STONE, patch=0.25, stain=0.4)
SURFACES["gate-wood"] = dict(patch=0.3)

# Cloister and fort (CLOISTER): weathered grey-buff plaster streaked black below copings; faded wall paint; earth
SURFACES["cloister-weathered"] = dict(_PLASTER, patch=0.55, stain=1.0, dust=0.3, coping=True)
for _n in ("mural-ground", "mural-faded-red", "mural-faded-green", "mural-faded-ochre", "mural-faded-blue"):
    SURFACES[_n] = dict(_PLASTER, patch=0.7, stain=0.35, dust=0.2)
SURFACES["fort-earth"] = dict(meadow=2.0)  # red-brown trodden earth with patches of grass

# Stopgap for modules that predate a material: (part name, material they use) -> material to show.
OVERRIDES = {("fort-wall", "granite"): "fort-stone", ("ground", "granite"): "path-granite"}


def _normal(pts):
    x = y = z = 0.0
    for a, b in zip(pts, pts[1:] + pts[:1]):
        x += (a[1] - b[1]) * (a[2] + b[2])
        y += (a[2] - b[2]) * (a[0] + b[0])
        z += (a[0] - b[0]) * (a[1] + b[1])
    length = (x * x + y * y + z * z) ** 0.5
    return (x / length, y / length, z / length) if length > 1e-12 else (0.0, 0.0, 1.0)


class Ledges:
    """Every level face in the visible model, to ask what meets the top edge of a wall."""

    CELL = 8.0

    def __init__(self, meshes):
        self.cells = {}
        for mesh in meshes:
            for face in mesh.faces:
                pts = [mesh.verts[i] for i in face]
                zs = [p[2] for p in pts]
                if max(zs) - min(zs) > 1e-3:
                    continue
                n = _normal(pts)[2]
                if abs(n) < 0.99:
                    continue
                box = (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts),
                       zs[0], n > 0)
                x0, x1, y0, y1 = (int(c // self.CELL) for c in box[:4])
                if (x1 - x0 + 1) * (y1 - y0 + 1) > 400:  # the ground: nothing hangs on it
                    continue
                for cx in range(x0, x1 + 1):
                    for cy in range(y0, y1 + 1):
                        self.cells.setdefault((cx, cy), []).append(box)

    def meets(self, x, y, z, up):
        for x0, x1, y0, y1, h, is_up in self.cells.get((int(x // self.CELL), int(y // self.CELL)), ()):
            if is_up == up and abs(h - z) < 0.03 and x0 <= x <= x1 and y0 <= y <= y1:
                return True
        return False

    def over(self, pts, n):
        """True if this upright face ends under an overhang, or at the edge of a ledge or coping."""
        top = max(p[2] for p in pts)
        edge = [p for p in pts if p[2] > top - 0.02]
        if top < 1.0 or len(edge) < 2:
            return False
        a, b = edge[0], edge[-1]
        for t in (0.5, 0.2, 0.8):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            if self.meets(x + n[0] * 0.04, y + n[1] * 0.04, top, False) or self.meets(x - n[0] * 0.04, y - n[1] * 0.04, top, True):
                return True
        return False


def hollows(mesh):
    """Per vertex, -1 (ridge) to 1 (groove), from how far its neighbours stand above its tangent plane."""
    cached = getattr(mesh, "_hollows", None)
    if cached is not None:
        return cached
    v = np.array(mesh.verts)
    faces = [mesh.faces[i] for i in mesh.smooth]
    a = np.array([f[k] for f in faces for k in range(len(f))])
    b = np.array([f[(k + 1) % len(f)] for f in faces for k in range(len(f))])
    tri = np.array([f[:3] for f in faces])
    fn = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]])
    normals = np.zeros_like(v)
    for k in range(3):
        np.add.at(normals, tri[:, k], fn)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)
    count = np.maximum(np.bincount(a, minlength=len(v)), 1)
    edge = v[b] - v[a]
    bend = np.bincount(a, (edge * normals[a]).sum(1) / np.maximum(np.linalg.norm(edge, axis=1), 1e-6), len(v)) / count
    for _ in range(3):  # spread over a few centimetres, past the noise of single triangles
        bend = 0.5 * bend + 0.5 * np.bincount(a, bend[b], len(v)) / count
    mesh._hollows = np.clip(bend * 5.0, -1.0, 1.0)
    return mesh._hollows


def corner_data(mesh, index, material, ledges, pillar=False):
    """(uv0, uv1) for one face: two lists with a pair per corner. Faces with their own uvs keep them."""
    face = mesh.faces[index]
    own = mesh.uvs.get(index)
    spec = SURFACES.get(material, {})
    none = [(NO_LEDGE, 0.0)] * len(face)
    if spec.get("sculpt") and index in mesh.smooth:
        h = hollows(mesh)
        return own or [(0.0, 0.0)] * len(face), [(float(h[i]), 0.0) for i in face]
    tiled = "tile" in spec
    if not tiled and not spec.get("stain") and not spec.get("blocks"):
        return own or [(0.0, 0.0)] * len(face), none
    pts = [mesh.verts[i] for i in face]
    n = _normal(pts)
    axis = max(range(3), key=lambda i: abs(n[i]))
    uv0 = own
    if uv0 is None:
        if tiled:
            sign = 1.0 if n[axis] >= 0 else -1.0
            u, v = ((1, 2), (0, 2), (0, 1))[axis]
            if axis == 1:
                sign = -sign
            uv0 = [(sign * p[u] / spec["tile"], p[v] / spec["tile"]) for p in pts]
        else:
            uv0 = [(0.0, 0.0)] * len(face)
    if axis == 2 or abs(n[2]) > 0.5 or index in mesh.smooth:
        return uv0, none
    if spec.get("inscribe"):
        zs = [p[2] for p in pts]
        return uv0, [(max(zs) - z, min(zs) - max(zs)) for z in zs]
    along, up = [p[1 - axis] for p in pts], [p[2] for p in pts]
    top = max(up)
    mono = 1.0 if pillar or (max(along) - min(along) < 0.95 and top - min(up) > 1.5) else 0.0
    if spec.get("stain") and (ledges.over(pts, n) or (spec.get("coping") and top > 2.0)):
        return uv0, [(top - z, mono) for z in up]
    return uv0, [(NO_LEDGE, mono)] * len(face)
