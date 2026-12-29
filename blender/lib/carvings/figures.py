"""Stone figures for the niches of the main tower, sculpted by blender/sculpt/figures.py.

add(mesh, name, place, h, mat, detail="near") puts one figure with its feet (or lotus seat) at z = 0, centred on
u = 0, its back on the niche wall v = 0; h is its full height in metres. WIDTH and DEPTH are each
figure's size at h = 1, so it covers u in [-WIDTH*h/2, WIDTH*h/2] and v in [0, DEPTH*h].
detail="far" gives a deity of under 900 triangles with the same outline and size, for high niches;
the guardians have no far version and are always drawn in full.
"""
from pathlib import Path

import numpy as np

_ASSETS = Path(__file__).resolve().parent.parent.parent / "assets"
# dvarapala_left/right: the guardians to the viewer's left and right of a window (about 3.9 m).
# deity_four_arm, deity_slim: standing figures for the smaller niches (about 2.4 m, any size).
# gate_guardian_left/right: the giants on the outer face of the Rajarajan gate (about 5 m).
# stucco_seated, stucco_standing: 440-triangle figures for the gate tiers.
# bracket_beast_a (lion head), bracket_beast_b (horse head): the rearing animals of the hall pillars, 1.0 m.
_ORDER = ("dvarapala_left", "dvarapala_right", "deity_four_arm", "deity_slim",
          "gate_guardian_left", "gate_guardian_right", "stucco_seated", "stucco_standing",
          "passage_south", "passage_west", "passage_north",
          "bracket_beast_a", "bracket_beast_b")

MESHES, FAR = {}, {}
for _file in ("figures.npz", "gate.npz", "passage.npz", "beast.npz"):
    if not (_ASSETS / _file).exists():
        continue
    with np.load(_ASSETS / _file) as _data:
        for _n in _ORDER:
            if f"{_n}_tris" in _data.files:
                MESHES[_n] = _data[f"{_n}_verts"].astype(float), _data[f"{_n}_tris"].tolist()
            if f"{_n}_far_tris" in _data.files:
                FAR[_n] = _data[f"{_n}_far_verts"].astype(float), _data[f"{_n}_far_tris"].tolist()
NAMES = tuple(n for n in _ORDER if n in MESHES)
WIDTH = {n: float(np.ptp(v[:, 0])) for n, (v, _) in MESHES.items()}
DEPTH = {n: float(v[:, 1].max()) for n, (v, _) in MESHES.items()}


def add(mesh, name, place, h, mat, detail="near"):
    if detail not in ("near", "far"):
        raise ValueError(f"detail must be 'near' or 'far', not {detail!r}")
    verts, tris = FAR.get(name, MESHES[name]) if detail == "far" else MESHES[name]
    pts = [place(u * h, v * h, z * h) for u, v, z in verts.tolist()]
    # the stored winding is outward in (u, v, z), which is left-handed in the world (u x z = v)
    mesh.indexed(pts, [f[::-1] for f in tris], mat, smooth=True)


_KARANA = {}


def karana(mesh, index, place, h, mat):
    """One of the 81 dance reliefs (index 0-80), a four-armed Shiva on a low plinth: an INTERPRETATION
    from published karana descriptions. It covers u in [-0.19h, 0.19h], v in [0, 0.075h], z in [0, h]."""
    if not _KARANA:
        with np.load(_ASSETS / "karana.npz") as data:
            for i in range(81):
                _KARANA[i] = data[f"v{i:02d}"].astype(float).tolist(), data[f"f{i:02d}"].tolist()
    verts, tris = _KARANA[index % 81]
    mesh.indexed([place(u * h, v * h, z * h) for u, v, z in verts], [f[::-1] for f in tris], mat, smooth=True)
