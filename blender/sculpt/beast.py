"""The rearing lion-horse animals of the big hall's pillar brackets. Bakes blender/assets/beast.npz:
  Blender -b --factory-startup --python-exit-code 1 --python blender/sculpt/beast.py

Frame: x across, y out from the pillar, z up; about 1.0 tall, 0.95 deep, 0.34 wide. After the look-only
photos reference/downloads/step4/halls/aisle-140.jpg and bay-141.jpg.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figures as fg
from figures import V

OUT = Path(__file__).resolve().parent.parent / "assets" / "beast.npz"
TRIS = 1650


def beast(horse):
    fg.PIECES.clear()
    f = fg.Field((-0.24, -0.04, -0.06), (0.24, 1.08, 1.16), 0.009)
    P = lambda y, z, x=0.0: V(x, y, z)
    # flat foot stone and the curled scroll the animal springs from
    f.slab([(-0.17, -0.04), (0.17, -0.04), (0.17, 0.035), (-0.17, 0.035)], 0.0, 0.55, k=0.005, round_=0.008)
    f.chain([P(0.04, 0.0), P(0.05, 0.42), P(0.08, 0.72), P(0.18, 0.92), P(0.07, 0.98)],
            [0.10, 0.075, 0.055, 0.05, 0.035], k=0.04)
    # rump, back and deep chest, rearing
    f.ellipsoid((0, 0.27, 0.27), (0.14, 0.17, 0.17), k=0.05)
    f.capsule(P(0.28, 0.30), P(0.47, 0.54), 0.11, 0.125, k=0.06)
    f.ellipsoid((0, 0.50, 0.55), (0.14, 0.14, 0.16), k=0.05)
    # arched neck
    f.chain([P(0.47, 0.60), P(0.45, 0.76), P(0.51, 0.89), P(0.63, 0.93)], [0.115, 0.09, 0.08, 0.085], k=0.05)
    if horse:                                       # long face bowed down, open mouth
        f.capsule(P(0.64, 0.93), P(0.84, 0.82), 0.095, 0.055, k=0.04)
        f.ellipsoid((0, 0.86, 0.805), (0.06, 0.065, 0.052), k=0.02)
        f.capsule(P(0.66, 0.84), P(0.80, 0.71), 0.05, 0.028, k=0.015)
        ears, eye = ((0.60, 1.00), (0.575, 1.13)), (0.70, 0.945)
    else:                                           # broad lion head, muzzle and dropped jaw
        f.ellipsoid((0, 0.68, 0.91), (0.13, 0.125, 0.125), k=0.04)
        f.ellipsoid((0, 0.81, 0.90), (0.085, 0.085, 0.062), k=0.03)
        f.ellipsoid((0, 0.885, 0.93), (0.045, 0.035, 0.032), k=0.02)
        f.capsule(P(0.68, 0.82), P(0.83, 0.765), 0.055, 0.035, k=0.015)
        ears, eye = ((0.60, 1.00), (0.55, 1.09)), (0.77, 0.965)
    for x in (-1, 1):
        f.capsule(P(*ears[0], x * 0.075), P(*ears[1], x * 0.105), 0.035, 0.008, k=0.015)
        f.ellipsoid((x * (0.065 if horse else 0.085), eye[0], eye[1]), (0.035, 0.038, 0.032), k=0.01)        # bulging eye
        f.capsule(P(eye[0] - 0.05, eye[1] + 0.035, x * 0.07), P(eye[0] + 0.05, eye[1] + 0.015, x * 0.05),
                  0.022, 0.016, k=0.015)                                                                     # brow
    # mane: overlapping locks down the back of the neck
    for i, (y, z) in enumerate(((0.57, 1.00), (0.48, 0.955), (0.40, 0.87), (0.36, 0.76), (0.355, 0.64), (0.34, 0.52))):
        f.ellipsoid((0, y, z), (0.095 if not horse or i > 2 else 0.05, 0.06, 0.05), k=0.012,
                    axes=((1, 0, 0), (0, 0.8, 0.6), (0, -0.6, 0.8)))
    if not horse:                                   # the lion's ruff round the face
        for a in np.linspace(0.25, 2 * np.pi - 0.25, 11):
            f.ellipsoid((np.sin(a) * 0.12, 0.625, 0.90 + np.cos(a) * 0.12), (0.038, 0.05, 0.038), k=0.008)
    for x, lift in ((-1, 0.0), (1, -0.10)):
        # hind leg crouched on the foot stone, fore leg pawing the air
        f.limb([P(0.27, 0.30, x * 0.10), P(0.47, 0.22, x * 0.12), P(0.34, 0.09, x * 0.11)],
               [(0.085, 0.045, 1.1), (0.045, 0.032, 1.0)])
        f.capsule(P(0.34, 0.09, x * 0.11), P(0.50, 0.055, x * 0.11), 0.032, 0.042, k=0.02)
        f.limb([P(0.52, 0.56, x * 0.10), P(0.73, 0.50 + lift, x * 0.12), P(0.85, 0.66 + lift, x * 0.11)],
               [(0.062, 0.040, 1.1), (0.038, 0.028, 1.05)])
        f.capsule(P(0.85, 0.66 + lift, x * 0.11), P(0.93, 0.61 + lift, x * 0.11), 0.028, 0.042, k=0.02)
    f.chain([P(0.22, 0.24), P(0.14, 0.42), P(0.17, 0.60), P(0.27, 0.66), P(0.29, 0.58)],          # tail curling up
            [0.035, 0.03, 0.028, 0.035, 0.022], k=0.02)
    # girth bands, as shallow grooves
    for y, z in ((0.38, 0.43), (0.41, 0.47)):
        for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
            u = V(np.cos(a), -np.sin(a) * 0.77, np.sin(a) * 0.64)
            d = f.reach(P(y, z), u, 0.25)
            if d:
                f.ellipsoid(P(y, z) + u * d, (0.012, 0.012, 0.012), k=0.004, cut=True)
    extra_x = [(x * (0.075 if horse else 0.095), eye[0] + 0.022, eye[1]) for x in (-1, 1)]
    v, t = f.mesh(TRIS - 2 * 24 - (0 if horse else 4 * 10), flat_back=0.0)
    for c in extra_x:
        fg.bead(V(*c), 0.018, 6)
    if not horse:
        for x in (-1, 1):
            for y, z, s in ((0.86, 0.868, -1), (0.82, 0.80, 1)):
                fg.lathe((x * 0.032, y, z), (0, 0.15, s), (0, 1, 0), [(0, 0.012), (0.035, 0.001)], 4)      # fangs
    vs, ts, n = [v], [t], len(v)
    for pv, pf, _ in fg.PIECES:
        vs.append(pv)
        ts.append(pf + n)
        n += len(pv)
    v, t = np.vstack(vs), np.vstack(ts)
    v[:, 1] = np.maximum(v[:, 1], 0.0)
    lo, hi = v.min(0), v.max(0)
    v = (v - V((lo[0] + hi[0]) / 2, 0, lo[2])) / (hi[2] - lo[2])
    print(f"{'b' if horse else 'a'}: {len(t)} triangles, at h=1 w {np.ptp(v[:, 0]):.3f} d {v[:, 1].max():.3f}")
    return {"verts": v.astype(np.float32), "tris": t.astype(np.int32)}


data = {}
for name, horse in (("bracket_beast_a", False), ("bracket_beast_b", True)):
    data.update({f"{name}_{k}": a for k, a in beast(horse).items()})
np.savez_compressed(OUT, **data)
