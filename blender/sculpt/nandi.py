"""Sculpts the monolithic Nandi and bakes it to blender/assets/nandi.npz. Run:
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python blender/sculpt/nandi.py
  (add `-- --draft` for a coarse, quick bake while shaping)

Frame: x = metres back from the nose tip (the bull faces -X), y = lateral (+y is the bull's right),
z = height above its slab. The body is a smooth union of lofts, ellipsoids and capsules held as a
signed distance field, meshed with surface nets and decimated. Ropes, bells, lids, teeth and straps
are separate small closed meshes laid onto the sampled surface.
"""
import sys
import time
from pathlib import Path

import bpy
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "assets" / "nandi.npz"
DRAFT = "--draft" in sys.argv
H = 0.028 if DRAFT else 0.0125
TOTAL_TRIS = 94200
MUZZLE_TRIS = 11000     # body triangles kept for the nose and mouth
LENGTH, WIDTH, HEIGHT = 5.94, 2.59, 3.66

LO = np.array([-0.15, -1.45, -0.1])
HI = np.array([6.1, 1.45, 3.85])
AXES = [np.arange(LO[a], HI[a] + H, H, dtype=np.float32) for a in range(3)]
FIELD = np.full([len(a) for a in AXES], 1.0, np.float32)


# ---------------------------------------------------------------- distance field

def V(*p):
    return np.array(p, dtype=np.float64)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def pchip(xs, ys, x):
    """Monotone cubic through the stations: smooth, with no overshoot."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(ys)
    for i in range(1, len(ys) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    m[0], m[-1] = d[0], d[-1]
    x = np.clip(x, xs[0], xs[-1])
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1)
    t = (x - xs[i]) / h[i]
    return ((2 * t**3 - 3 * t**2 + 1) * ys[i] + (t**3 - 2 * t**2 + t) * h[i] * m[i]
            + (-2 * t**3 + 3 * t**2) * ys[i + 1] + (t**3 - t**2) * h[i] * m[i + 1])


def region(lo, hi, margin):
    sl = []
    for a in range(3):
        i0 = max(int((lo[a] - margin - LO[a]) / H), 0)
        i1 = min(int((hi[a] + margin - LO[a]) / H) + 2, len(AXES[a]))
        sl.append(slice(i0, max(i0, i1)))
    x, y, z = (AXES[a][sl[a]] for a in range(3))
    return tuple(sl), x[:, None, None], y[None, :, None], z[None, None, :]


def merge(sl, d, k, cut=False):
    cur = FIELD[sl]
    if cut:
        d = -d
    h = np.maximum(k - np.abs(cur - d), 0) / max(k, 1e-6)
    if cut:
        FIELD[sl] = np.maximum(cur, d) + h * h * k * 0.25
    else:
        FIELD[sl] = np.minimum(cur, d) - h * h * k * 0.25


def ellipsoid(c, r, k=0.1, axes=None, cut=False):
    """axes: rows are the ellipsoid's own x, y, z directions."""
    c, r = V(*c), V(*r)
    R = np.eye(3) if axes is None else np.array([unit(a) for a in axes])
    ext = np.sqrt((R.T**2) @ (r**2))
    sl, x, y, z = region(c - ext, c + ext, k + 0.08)
    dx, dy, dz = x - c[0], y - c[1], z - c[2]
    q = [(R[i, 0] * dx + R[i, 1] * dy + R[i, 2] * dz).astype(np.float32) for i in range(3)]
    k0 = np.sqrt(sum((q[i] / r[i])**2 for i in range(3)))
    k1 = np.sqrt(sum((q[i] / r[i]**2)**2 for i in range(3)))
    merge(sl, k0 * (k0 - 1) / (k1 + 1e-9), k, cut)


def capsule(a, b, ra, rb, k=0.1, cut=False):
    a, b = V(*a), V(*b)
    rm = max(ra, rb)
    sl, x, y, z = region(np.minimum(a, b) - rm, np.maximum(a, b) + rm, k + 0.08)
    e = b - a
    px, py, pz = x - a[0], y - a[1], z - a[2]
    t = np.clip((px * e[0] + py * e[1] + pz * e[2]) / (e @ e + 1e-12), 0, 1)
    d = np.sqrt((px - t * e[0])**2 + (py - t * e[1])**2 + (pz - t * e[2])**2) - (ra + (rb - ra) * t)
    merge(sl, d.astype(np.float32), k, cut)


def plane(c, n, size, k=0.08):
    """Shaves what lies beyond the plane through c (normal n), within `size` of c: a flat facet."""
    c, n = V(*c), unit(n)
    sl, x, y, z = region(c - size, c + size, k + 0.08)
    d = ((x - c[0]) * n[0] + (y - c[1]) * n[1] + (z - c[2]) * n[2]).astype(np.float32)
    r = np.sqrt((x - c[0])**2 + (y - c[1])**2 + (z - c[2])**2)
    merge(sl, np.maximum(-d, (r - size).astype(np.float32)), k, cut=True)


def chain(pts, radii, k=0.1, cut=False):
    for i in range(len(pts) - 1):
        capsule(pts[i], pts[i + 1], radii[i], radii[i + 1], k if i == 0 or cut else min(k, 0.05), cut)


def loft(axis, stations, k=0.1, power=2.3):
    """stations: (t, low, high, halfwidth) rows along `axis` (0 = x: low/high are z bottom/top;
    2 = z: low/high are front/back x). Cross-sections are superellipses."""
    t_, lo_, hi_, w_ = np.array(stations, float).T
    other = 2 if axis == 0 else 0
    lo, hi = V(0, 0, 0), V(0, 0, 0)
    lo[axis], hi[axis] = t_[0], t_[-1]
    lo[other], hi[other] = lo_.min(), hi_.max()
    lo[1], hi[1] = -w_.max(), w_.max()
    sl, x, y, z = region(lo, hi, k + 0.08)
    xyz = [x, y, z]
    t, u = xyz[axis], xyz[other]
    low, high, w = (pchip(t_, v, t).astype(np.float32) for v in (lo_, hi_, w_))
    mid, half = (low + high) / 2, np.maximum((high - low) / 2, 0.01)
    w = np.maximum(w, 0.01)
    r = (np.abs(y / w)**power + np.abs((u - mid) / half)**power)**(1 / power)
    d = (r - 1) * np.minimum(w, half)
    d = np.maximum(d, np.maximum(t_[0] - t, t - t_[-1]))
    merge(sl, d.astype(np.float32), k)


def sample(p):
    """Trilinear value of the field at points (..., 3)."""
    q = (np.asarray(p, float) - LO) / H
    n = np.array(FIELD.shape)
    q = np.clip(q, 0, n - 1.001)
    i = q.astype(int)
    f = q - i
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = ((f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1])
                     * (f[..., 2] if dz else 1 - f[..., 2]))
                out = out + w * FIELD[i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz]
    return out


def normal(p):
    e = H * 1.5
    g = np.stack([sample(p + d) - sample(p - d) for d in np.eye(3) * e], -1)
    return unit(g)


def cast(origin, direction, far=3.5):
    """First point where a ray that starts inside the bull leaves it (None if it never does)."""
    o, d = V(*origin), unit(direction)
    t = np.arange(0, far, H * 0.7)
    v = sample(o + t[:, None] * d)
    inside = np.nonzero(v < 0)[0]
    if not len(inside):
        return None
    out = np.nonzero((v > 0) & (np.arange(len(t)) > inside[0]))[0]
    if not len(out):
        return None
    a, b = t[out[0] - 1], t[out[0]]
    for _ in range(12):
        m = (a + b) / 2
        a, b = (m, b) if sample(o + m * d) < 0 else (a, m)
    return o + a * d


def side(s, z, sgn, y0=0.0):
    """The surface point seen from the side at (s, z)."""
    return cast((s, y0 * sgn, z), (0, sgn, 0))


def resample(pts, step, closed=False):
    """Catmull-Rom through the points, then evenly spaced."""
    p = np.array(pts, float)
    ext = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    fine = []
    for i in range(1, len(ext) - 2):
        a, b, c, d = ext[i - 1:i + 3]
        for t in np.linspace(0, 1, 20, endpoint=False):
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    fine.append(fine[0] if closed else p[-1])
    fine = np.array(fine)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    n = max(int(round(s[-1] / step)), 2)
    at = np.linspace(0, s[-1], n + 1)
    return np.stack([np.interp(at, s, fine[:, i]) for i in range(3)], 1)


def snap(pts, lift=0.0):
    p = np.array(pts, float)
    for _ in range(6):
        p -= normal(p) * sample(p)[:, None] * 0.8
    return p + normal(p) * lift


# ---------------------------------------------------------------- separate detail meshes

PIECES = []


def piece(verts, faces):
    """Stores a closed mesh, turned outward."""
    v = np.array(verts, float)
    f = np.array(faces, int)
    a, b, c = v[f[:, 0]] - v[0], v[f[:, 1]] - v[0], v[f[:, 2]] - v[0]
    if np.einsum("ij,ij->i", a, np.cross(b, c)).sum() < 0:
        f = f[:, ::-1]
    PIECES.append((v, f))


def rings_mesh(rings):
    """Closed surface through equal-length rings, capped with a fan at each end."""
    n, m = len(rings), len(rings[0])
    verts = [p for r in rings for p in r] + [np.mean(rings[0], 0), np.mean(rings[-1], 0)]
    faces = []
    for i in range(n - 1):
        for j in range(m):
            a, b = i * m + j, i * m + (j + 1) % m
            faces += [(a, b, b + m), (a, b + m, a + m)]
    for j in range(m):
        faces.append((n * m, (j + 1) % m, j))
        faces.append((n * m + 1, (n - 1) * m + j, (n - 1) * m + (j + 1) % m))
    piece(verts, faces)


def tube(path, radius, sides=5, flat=1.0, rope=0.0, pitch=0.3, taper=0.0, closed=False):
    """A cord along a path. flat < 1 presses it into low relief; rope twists ridges into it;
    taper is the length over which the ends thin out."""
    p = np.array(path, float)
    if closed:
        p = p[:-1]

    def around(a, w):
        pad = np.concatenate([a[-w:], a, a[:w]]) if closed else np.concatenate([[a[0]] * w, a, [a[-1]] * w])
        return np.stack([np.convolve(pad[:, i], np.ones(2 * w + 1) / (2 * w + 1), "valid") for i in range(3)], 1)

    tang = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0))
    nrm = unit(around(normal(p), 2))
    nrm = unit(nrm - tang * np.sum(nrm * tang, 1)[:, None])
    bin_ = np.cross(tang, nrm)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    total = s[-1] + (np.linalg.norm(p[0] - p[-1]) if closed else 0)
    if closed:
        pitch = total / max(round(total / pitch), 1)
    r = np.broadcast_to(np.asarray(radius, float), s.shape).copy()
    if taper:
        r *= np.clip(np.minimum(s, s[-1] - s) / taper, 0.25, 1) ** 0.5
    th = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings = []
    for i in range(len(p)):
        k = 1 + rope * np.cos(2 * (th - np.pi * s[i] / pitch))
        rings.append(p[i] + r[i] * k[:, None] * (np.cos(th)[:, None] * nrm[i] * flat + np.sin(th)[:, None] * bin_[i]))
    if not closed:
        return rings_mesh(rings)
    n, m = len(rings), sides
    faces = []
    for i in range(n):
        for j in range(m):
            a, b = i * m + j, i * m + (j + 1) % m
            c, d = ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m
            faces += [(a, b, d), (a, d, c)]
    piece([q for ring_ in rings for q in ring_], faces)


def lathe(centre, up, out, profile, sides=9, depth=1.0):
    """profile: (height along up, radius); depth squashes it toward the surface."""
    up = unit(up)
    out = unit(out - up * (out @ up))
    across = np.cross(up, out)
    th = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings_mesh([centre + up * h + r * (np.cos(th)[:, None] * across + np.sin(th)[:, None] * out * depth) for h, r in profile])


def bead(c, r, sides=9):
    lathe(V(*c), V(0, 0, 1), V(0, 1, 0), [(r * np.sin(a), r * np.cos(a)) for a in np.radians([-72, -45, -15, 15, 45, 72])], sides)


def bell(p, size):
    """A bell in high relief, hanging from the surface point p."""
    n = normal(p)
    up = unit(V(0, 0, 1) - n * n[2])
    c = p + n * size * 0.17
    lathe(c, up, n, [(-size * 0.55, size * 0.37), (-size * 0.45, size * 0.39), (-size * 0.36, size * 0.30),
                     (size * 0.08, size * 0.25), (size * 0.25, size * 0.17), (size * 0.30, size * 0.07),
                     (size * 0.50, size * 0.08)], sides=7, depth=0.85)
    lathe(c - up * size * 0.62, up, n, [(-size * 0.07, size * 0.04), (0, size * 0.09), (size * 0.09, size * 0.06)], sides=5)


def along(path, spacing, start=0.5):
    """Points every `spacing` metres along a path."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    at = np.arange(spacing * start, s[-1], spacing)
    return np.stack([np.interp(at, s, path[:, i]) for i in range(3)], 1)


# ---------------------------------------------------------------- the body

def mirrored(fn):
    for sgn in (1, -1):
        fn(sgn, lambda s, y, z: (s, y * sgn, z))


def hoof(at, ahead):
    """A cloven hoof. ahead is the toe direction in plan: -1 or 1 along x, or an (x, y) pair."""
    d = unit(V(ahead, 0, 0) if np.ndim(ahead) == 0 else V(ahead[0], ahead[1], 0))
    c = V(at[0], at[1], 0)
    axes = (d, np.cross(V(0, 0, 1), d), V(0, 0, 1))
    ellipsoid(c + V(0, 0, 0.15), (0.23, 0.17, 0.17), k=0.03, axes=axes)
    ellipsoid(c + d * 0.10 + V(0, 0, 0.09), (0.22, 0.19, 0.11), k=0.04, axes=axes)
    capsule(c + d * 0.19 + V(0, 0, 0.27), c + d * 0.34 + V(0, 0, 0.02), 0.022, 0.022, k=0.02, cut=True)


KNEE_L, FETLOCK_L = (0.53, -0.65, 0.70), (0.40, -0.23, 0.21)


def body():
    # Barrel and hindquarters: low long back, rounded rump.
    loft(0, [(0.95, 0.55, 1.45, 0.45), (1.3, 0.15, 2.05, 0.82), (1.9, 0.05, 2.38, 0.98), (2.6, 0.03, 2.27, 1.05),
             (3.3, 0.02, 2.14, 1.09), (4.0, 0.02, 2.13, 1.14), (4.6, 0.02, 2.17, 1.15), (5.1, 0.04, 2.08, 1.07),
             (5.5, 0.12, 1.88, 0.90), (5.75, 0.35, 1.62, 0.66), (5.9, 0.65, 1.32, 0.35), (5.93, 0.85, 1.1, 0.15)],
         k=0.1, power=2.35)
    # Neck and chest: very upright, massive. Stations are (height, front, back, halfwidth).
    loft(2, [(0.12, 0.85, 1.9, 0.55), (0.35, 0.56, 2.20, 0.79), (0.7, 0.39, 2.50, 0.94), (1.1, 0.35, 2.72, 0.99),
             (1.5, 0.40, 2.88, 0.97), (1.9, 0.52, 2.76, 0.88), (2.2, 0.66, 2.62, 0.79), (2.5, 0.84, 2.48, 0.70),
             (2.8, 1.05, 2.36, 0.61), (3.05, 1.25, 2.22, 0.50), (3.3, 1.50, 2.00, 0.34)], k=0.2, power=2.3)
    # Hump: a round knob close behind the neck, its rear curling under.
    ellipsoid((3.08, 0, 2.22), (0.56, 0.45, 0.48), k=0.22)
    ellipsoid((3.12, 0, 2.60), (0.43, 0.34, 0.40), k=0.13)
    ellipsoid((3.39, 0, 2.62), (0.23, 0.27, 0.24), k=0.06)

    def legs(sgn, P):
        # shoulder and haunch masses
        ellipsoid(P(1.75, 0.66, 1.18), (0.66, 0.40, 0.80), k=0.16)
        ellipsoid(P(4.85, 0.66, 1.08), (0.85, 0.50, 0.88), k=0.22)
        # hind leg folded along the flank: stifle, shank, pastern, hoof
        chain([P(4.55, 0.95, 0.95), P(4.25, 1.06, 0.38)], [0.36, 0.23], k=0.14)
        chain([P(5.42, 0.90, 0.38), P(4.55, 1.10, 0.24), P(3.85, 1.12, 0.19)], [0.27, 0.20, 0.15], k=0.16)
        hoof((3.66, 1.12 * sgn), -1)

    mirrored(legs)
    # Right foreleg (+y) lies flat: forearm to a forward knee, cannon folded back beneath.
    chain([(1.60, 0.76, 0.86), (0.62, 0.80, 0.34)], [0.36, 0.22], k=0.16)
    ellipsoid((0.52, 0.80, 0.28), (0.30, 0.22, 0.24), k=0.14)
    plane((0.48, 0.86, 0.52), (-0.45, 0.1, 1), 0.27, k=0.08)
    chain([(0.55, 0.96, 0.17), (1.30, 1.09, 0.16)], [0.16, 0.125], k=0.07)
    hoof((1.52, 1.09), 1)
    # Left foreleg (-y) is folded at rest, an inverted V hugging the chest: the upper part climbs from
    # the low elbow to the knee, the shin turns back down and in, the hoof lies under the chest.
    ellipsoid((1.12, 0, 0.26), (0.62, 0.78, 0.40), k=0.16)               # chest carried down to the slab
    chain([(1.55, -0.99, 0.17), (1.08, -0.86, 0.44), (0.60, -0.69, 0.70)], [0.235, 0.225, 0.20], k=0.17)
    ellipsoid((0.58, -0.66, 0.70), (0.23, 0.22, 0.22), k=0.08)
    chain([KNEE_L, (0.42, -0.44, 0.45), FETLOCK_L], [0.18, 0.135, 0.11], k=0.04)
    hoof((0.42, -0.14), (-0.12, 1.0))

    # Dewlap: hanging folds from the throat down between the knees.
    chain([(0.95, 0, 2.20), (0.72, 0, 1.85), (0.52, 0, 1.45), (0.47, 0, 1.0), (0.62, 0, 0.5)],
          [0.07, 0.10, 0.13, 0.14, 0.12], k=0.22)
    for y in (-0.13, 0.13):
        chain([(0.82, y * 0.5, 2.10), (0.56, y, 1.65), (0.40, y * 1.3, 1.1), (0.45, y, 0.65)],
              [0.035, 0.055, 0.055, 0.035], k=0.07)


def head():
    # Long, heavy, smooth head with broad flat cheeks: (x, chin, crown, halfwidth).
    loft(0, [(0.16, 2.70, 3.10, 0.20), (0.34, 2.50, 3.26, 0.35), (0.60, 2.36, 3.36, 0.40), (0.85, 2.28, 3.45, 0.44),
             (1.05, 2.25, 3.52, 0.50), (1.28, 2.24, 3.63, 0.55), (1.55, 2.32, 3.68, 0.57), (1.85, 2.45, 3.65, 0.52),
             (2.10, 2.65, 3.52, 0.41), (2.32, 2.90, 3.28, 0.18)], k=0.10, power=2.7)
    ellipsoid((0.49, 0, 2.89), (0.49, 0.43, 0.395), k=0.06)           # the great front bulb of the muzzle
    ellipsoid((0.72, 0, 2.43), (0.54, 0.39, 0.25), k=0.075)           # full lower lip and chin

    def parts(sgn, P):
        # the lobe beside the bulb: a full teardrop, wide at the nostril, running back and down to the mouth corner
        ellipsoid(P(0.40, 0.235, 2.95), (0.31, 0.29, 0.30), k=0.09)
        teardrop = [P(0.40, 0.235, 2.93), P(0.54, 0.31, 2.80), P(0.65, 0.36, 2.69), P(0.73, 0.385, 2.61)]
        for i, (ra, rb) in enumerate(((0.265, 0.185), (0.185, 0.11), (0.11, 0.035))):
            capsule(teardrop[i], teardrop[i + 1], ra, rb, k=0.05)
        ellipsoid(P(1.42, 0.27, 2.66), (0.66, 0.29, 0.37), k=0.16)   # heavy jaw

    mirrored(parts)


def ears_and_horns():
    def ear(sgn, P):
        base, tip = V(*P(1.82, 0.46, 3.16)), V(*P(2.42, 1.05, 3.08))
        u = unit(tip - base)
        face = unit(V(-0.45, 0.75 * sgn, -0.45))       # the hollow looks out, forward and down
        face = unit(face - u * (face @ u))
        v = np.cross(face, u)
        v = v if v[2] > 0 else -v
        capsule(base - u * 0.12, base + u * 0.18, 0.16, 0.13, k=0.05)
        for f, w, th, off in ((0.22, 0.16, 0.11, 0), (0.40, 0.25, 0.10, 0), (0.56, 0.25, 0.09, 0),
                              (0.70, 0.18, 0.075, 0.01), (0.83, 0.10, 0.06, 0.025)):
            ellipsoid(base + (tip - base) * f + v * off, (0.19, th, w), k=0.07, axes=(u, face, v))
        capsule(base + (tip - base) * 0.8, tip + v * 0.05, 0.065, 0.02, k=0.04)
        ellipsoid(base + (tip - base) * 0.55 + face * 0.125, (0.31, 0.095, 0.15), k=0.03, axes=(u, face, v), cut=True)
        # short blunt horns, low at the back of the skull and no higher than the crown
        chain([P(1.84, 0.27, 3.40), P(2.06, 0.40, 3.57)], [0.17, 0.085], k=0.04)

    mirrored(ear)


EYE = (1.17, 3.22)
MOUTH = None
TOOTH_SET = 0.010      # how far the tooth faces sit inside the surface of the lips


def soft(path, radii, k, cut=False):
    """A ridge or groove along a path, tapered at both ends."""
    f = np.linspace(0, 1, len(path))
    chain([tuple(q) for q in path], list(np.interp(f, np.linspace(0, 1, len(radii)), radii)), k=k, cut=cut)


def carve():
    """Features worked into the surface after the masses are in place."""
    lines = []

    def face(sgn, P):
        def on(targets, step=0.02):
            """A smooth line on the surface toward the targets, seen from the heart of the muzzle."""
            c = V(0.55, 0.10 * sgn, 2.84)
            aim = resample([(x, y * sgn, z) for x, y, z in targets], step)
            return smoothed(np.array([cast(c, q - c) for q in aim]), 8)

        # nostril: a slanting comma cut into the stone, its round end low and back, its tail running forward
        swell = on(((0.38, 0.45, 3.07), (0.30, 0.40, 3.17), (0.22, 0.32, 3.20)))
        soft(snap(swell, -0.056), [0.030, 0.056, 0.028], 0.10)          # a low swelling above and behind
        # one line per side: the comma of the nostril, rounding over into the groove that bulges forward
        # and turns back at the lip
        line = on(((0.34, 0.46, 3.01), (0.27, 0.43, 3.08), (0.20, 0.37, 3.125), (0.13, 0.31, 3.12),
                   (0.08, 0.29, 3.065), (0.055, 0.285, 2.98), (0.055, 0.275, 2.87), (0.085, 0.275, 2.775),
                   (0.14, 0.295, 2.70), (0.21, 0.32, 2.655)))
        lines.append((smoothed(line, 25), [0.042, 0.031, 0.025, 0.025, 0.025, 0.025, 0.024], 0.016))

        # eye: a large round ball under soft lids, and one fine brow ridge
        cs, cz = EYE
        c = side(cs, cz, sgn)
        n = normal(c)
        lon = unit(np.cross(V(0, 0, 1), n))
        lon = lon if lon[0] > 0 else -lon
        up = unit(np.cross(n, lon))
        up = up if up[2] > 0 else -up

    mirrored(face)

    def shoulder(sgn, P):
        pts = [side(s, z, sgn) for s, z in ((1.25, 1.14), (1.75, 1.26), (2.18, 1.03), (2.22, 0.70), (1.95, 0.42))]
        soft(snap(resample(pts, 0.05)), [0.006, 0.022, 0.006], 0.08, cut=True)

    mirrored(shoulder)
    global MOUTH
    path = smoothed(mouth_path(), 6)
    normals = smoothed(unit(smoothed(normal(path), 6)), 6)
    tang = unit(np.gradient(path, axis=0))
    up = unit(np.cross(normals, tang))
    up *= np.where(up[:, 2:] > 0, 1, -1)
    rim = smoothed(snap((path - up * 0.050)[path[:, 0] < 0.705], -0.010), 10)
    edge = smoothed(snap((path + up * 0.041)[path[:, 0] < 0.705], -0.007), 10)
    MOUTH = (path, normals, up, rim, edge)
    soft(path, [0.012, 0.032, 0.037, 0.032, 0.012], 0.012, cut=True)
    for line, radii, k in lines:
        soft(line, radii, k, cut=True)


def smoothed(p, times):
    """Irons the ripples out of a line, keeping its two ends."""
    p = np.array(p, float)
    for _ in range(times):
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    return p


def mouth_path():
    """Short and calm: the corner is the lowest point, the line arching gently up to the front teeth."""
    half = ((0.73, 2.555), (0.62, 2.575), (0.50, 2.615), (0.38, 2.648))

    def quarter(sgn):
        return [side(s, z, sgn) for s, z in half] + [cast((0.6, 0.14 * sgn, 2.662), (-1, 0.75 * sgn, 0))]

    front = [cast((0.7, y, 2.668), (-1, 0, 0)) for y in (0.17, 0.0, -0.17)]
    return snap(resample(quarter(1) + front + quarter(-1)[::-1], 0.04))


# ---------------------------------------------------------------- carved ornament

def surface_line(pts, sgn, radius, step=0.055, lift=0.0, y0=0.0, flat=0.33, **kw):
    """Low relief on a flank or face, drawn in side view as (x, z) points."""
    p = [q for q in (side(s, z, sgn, y0) for s, z in pts) if q is not None]
    path = snap(resample(p, step), lift)
    if np.ndim(radius):
        radius = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(radius)), radius)
    tube(path, radius, flat=flat, **kw)
    return path


def teeth():
    """Even, square, flat blocks in one arc under the upper lip, and the thin rim of the lower lip."""
    path, normals, up, rim, edge = MOUTH
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    at = lambda arr, t: np.array([np.interp(t, s, arr[:, j]) for j in range(3)])
    front = np.nonzero(path[:, 0] < 0.40)[0]
    a0, a1 = s[front[0]], s[front[-1]]
    count = int(round((a1 - a0) / 0.082))
    width = (a1 - a0) / count
    ring_ = [(-TOOTH_SET, -0.030), (-TOOTH_SET, 0.030), (-TOOTH_SET - 0.008, 0.038), (-0.065, 0.038),
             (-0.065, -0.038), (-TOOTH_SET - 0.008, -0.038)]
    for i in range(count):
        rings = []
        for f in (0.045, 0.5, 0.955):
            t = a0 + width * (i + f)
            q, n = at(path, t), unit(at(normals, t) * (1, 1, 0))       # upright faces
            u = V(0, 0, 1)
            rings.append([q + n * d + u * h for d, h in ring_])
        rings_mesh(rings)
    tube(rim, np.interp(np.linspace(0, 1, len(rim)), [0, 0.2, 0.8, 1], [0.006, 0.023, 0.023, 0.008]), sides=10)
    tube(edge, np.interp(np.linspace(0, 1, len(edge)), [0, 0.2, 0.8, 1], [0.005, 0.014, 0.014, 0.005]), sides=10)


def face_details():
    def eye(sgn):
        c = side(*EYE, sgn)
        n = normal(c)
        lon = unit(np.cross(V(0, 0, 1), n))
        lon = lon if lon[0] > 0 else -lon
        up = unit(np.cross(n, lon))
        up = up if up[2] > 0 else -up
        lathe(c - n * 0.03, n, up, [(0.0, 0.17), (0.04, 0.155), (0.07, 0.12), (0.088, 0.07), (0.096, 0.02)],
              sides=18, depth=0.68)

        def lid(b, lift):
            xs = np.linspace(-0.24, 0.24, 17)
            return snap(np.array([c + lon * x + up * (b * np.clip(1 - (x / 0.24)**2, 0, 1)**0.65 + 0.035 * x / 0.24)
                                  for x in xs]), lift)

        tube(lid(0.135, 0.022), 0.043, sides=8, flat=0.8, taper=0.14)
        tube(lid(-0.112, 0.014), 0.032, sides=8, flat=0.8, taper=0.14)
        brow = [side(s, z, sgn) for s, z in ((0.84, 3.19), (0.96, 3.36), (1.17, 3.45), (1.42, 3.43), (1.58, 3.33))]
        tube(snap(resample(brow, 0.035)), 0.034, sides=7, flat=0.55, taper=0.22)

    def one(sgn, P):
        eye(sgn)
        # plaited headband running from behind the ear over the forehead
        band = dict(rope=0.18, pitch=0.11, sides=7, step=0.028)
        surface_line([(1.76, 3.00), (1.68, 3.18), (1.60, 3.36), (1.55, 3.50)], sgn, 0.05, **band)
        top = [cast((1.55, 0, 3.15), (0, y * sgn, 1)) for y in (0.62, 0.32, 0.0)]
        tube(snap(resample(top, 0.028)), 0.05, flat=0.33, rope=0.18, pitch=0.11, sides=7)
        # ornament hanging behind the jaw
        surface_line([(1.82, 2.96), (1.90, 2.80), (1.87, 2.62), (1.76, 2.47)], sgn, [0.04, 0.085, 0.06, 0.012], flat=0.4)

    mirrored(one)
    # low beaded crest down the middle of the forehead
    for x in np.arange(1.02, 1.56, 0.082):
        q = cast((x, 0, 3.1), (0, 0, 1))
        bead(q - V(0, 0, 0.016), 0.038)


def ring(z_at, x_mid, lift, step=0.03):
    """A closed loop where the tilted plane z = z_at(x) meets the neck."""
    c = V(x_mid, 0, z_at(x_mid))
    slope = z_at(x_mid + 0.5) - z_at(x_mid - 0.5)
    pts = []
    for th in np.linspace(0, 2 * np.pi, 72, endpoint=False):
        p = cast(c, (np.cos(th), np.sin(th), slope * np.cos(th)))
        if p is not None:
            pts.append(V(min(p[0], 2.45), p[1], p[2]))
    pts = snap(pts)
    p = snap(resample(pts, 0.08, closed=True), lift)[:-1]
    for _ in range(3):                                   # iron out ripples before twisting a rope on it
        p = (np.roll(p, 1, 0) + 2 * p + np.roll(p, -1, 0)) / 4
    return resample(snap(p, lift), step, closed=True)


def collars():
    tilt = lambda dz: (lambda x: 2.09 + 0.22 * (x - 0.7) + dz)
    for dz, r in ((0.13, 0.055), (-0.14, 0.050)):
        tube(ring(tilt(dz), 1.7, r * 0.35), r, sides=8, rope=0.24, pitch=0.21, closed=True)
    for p in along(ring(tilt(0.0), 1.7, 0.02), 0.15):
        bead(p, 0.058)
    tube(ring(tilt(-0.245), 1.7, 0.0), 0.028, flat=0.4, closed=True)
    for p in along(ring(tilt(-0.37), 1.7, 0.0), 0.165):
        bell(p, 0.2)


def chest_bells():
    z_at = lambda x: 1.29 + 0.16 * (x - 0.4)

    def half(sgn, lift, dz):
        pts = [cast((x, 0, z_at(x) + dz), (0, sgn, 0)) for x in (2.75, 2.3, 1.9, 1.5)]
        c = V(1.5, 0, 0)
        for th in np.linspace(80, 0, 9):
            d = V(-np.cos(np.radians(th)), sgn * np.sin(np.radians(th)), 0)
            x = 1.5 - 1.1 * np.cos(np.radians(th))
            pts.append(cast(c + V(0, 0, z_at(x) + dz), d))
        return pts

    def whole(dz, lift):
        right, left = half(1, lift, dz), half(-1, lift, dz)
        return snap(resample(right + left[::-1][1:], 0.032 if dz > 0.1 else 0.065), lift)

    for dz, r in ((0.16, 0.034), (0.085, 0.022)):
        tube(whole(dz, 0.0), r, sides=8 if r > 0.03 else 6, flat=0.45, rope=0.16 if r > 0.03 else 0.0, pitch=0.3, taper=0.1)
    for p in along(whole(-0.07, 0.0), 0.215):
        bell(p, 0.27)


def tackle():
    def flank(sgn, P):
        # crupper band along the flank to the rump
        for dz, r in ((0.0, 0.024), (-0.11, 0.024)):
            surface_line([(2.75, 1.82 + dz), (3.5, 1.76 + dz), (4.3, 1.70 + dz), (5.0, 1.55 + dz), (5.5, 1.35 + dz)],
                         sgn, r * 1.2, taper=0.15)
        # girth strap over the back, down the flank
        for x, r in ((3.72, 0.026), (3.86, 0.040), (4.0, 0.026)):
            top = [cast((x, 0, 1.1), (0, sgn * np.sin(a), np.cos(a))) for a in np.radians([0, 20, 40, 60, 80, 100, 120])]
            tube(snap(resample(top, 0.035)), r, flat=0.33, rope=0.16 if r > 0.03 else 0, pitch=0.16, taper=0.1)
        # saddle cloth, carved in outline
        surface_line([(3.15, 2.02), (3.2, 1.90), (3.45, 1.86), (4.3, 1.86), (4.55, 1.95), (4.6, 2.05)], sgn, 0.028)
        # mask ornament on the strap
        boss = side(3.86, 1.22, sgn)
        n = normal(boss)
        lathe(boss - n * 0.02, n, V(0, 0, 1), [(0, 0.17), (0.035, 0.15), (0.05, 0.09), (0.065, 0.045)], sides=14)
        for th in np.linspace(0, 2 * np.pi, 10, endpoint=False):
            q = side(3.86 + 0.18 * np.cos(th), 1.22 + 0.21 * np.sin(th), sgn)
            bead(q - normal(q) * 0.015, 0.045, sides=8)
        surface_line([(3.86, 1.0), (3.86, 0.75), (3.86, 0.52)], sgn, 0.085, flat=0.2, rope=0.12, pitch=0.12,
                     sides=10)
        # breeching with its bells around the rump
        pts = [(4.95, 1.42), (5.25, 1.18), (5.55, 1.05), (5.75, 1.0)]
        for dz, r in ((0.13, 0.03), (0.06, 0.018)):
            surface_line([(x, z + dz) for x, z in pts], sgn, r * 1.2, taper=0.1)
        p = [side(x, z - 0.05, sgn) for x, z in pts]
        for q in along(snap(resample(p, 0.04)), 0.17):
            bell(q, 0.19)

    def curl(sgn, P):
        # the turned-under tail of the hump
        surface_line([(2.90, 2.66), (3.12, 2.52), (3.30, 2.42), (3.43, 2.48), (3.38, 2.58), (3.30, 2.55)], sgn, 0.028,
                     taper=0.12)

    mirrored(curl)
    mirrored(flank)
    # spine seam
    spine = [cast((x, 0, 1.2), (0, 0, 1)) for x in (3.25, 3.7, 4.3, 4.9, 5.4)]
    tube(snap(resample(spine, 0.06)), 0.026, flat=0.33, taper=0.2)


def tail():
    """Down the rump, round the left haunch and up over it, the tuft lying on the flank."""
    path = [cast((5.0, 0, 1.92), (1, -0.02, 0.0)), cast((5.2, 0, 1.45), (1, -0.2, 0)),
            cast((5.2, 0, 1.05), (1, -0.45, 0)), cast((5.0, 0, 0.72), (0.9, -1, 0)), side(5.18, 0.72, -1),
            side(4.95, 1.05, -1), side(4.88, 1.45, -1), side(4.98, 1.74, -1), side(5.18, 1.80, -1)]
    path = snap(resample(path, 0.05), 0.035)
    path[:6] -= normal(path[:6]) * np.linspace(0.14, 0, 6)[:, None]
    s = np.linspace(0, 1, len(path))
    tube(path, np.interp(s, [0, 0.2, 0.8, 1], [0.025, 0.105, 0.075, 0.06]), sides=9)
    for dz, r in ((0.09, 0.05), (0.0, 0.062), (-0.09, 0.05)):
        q = [side(x, z, -1) for x, z in ((5.14, 1.80 + dz * 0.3), (5.30, 1.76 + dz), (5.44, 1.62 + dz), (5.54, 1.45 + dz))]
        q = snap(resample(q, 0.05), 0.02)
        tube(q, np.interp(np.linspace(0, 1, len(q)), [0, 0.45, 1], [0.05, r, 0.008]), flat=0.55, rope=0.15, pitch=0.3)


def hooves():
    """Anklet cords and the split of each hoof."""
    for c, axis, r in (((1.25, 1.085, 0.16), (1, 0.15, 0), 0.14), ((3.93, 1.12, 0.19), (1, 0, 0), 0.165),
                       ((3.93, -1.12, 0.19), (1, 0, 0), 0.165), ((0.418, -0.423, 0.428), (-0.03, 0.66, -0.75), 0.14)):
        c, a = V(*c), unit(axis)
        u = unit(np.cross(a, V(0, 1, 0)))
        v = np.cross(a, u)
        for off in (-0.05, 0.05):
            pts = [cast(c + a * off, u * np.cos(t) + v * np.sin(t), far=r * 2.2) for t in np.linspace(0, 2 * np.pi, 30)]
            pts = [p for p in pts if p is not None and np.linalg.norm(p - c) < r * 1.6]
            if len(pts) > 6:
                tube(snap(resample(pts, 0.04), 0.006), 0.022, sides=6)


# ---------------------------------------------------------------- meshing

def surface_nets():
    """One vertex per cell the surface crosses, one quad per grid edge it crosses."""
    F = FIELD
    inside = F < 0
    cells = tuple(n - 1 for n in F.shape)
    edges, ids, pts = [], [], []
    for a in range(3):
        lo = [slice(None)] * 3
        hi = [slice(None)] * 3
        lo[a], hi[a] = slice(0, -1), slice(1, None)
        idx = np.array(np.nonzero(inside[tuple(lo)] != inside[tuple(hi)]))
        j = idx.copy()
        j[a] += 1
        f0, f1 = F[tuple(idx)], F[tuple(j)]
        p = idx.T.astype(np.float64)
        p[:, a] += f0 / (f0 - f1)
        u, v = (a + 1) % 3, (a + 2) % 3
        quad = []
        for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)):
            c = idx.copy()
            c[u] -= du
            c[v] -= dv
            quad.append(np.ravel_multi_index(c, cells))
        quad = np.stack(quad, 1)
        flip = ~inside[tuple(idx)]
        quad[flip] = quad[flip, ::-1]
        edges.append(quad)
        pts.append(p)
    quads = np.vstack(edges)
    used, inv = np.unique(quads, return_inverse=True)
    inv = inv.reshape(-1)
    count = np.bincount(inv, minlength=len(used))
    every = np.repeat(np.vstack(pts), 4, axis=0)
    verts = np.stack([np.bincount(inv, every[:, i], len(used)) / count for i in range(3)], 1)
    return LO + verts * H, inv.reshape(-1, 4)


def muzzle(v):
    return (v[:, 0] < 0.98) & (v[:, 2] > 2.36) & (v[:, 2] < 3.36) & (np.abs(v[:, 1]) < 0.62)


def decimate(verts, quads, target):
    me = bpy.data.meshes.new("body")
    me.from_pydata(verts.tolist(), [], quads.tolist())
    ob = bpy.data.objects.new("body", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    group = ob.vertex_groups.new(name="smooth")
    fine = muzzle(verts)
    group.add(np.nonzero(~fine)[0].tolist(), 1.0, "REPLACE")
    group.add(np.nonzero(fine)[0].tolist(), 0.6, "REPLACE")
    smooth = ob.modifiers.new("smooth", "LAPLACIANSMOOTH")
    smooth.iterations, smooth.lambda_factor = 3, 0.4
    smooth.use_volume_preserve = True
    smooth.vertex_group = "smooth"
    bpy.ops.object.modifier_apply(modifier="smooth")
    tri = ob.modifiers.new("tri", "TRIANGULATE")
    tri.quad_method = "BEAUTY"
    bpy.ops.object.modifier_apply(modifier="tri")

    def arrays():
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        f = np.array([p.vertices for p in me.polygons], int)
        return v.reshape(-1, 3), f

    def reduce(inside, goal):
        """Collapses edges on one side of the muzzle boundary until that side has `goal` triangles."""
        v, f = arrays()
        pick = muzzle(v) == inside
        count = pick[f].all(1).sum()
        for items in (me.vertices, me.edges, me.polygons):
            items.foreach_set("select", np.zeros(len(items), bool))
        me.vertices.foreach_set("select", pick)
        me.edges.foreach_set("select", pick[np.array([e.vertices for e in me.edges])].all(1))
        me.polygons.foreach_set("select", pick[f].all(1))
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.decimate(ratio=goal / count)
        bpy.ops.object.mode_set(mode="OBJECT")

    reduce(False, target - MUZZLE_TRIS)
    reduce(True, MUZZLE_TRIS)
    v, f = arrays()
    print(f"muzzle triangles {muzzle(v)[f].all(1).sum()}")
    return v, f


def main():
    start = time.time()
    body()
    head()
    ears_and_horns()
    # flat underside, where the stone meets the slab
    sl = (slice(None), slice(None), slice(None))
    FIELD[sl] = np.maximum(FIELD, (0.012 - AXES[2])[None, None, :])
    carve()
    print(f"field {FIELD.shape} {time.time() - start:.1f} s")
    for step in (teeth, face_details, collars, chest_bells, tackle, tail, hooves):
        step()
    print(f"ornament {time.time() - start:.1f} s")
    verts, quads = surface_nets()
    bv, bf = decimate(verts, quads, TOTAL_TRIS - sum(len(f) for _, f in PIECES))
    print(f"head triangles {(bv[bf].mean(1)[:, 0] < 2.5).sum()}")
    print(f"body {2 * len(quads)} -> {len(bf)} triangles {time.time() - start:.1f} s")

    allv, allf, n = [bv], [bf], len(bv)
    for v, f in PIECES:
        allv.append(v)
        allf.append(f + n)
        n += len(v)
    v, f = np.vstack(allv), np.vstack(allf)
    v[:, 2] = np.maximum(v[:, 2], 0.012)

    # Fit the measured envelope exactly.
    lo, hi = v.min(0), v.max(0)
    print("raw extent", lo.round(3), hi.round(3))
    v[:, 0] = (v[:, 0] - lo[0]) * LENGTH / (hi[0] - lo[0])
    for sgn in (1, -1):  # each side separately, so the head stays on the centre line
        half = v[:, 1] * sgn > 0
        v[half, 1] *= WIDTH / 2 / (v[:, 1] * sgn).max()
    v[:, 2] = (v[:, 2] - lo[2]) * HEIGHT / (hi[2] - lo[2])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT, verts=v.astype(np.float32), tris=f.astype(np.int32))
    print(f"{OUT.name}: {len(v)} verts, {len(f)} triangles ({len(f) - len(bf)} ornament), "
          f"{OUT.stat().st_size / 1e6:.2f} MB, {time.time() - start:.1f} s")


main()
