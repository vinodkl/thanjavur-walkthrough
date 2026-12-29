"""Sculpts the niche figures of the main tower and bakes them to blender/assets/figures.npz. Run:
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python blender/sculpt/figures.py
  (add `-- --one NAME` to bake and print a single figure without saving)

Technique as in nandi.py: signed distance fields meshed with surface nets and decimated; ornaments are
small separate meshes laid on top. The full run bakes the four figures in parallel Blender processes.

Frame: x = to the viewer's right, y = out from the wall, z = up, metres. Poses are written in the pixel
coordinates of enlarged crops of reference/downloads/step3/tower-guardians-shade.jpg (look-only), so the
numbers can be checked against the photo. Stored meshes are normalised to height 1, centred on x, back
at y = 0; faces point outward in this (x, y, z) frame.
"""
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import bpy
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "assets" / "figures.npz"
NAMES = ("dvarapala_left", "dvarapala_right", "deity_four_arm", "deity_slim")


def V(*p):
    return np.array(p, float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def pchip(xs, ys, x):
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


# ---------------------------------------------------------------- distance field

class Field:
    def __init__(self, lo, hi, h):
        self.h, self.lo = h, V(*lo)
        self.axes = [np.arange(lo[a], hi[a] + h, h, dtype=np.float32) for a in range(3)]
        self.f = np.full([len(a) for a in self.axes], 1.0, np.float32)

    def region(self, lo, hi, margin):
        sl = []
        for a in range(3):
            i0 = max(int((lo[a] - margin - self.lo[a]) / self.h), 0)
            i1 = min(int((hi[a] + margin - self.lo[a]) / self.h) + 2, len(self.axes[a]))
            sl.append(slice(i0, max(i0, i1)))
        x, y, z = (self.axes[a][sl[a]] for a in range(3))
        return tuple(sl), x[:, None, None], y[None, :, None], z[None, None, :]

    def merge(self, sl, d, k, cut=False):
        cur = self.f[sl]
        k = max(k, 1e-6)
        if cut:
            d = -d
        h = np.maximum(k - np.abs(cur - d), 0) / k
        self.f[sl] = (np.maximum(cur, d) + h * h * k * 0.25) if cut else (np.minimum(cur, d) - h * h * k * 0.25)

    def ellipsoid(self, c, r, k=0.03, axes=None, cut=False):
        c, r = V(*c), V(*r)
        R = np.eye(3) if axes is None else np.array([unit(a) for a in axes])
        ext = np.sqrt((R.T**2) @ (r**2))
        sl, x, y, z = self.region(c - ext, c + ext, k + 4 * self.h)
        dx, dy, dz = x - c[0], y - c[1], z - c[2]
        q = [(R[i, 0] * dx + R[i, 1] * dy + R[i, 2] * dz).astype(np.float32) for i in range(3)]
        k0 = np.sqrt(sum((q[i] / r[i])**2 for i in range(3)))
        k1 = np.sqrt(sum((q[i] / r[i]**2)**2 for i in range(3)))
        self.merge(sl, (k0 * (k0 - 1) / (k1 + 1e-9)).astype(np.float32), k, cut)

    def capsule(self, a, b, ra, rb, k=0.03, cut=False):
        a, b = V(*a), V(*b)
        rm = max(ra, rb)
        sl, x, y, z = self.region(np.minimum(a, b) - rm, np.maximum(a, b) + rm, k + 4 * self.h)
        e = b - a
        px, py, pz = x - a[0], y - a[1], z - a[2]
        t = np.clip((px * e[0] + py * e[1] + pz * e[2]) / (e @ e + 1e-12), 0, 1)
        d = np.sqrt((px - t * e[0])**2 + (py - t * e[1])**2 + (pz - t * e[2])**2) - (ra + (rb - ra) * t)
        self.merge(sl, d.astype(np.float32), k, cut)

    def chain(self, pts, radii, k=0.03):
        for i in range(len(pts) - 1):
            self.capsule(pts[i], pts[i + 1], radii[i], radii[i + 1], k if i == 0 else min(k, 0.02))

    def limb(self, pts, radii, k=0.02):
        """A rounded limb: the radius swells and tapers along each segment (thigh, calf, upper arm)."""
        for i in range(len(pts) - 1):
            a, b = V(*pts[i]), V(*pts[i + 1])
            ra, rb, swell = radii[i][0], radii[i][1], radii[i][2]
            m = a + (b - a) * 0.38
            rm = (ra + rb) / 2 * swell
            self.capsule(a, m, ra, rm, k if i == 0 else 0.015)
            self.capsule(m, b, rm, rb, 0.015)

    def loft(self, stations, k=0.03, power=2.3):
        """stations: rows (z, cx, cy, half width, half depth), rising; superellipse sections."""
        z_, cx_, cy_, w_, d_ = np.array(stations, float).T
        lo = V((cx_ - w_).min(), (cy_ - d_).min(), z_[0])
        hi = V((cx_ + w_).max(), (cy_ + d_).max(), z_[-1])
        sl, x, y, z = self.region(lo, hi, k + 4 * self.h)
        cx, cy, w, d = (pchip(z_, v, z).astype(np.float32) for v in (cx_, cy_, w_, d_))
        w, d = np.maximum(w, 0.01), np.maximum(d, 0.01)
        r = (np.abs((x - cx) / w)**power + np.abs((y - cy) / d)**power)**(1 / power)
        dist = np.maximum((r - 1) * np.minimum(w, d), np.maximum(z_[0] - z, z - z_[-1]))
        self.merge(sl, dist.astype(np.float32), k)

    def slab(self, poly, y0, y1, k=0.01, round_=0.015):
        """A flat shape drawn in front view as (x, z) points, between depths y0 and y1."""
        p = np.array(poly, float)
        lo = V(p[:, 0].min(), y0, p[:, 1].min())
        hi = V(p[:, 0].max(), y1, p[:, 1].max())
        sl, x, y, z = self.region(lo, hi, k + 4 * self.h)
        x2, z2 = x[:, 0, 0][:, None], z[0, 0, :][None, :]
        best = np.full((x2.shape[0], z2.shape[1]), 1e9)
        inside = np.zeros(best.shape, bool)
        for a, b in zip(p, np.roll(p, -1, 0)):
            e = b - a
            px, pz = x2 - a[0], z2 - a[1]
            t = np.clip((px * e[0] + pz * e[1]) / (e @ e + 1e-12), 0, 1)
            best = np.minimum(best, np.hypot(px - t * e[0], pz - t * e[1]))
            if e[1] != 0:
                cross = ((a[1] > z2) != (b[1] > z2)) & (x2 < a[0] + e[0] * (z2 - a[1]) / e[1])
                inside ^= cross
        d2 = np.where(inside, -best, best)[:, None, :] + round_
        dy = np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + round_
        dist = np.sqrt(np.maximum(d2, 0)**2 + np.maximum(dy, 0)**2) + np.minimum(np.maximum(d2, dy), 0) - round_
        self.merge(sl, dist.astype(np.float32), k)

    def reach(self, start, direction, far):
        """Distance from `start` to the first way out of the surface along `direction`."""
        t = np.arange(0, far, self.h * 0.5)
        q = (V(*start) + t[:, None] * unit(direction) - self.lo) / self.h
        i = np.clip(np.rint(q).astype(int), 0, np.array(self.f.shape) - 1)
        val = self.f[i[:, 0], i[:, 1], i[:, 2]]
        out = np.nonzero((val[1:] > 0) & (val[:-1] <= 0))[0]
        return float(t[out[0] + 1] - self.h * 0.25) if len(out) else None

    def front(self, x, z):
        """The outermost depth at (x, z), or None."""
        i = (x - self.lo[0]) / self.h
        j = (z - self.lo[2]) / self.h
        n = self.f.shape
        if not (0 <= i < n[0] - 1 and 0 <= j < n[2] - 1):
            return None
        a, b, c, d = int(i), int(j), i % 1, j % 1
        col = ((self.f[a, :, b] * (1 - c) + self.f[a + 1, :, b] * c) * (1 - d)
               + (self.f[a, :, b + 1] * (1 - c) + self.f[a + 1, :, b + 1] * c) * d)
        ins = np.nonzero(col < 0)[0]
        if not len(ins):
            return None
        q = ins[-1]
        if q + 1 >= len(col):
            return float(self.axes[1][q])
        return float(self.axes[1][q] + self.h * col[q] / (col[q] - col[q + 1]))

    def mesh(self, tris, flat_back=None):
        """Surface nets, a light smoothing and decimation to `tris` triangles."""
        if flat_back is not None:
            self.f = np.maximum(self.f, (flat_back - self.axes[1])[None, :, None].astype(np.float32))
        verts, quads = surface_nets(self.f)
        verts = self.lo + verts * self.h
        me = bpy.data.meshes.new("s")
        me.from_pydata(verts.tolist(), [], quads.tolist())
        ob = bpy.data.objects.new("s", me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        mod = ob.modifiers.new("smooth", "LAPLACIANSMOOTH")
        mod.iterations, mod.lambda_factor, mod.use_volume_preserve = 2, 0.35, True
        bpy.ops.object.modifier_apply(modifier="smooth")
        ob.modifiers.new("tri", "TRIANGULATE")
        bpy.ops.object.modifier_apply(modifier="tri")
        if len(me.polygons) > tris:
            mod = ob.modifiers.new("dec", "DECIMATE")
            mod.ratio = tris / len(me.polygons)
            bpy.ops.object.modifier_apply(modifier="dec")
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        f = np.array([p.vertices for p in me.polygons], int)
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        return v.reshape(-1, 3), f


def decimate(verts, faces, tris):
    me = bpy.data.meshes.new("d")
    me.from_pydata(verts.tolist(), [], faces.tolist())
    ob = bpy.data.objects.new("d", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    mod = ob.modifiers.new("dec", "DECIMATE")
    mod.ratio = min(1.0, tris / len(faces))
    bpy.ops.object.modifier_apply(modifier="dec")
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    f = np.array([p.vertices for p in me.polygons], int)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return v.reshape(-1, 3), f


def surface_nets(F):
    F = F.copy()
    for a in range(3):                                   # keep the surface inside the grid
        for edge in (0, -1):
            face = [slice(None)] * 3
            face[a] = edge
            F[tuple(face)] = np.abs(F[tuple(face)]) + 1e-4
    inside = F < 0
    cells = tuple(n - 1 for n in F.shape)
    quads, pts = [], []
    for a in range(3):
        lo, hi = [slice(None)] * 3, [slice(None)] * 3
        lo[a], hi[a] = slice(0, -1), slice(1, None)
        idx = np.array(np.nonzero(inside[tuple(lo)] != inside[tuple(hi)]))
        j = idx.copy()
        j[a] += 1
        f0, f1 = F[tuple(idx)], F[tuple(j)]
        p = idx.T.astype(float)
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
        quads.append(quad)
        pts.append(p)
    quads = np.vstack(quads)
    used, inv = np.unique(quads, return_inverse=True)
    inv = inv.reshape(-1)
    count = np.bincount(inv, minlength=len(used))
    every = np.repeat(np.vstack(pts), 4, axis=0)
    verts = np.stack([np.bincount(inv, every[:, i], len(used)) / count for i in range(3)], 1)
    return verts, inv.reshape(-1, 4)


# ---------------------------------------------------------------- small separate meshes

PIECES = []          # (verts, faces, fine): fine pieces are small jewellery, left out of the far version
FINE = [False]


@contextmanager
def fine():
    FINE.append(True)
    try:
        yield
    finally:
        FINE.pop()


def piece(v, f, closed=True):
    v, f = np.array(v, float), np.array(f, int)
    if closed:
        a, b, c = v[f[:, 0]] - v[0], v[f[:, 1]] - v[0], v[f[:, 2]] - v[0]
        if np.einsum("ij,ij->i", a, np.cross(b, c)).sum() < 0:
            f = f[:, ::-1]
    PIECES.append((v, f, FINE[-1]))


def rings_mesh(rings):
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


def tube(path, radius, sides=3, flat=1.0):
    p = np.array(path, float)
    tang = unit(np.gradient(p, axis=0))
    ref = V(0, 1, 0) if np.abs(tang[:, 1]).mean() < 0.8 else V(0, 0, 1)
    nrm = unit(ref - tang * (tang @ ref)[:, None])
    bin_ = np.cross(tang, nrm)
    r = np.broadcast_to(np.asarray(radius, float), len(p))
    th = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings_mesh([p[i] + r[i] * (np.cos(th)[:, None] * nrm[i] * flat + np.sin(th)[:, None] * bin_[i])
                for i in range(len(p))])


def lathe(centre, up, out, profile, sides=8, depth=1.0):
    up = unit(up)
    out = unit(V(*out) - up * (V(*out) @ up))
    across = np.cross(up, out)
    th = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings_mesh([V(*centre) + up * h + r * (np.cos(th)[:, None] * across + np.sin(th)[:, None] * out * depth)
                for h, r in profile])


def bead(c, r, sides=4):
    with fine():
        lathe(c, (0, 1, 0), (0, 0, 1), [(-r * 0.3, r), (r * 0.8, r * 0.62)], sides)


def disc(c, r, th=0.025, sides=8):
    """A round ornament facing out from the wall, with a raised boss."""
    lathe(c, (0, 1, 0), (0, 0, 1), [(-th, r), (th * 0.7, r * 0.92), (th * 0.15, r * 0.55), (th * 1.3, r * 0.2)], sides)


def band(a, b, t, r, thick, sides=8, count=1, gap=2.2):
    """Bangle, armlet or anklet: rings round the limb that runs a -> b, at fraction t."""
    a, b = V(*a), V(*b)
    d = unit(b - a)
    u = unit(np.cross(d, V(0, 1, 0) if abs(d[1]) < 0.9 else V(1, 0, 0)))
    w = np.cross(d, u)
    for n in range(count):
        c = a + (b - a) * t + d * thick * gap * n
        th = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        path = c + r * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * w)
        verts, faces = [], []
        for i in range(sides):
            out = unit(path[i] - c)
            for off in (out * thick, d * thick, -d * thick):
                verts.append(path[i] + off)
        for i in range(sides):
            for j in range(3):
                p, q = i * 3 + j, i * 3 + (j + 1) % 3
                s, t_ = ((i + 1) % sides) * 3 + j, ((i + 1) % sides) * 3 + (j + 1) % 3
                faces += [(p, q, t_), (p, t_, s)]
        with fine():
            piece(verts, faces)


def spline(pts, n):
    p = np.array(pts, float)
    ext = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    fine = []
    for i in range(1, len(ext) - 2):
        a, b, c, d = ext[i - 1:i + 3]
        for t in np.linspace(0, 1, 16, endpoint=False):
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    fine.append(p[-1])
    fine = np.array(fine)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    at = np.linspace(0, s[-1], n)
    return np.stack([np.interp(at, s, fine[:, i]) for i in range(fine.shape[1])], 1)


# ---------------------------------------------------------------- a figure

class Figure:
    """px/base/cx map photo pixels to metres: x = (px - cx) * s, z = (base - py) * s."""

    def __init__(self, height, top, base, cx, detail=1.0):
        self.s = height / (base - top)
        self.base, self.cx, self.detail = base, cx, detail
        self.body = Field((-1.15, -0.06, -0.05), (1.15, 0.72, height + 0.05), 0.011 if detail == 1 else 0.009)
        self.parts = []

    def P(self, px, py, y):
        return V((px - self.cx) * self.s, y, (self.base - py) * self.s)

    def R(self, r):
        return r * self.s

    def path(self, pts, n, lift=0.012):
        """A line drawn on the photo, laid on the front of the body."""
        q = spline(pts, n)
        xz = [self.P(px, py, 0) for px, py in q]
        ys = [self.body.front(p[0], p[2]) for p in xz]
        known = [i for i, y in enumerate(ys) if y is not None]
        ys = np.interp(np.arange(len(ys)), known, [ys[i] for i in known])
        return np.array([(p[0], y + lift, p[2]) for p, y in zip(xz, ys)])

    def cord(self, pts, r, n=12, sides=3, flat=0.7, lift=None):
        n = max(5, round(n * (0.8 if self.detail == 1 else 0.6)))
        tube(self.path(pts, n, r * flat * 0.6 if lift is None else lift), r, sides=sides, flat=flat)

    def ribbon(self, pts, w, n=9, th=0.016):
        """A flat, broad band in shallow relief along a line drawn on the photo; w: half width in px."""
        p = self.path(pts, n, 0.0)
        tang = unit(np.gradient(p, axis=0))
        across = unit(np.cross(V(0, 1, 0), tang))
        w = self.R(w)
        rings = []
        for q, a in zip(p, across):
            rim = []
            for k, lift in ((-1, -0.004), (-0.7, th), (0.7, th), (1, -0.004)):
                e = q + a * w * k
                y = self.body.front(e[0], e[2])
                y = q[1] if y is None or abs(y - q[1]) > 0.06 else y
                rim.append(V(e[0], y + lift, e[2]))
            rings.append(rim)
        rings_mesh(rings)

    def wrap(self, a, b, t, radius, w, slant, sides=10, th=0.012):
        """A flat cloth band wound aslant round the limb a -> b, lying on its surface."""
        a, b = V(*a), V(*b)
        d = unit(b - a)
        u = unit(np.cross(d, V(0, 1, 0)))
        v = np.cross(d, u)
        v = v if v[1] > 0 else -v
        verts, faces = [], []
        angles = np.linspace(-0.25, np.pi + 0.25, sides)          # the front half only; the back is unseen
        for ang in angles:
            out = u * np.cos(ang) + v * np.sin(ang)
            c = a + (b - a) * t + d * slant * np.cos(ang)
            dist = self.body.reach(c, out, radius * 1.7)
            dist = radius if dist is None else dist
            for off, lift in ((-w, -0.004), (0, th), (w, -0.004)):
                verts.append(c + d * off + out * (dist + lift))
        for i in range(sides - 1):
            for j in range(2):
                p, q = i * 3 + j, i * 3 + j + 1
                faces += [(p, q, q + 3), (p, q + 3, p + 3)]
        v_ = np.array(verts)
        f = np.array(faces)
        mid = f[len(f) // 2]
        normal = np.cross(v_[mid[1]] - v_[mid[0]], v_[mid[2]] - v_[mid[0]])
        if normal @ (v_[mid[0]] - (a + (b - a) * t)) < 0:
            f = f[:, ::-1]
        piece(v_, f, closed=False)

    def beads(self, pts, r, n, lift=None):
        n = n if self.detail == 1 else n * 2 // 3
        for p in self.path(pts, n, r * 0.4 if lift is None else lift):
            bead(p, r)

    def boss(self, px, py, r, th=0.022, sides=8):
        p = self.path([(px, py), (px + 1, py)], 2, th * 0.5)[0]
        disc(p, r, th, sides)


# ---------------------------------------------------------------- head, crown, hands, lion

def head(c, hw, tilt, yaw, tris, fine=True):
    """A calm full face: heavy lids, straight nose, small closed mouth. hw: half width of the face.
    tilt: radians, positive leans the crown to the viewer's right."""
    f = Field((-1.45, -1.05, -1.65), (1.45, 1.55, 1.45), 0.04)
    f.ellipsoid((0, -0.02, 0.14), (1.00, 0.93, 1.05), k=0.1)
    f.ellipsoid((0, 0.13, -0.34), (0.90, 0.84, 0.82), k=0.25)            # full cheeks
    f.ellipsoid((0, 0.52, -0.92), (0.36, 0.33, 0.24), k=0.18)            # chin
    for s in (-1, 1):
        f.ellipsoid((s * 0.42, 0.79, 0.02), (0.33, 0.17, 0.19), k=0.06)   # eye mounds
        f.capsule((s * 0.08, 0.97, 0.27), (s * 0.45, 0.94, 0.37), 0.085, 0.08, k=0.08)   # brow ridge
        f.capsule((s * 0.45, 0.94, 0.37), (s * 0.80, 0.68, 0.24), 0.08, 0.05, k=0.08)
        f.ellipsoid((s * 1.02, -0.02, -0.30), (0.14, 0.26, 0.62), k=0.07)  # long ear
        f.ellipsoid((s * 0.13, 0.99, -0.34), (0.12, 0.11, 0.09), k=0.06)   # nostrils
    f.capsule((0, 0.90, 0.25), (0, 1.13, -0.28), 0.075, 0.13, k=0.07)    # nose
    f.ellipsoid((0, 0.90, -0.56), (0.31, 0.14, 0.085), k=0.05)            # upper lip
    f.ellipsoid((0, 0.87, -0.70), (0.25, 0.13, 0.095), k=0.05)            # lower lip
    f.capsule((-0.30, 0.95, -0.625), (0.30, 0.95, -0.625), 0.035, 0.035, k=0.03, cut=True)
    f.capsule((0, -0.15, -0.6), (0, -0.25, -1.38), 0.55, 0.52, k=0.15)       # neck
    v, t = f.mesh(tris)
    at = [(v, t, False)]

    start = len(PIECES)
    FINE.append(True)
    front = lambda x, z: f.front(x, z) or 0.8

    def line(pts, r, lift=0.02):
        n = 7 if fine else 5
        q = spline(pts, n)
        tube([(x, front(x, z) + lift, z) for x, z in q], np.r_[r * 0.5, np.full(n - 2, r), r * 0.5], flat=0.7)

    for s in (-1, 1):
        line([(s * 0.13, 0.02), (s * 0.30, 0.135), (s * 0.54, 0.13), (s * 0.73, 0.03)], 0.055, 0.035)  # upper lid
        line([(s * 0.14, 0.0), (s * 0.34, -0.085), (s * 0.55, -0.075), (s * 0.72, 0.01)], 0.035)
        line([(s * 0.20, -0.005), (s * 0.43, 0.01), (s * 0.66, 0.0)], 0.038, 0.012)                 # half-closed eye line
        line([(s * 0.07, 0.33), (s * 0.30, 0.46), (s * 0.56, 0.45), (s * 0.82, 0.30)], 0.035)
    line([(-0.33, -0.60), (-0.12, -0.635), (0, -0.62), (0.12, -0.635), (0.33, -0.60)], 0.033, 0.018)
    if fine:
        bead((0, front(0, 0.55) + 0.02, 0.55), 0.08)
    FINE.pop()
    at += PIECES[start:]
    del PIECES[start:]

    ct, st, cy, sy = np.cos(tilt), np.sin(tilt), np.cos(yaw), np.sin(yaw)
    R = np.array([[ct, 0, st], [0, 1, 0], [-st, 0, ct]]) @ np.array([[cy, sy, 0], [-sy, cy, 0], [0, 0, 1]])
    for v, t, small in at:
        PIECES.append((v * hw @ R.T + c, t, small))
    return lambda p: V(*p) * hw @ R.T + c, R


def crown(to, R, hw, height, lean, big=True, jata=False, finial=True, knob=False):
    """A tall tiered crown. height in head half widths; lean: sideways drift of the tip, same units."""
    sides = 10 if big else 6
    th = np.linspace(0, 2 * np.pi, sides, endpoint=False)

    def at(t):                                    # centre and radius at fraction t of the height
        r = np.interp(t, [0, 0.1, 0.45, 0.8, 1], [1.30, 1.18, 0.98, 0.74, 0.55] if big
                      else [1.15, 1.08, 0.96, 0.80, 0.62])
        return V(lean * t * t, -0.08, 0.66 + height * t), r

    profile = [(0.0, 0.96), (0.02, 1.08), (0.14, 1.08), (0.16, 0.90)]
    n = 4 if big else 3
    for i in range(n):
        a = 0.18 + i * 0.80 / n
        profile += [(a, 0.90), (a + 0.04, 1.10), (a + 0.09, 1.10), (a + 0.11, 0.94), (a + 0.80 / n - 0.02, 0.84)]
    profile += [(0.99, 0.95), (1.0, 0.5)]
    rings = []
    for t, k in profile:
        c, r = at(t)
        rings.append([to(c + r * k * V(np.cos(a), np.sin(a) * 0.85, 0)) for a in th])
    rings_mesh(rings)

    def front(t, ang, k):
        c, r = at(t)
        return to(c + r * k * V(np.sin(ang), np.cos(ang) * 0.85, 0))

    hi = 1.0 if big else 0.85
    disc(front(0.085, 0, 1.12), 0.34 * hw * hi, 0.09 * hw, 8)
    for s in (-1, 1):
        disc(front(0.085, s * 0.85, 1.12), 0.22 * hw, 0.07 * hw, 5)
    for i in range(n):
        a = 0.18 + i * 0.80 / n + 0.065
        for ang in np.linspace(-1.2, 1.2, 4 if big else 0):
            bead(front(a, ang, 1.12), (0.155 if big else 0.14) * hw * (1 - 0.25 * a), 4)
    if jata:
        for t, ang in ((0.93, -0.8), (0.95, 0.1), (0.9, 0.9), (0.83, -0.4), (0.82, 0.5)):
            bead(front(t, ang, 0.95), 0.27 * hw, 6)
    if knob:
        c, r = at(1.0)
        lathe(to(c), R[:, 2], (0, 1, 0), [(0, 0.3 * hw), (0.2 * hw, 0.3 * hw), (0.4 * hw, 0.55 * hw), (0.75 * hw, 0.62 * hw),
                                           (1.08 * hw, 0.45 * hw), (1.25 * hw, 0.12 * hw)], 8, depth=0.75)
    elif finial:
        c, r = at(1.0)
        lathe(to(c), R[:, 2], (0, 1, 0), [(0, 0.34 * hw), (0.25 * hw, 0.20 * hw), (0.55 * hw, 0.66 * hw),
                                           (0.9 * hw, 0.56 * hw), (1.2 * hw, 0.08 * hw)], 7, depth=0.4)
        disc(to(c + V(0, 0.2, 0.56)), 0.18 * hw, 0.05 * hw, 6)


def ear_discs(to, R, hw, r=0.34):
    for s in (-1, 1):
        disc(to((s * 1.17, 0.22, -0.62)), r * hw, 0.11 * hw, 10)


HANDS = {   # fingers from index to little: (bend forward at the two joints, in radians)
    "open": [(0.05, 0.1), (0.0, 0.08), (0.08, 0.15), (0.2, 0.3)],
    "fist": [(1.6, 1.7), (1.65, 1.7), (1.65, 1.7), (1.6, 1.7)],
    "point": [(0.05, 0.1), (1.6, 1.6), (1.65, 1.6), (1.6, 1.6)],
    "hold": [(0.05, 0.15), (0.15, 0.2), (1.5, 1.5), (1.5, 1.5)],
    "rest": [(0.3, 0.5), (0.45, 0.6), (0.55, 0.7), (0.7, 0.8)],
}


def hand(wrist, fingers, palm, gesture, size, thumb=1, tris=200):
    """wrist point; `fingers`: direction the hand runs; `palm`: direction the palm faces;
    size: wrist to fingertip; thumb: +1 or -1, the side the thumb is on."""
    d = unit(fingers)
    n = unit(V(*palm) - d * (V(*palm) @ d))
    side = np.cross(n, d) * thumb
    f = Field((-0.75, -0.7, -0.45), (0.75, 0.75, 1.15), 0.035)     # local: x across, y palm normal, z fingers
    f.ellipsoid((0.0, 0.0, 0.27), (0.29, 0.16, 0.30), k=0.05)
    f.capsule((0, 0, -0.1), (0, 0, 0.2), 0.19, 0.2, k=0.08)
    for i, (b1, b2) in enumerate(HANDS[gesture]):
        x = 0.20 - i * 0.135
        p0 = V(x, 0, 0.45)
        p1 = p0 + V(x * 0.15, np.sin(b1), np.cos(b1)) * 0.29
        p2 = p1 + V(0, np.sin(b1 + b2), np.cos(b1 + b2)) * 0.24
        f.chain([p0, p1, p2], [0.078, 0.071, 0.060], k=0.012)
    closed = gesture in ("fist", "point")
    f.chain([V(0.24, 0.02, 0.14), V(0.42, 0.10, 0.34),
             V(0.20, 0.33, 0.50) if closed else V(0.50, 0.12, 0.58)], [0.11, 0.088, 0.068], k=0.04)
    v, t = f.mesh(tris)
    R = np.stack([side, n, d], 1)
    piece(v * size @ R.T + V(*wrist), t, closed=True)


def lion(F, cx, hy, r, ground, lying, tris=800):
    """The lion under the raised foot, in photo pixels: head centre (cx, hy), mane radius r."""
    s = F.R(r)
    c = F.P(cx, hy, 0.33)
    drop = (ground - hy) / r                       # head centre to ground, in mane radii
    f = Field((-1.5, -2.4, -drop - 0.15), (2.7, 2.4, 1.3), 0.04)
    f.ellipsoid((0, 0, 0), (0.80, 0.75, 0.80), k=0.08)
    f.ellipsoid((0, 0.62, -0.30), (0.62, 0.40, 0.36), k=0.1)                      # broad muzzle
    f.ellipsoid((0, 0.97, -0.10), (0.22, 0.14, 0.15), k=0.05)                     # nose
    f.chain([(-0.50, 0.95, -0.28), (-0.24, 1.06, -0.46), (0, 1.08, -0.50), (0.24, 1.06, -0.46),
             (0.50, 0.95, -0.28)], [0.001, 0.001, 0.001, 0.001, 0.001], k=0.001)
    for a, b in (((-0.55, -0.30), (-0.26, -0.50)), ((-0.26, -0.50), (0.26, -0.50)), ((0.26, -0.50), (0.55, -0.30))):
        f.capsule((a[0], 0.95, a[1]), (b[0], 0.95, b[1]), 0.12, 0.12, k=0.03, cut=True)   # wide grin
    for x in (-1, 1):
        f.ellipsoid((x * 0.36, 0.70, 0.15), (0.26, 0.20, 0.23), k=0.03)           # bulging eyes
        f.capsule((x * 0.02, 0.83, 0.34), (x * 0.66, 0.62, 0.48), 0.19, 0.13, k=0.05)    # heavy brow
        f.ellipsoid((x * 0.70, 0.1, 0.66), (0.18, 0.18, 0.24), k=0.06)            # ears
    for a in np.linspace(0, 2 * np.pi, 15, endpoint=False):                       # ringed mane
        f.ellipsoid((np.cos(a) * 0.90, 0.10, np.sin(a) * 0.90 - 0.05), (0.19, 0.30, 0.19), k=0.03)
    floor = -drop
    if lying:
        f.ellipsoid((0.15, -0.1, floor + 0.55), (0.95, 0.75, 0.8), k=0.2)
        f.capsule((0.5, -0.3, floor + 0.5), (1.6, -0.35, floor + 0.45), 0.58, 0.50, k=0.2)
        f.ellipsoid((1.65, -0.15, floor + 0.45), (0.55, 0.60, 0.50), k=0.12)
        for x in (-0.55, 0.55):
            f.capsule((x, 0.1, floor + 0.2), (x * 1.1, 0.85, floor + 0.18), 0.24, 0.2, k=0.06)
        f.chain([(2.0, -0.2, floor + 0.5), (2.3, -0.1, floor + 1.0), (2.15, -0.1, floor + 1.45),
                 (1.75, -0.1, floor + 1.45), (1.7, -0.1, floor + 1.15)], [0.18, 0.16, 0.14, 0.13, 0.11], k=0.03)
    else:                                                                         # one solid block
        f.loft([(floor, 0, -0.1, 1.02, 0.78), (floor + 0.5, 0, -0.1, 0.93, 0.74), (-0.5, 0, -0.1, 0.86, 0.70),
                (-0.1, 0, -0.2, 0.75, 0.6)], k=0.1, power=3.4)
        for x in (-0.47, 0.47):
            f.capsule((x, 0.45, -0.9), (x, 0.58, floor + 0.3), 0.25, 0.23, k=0.08)
            f.ellipsoid((x, 0.66, floor + 0.2), (0.36, 0.34, 0.22), k=0.05)
    v, t = f.mesh(tris)
    v = v * s + c
    v[:, 1] = np.minimum(v[:, 1], 0.66)
    piece(v, t)
    for x in (-1, 1):
        bead(c + V(x * 0.36, 0.90, 0.14) * s, 0.10 * s, 6)
    for tx in (-0.30, -0.10, 0.10, 0.30):
        bead(c + V(tx, 0.92, -0.42) * s, 0.085 * s, 4)


# ---------------------------------------------------------------- shared body parts

def torso(F, rows, k=0.03):
    """rows: (py, centre px, half width px, centre depth, half depth m), listed from the neck down."""
    st = []
    for py, px, w, y, d in rows[::-1]:
        p = F.P(px, py, y)
        st.append((p[2], p[0], y, F.R(w), d))
    F.body.loft(st, k=k, power=2.4)


def leg(F, hip, knee, ankle, r=(92, 56, 58, 34), heavy=1.0):
    r = [q * heavy * (1.2 if F.detail == 1 else 1) for q in r]
    """hip/knee/ankle: (px, py, depth). r: radii in px (thigh top, knee, calf top, ankle)."""
    a, b, c = F.P(*hip), F.P(*knee), F.P(*ankle)
    F.body.limb([a, b], [(F.R(r[0]), F.R(r[1]), 1.06)])
    F.body.limb([b, c], [(F.R(r[2]), F.R(r[3]), 1.12)], k=0.01)
    return a, b, c


def arm(F, shoulder, elbow, wrist, r=(52, 36, 36, 25), bangles=True, armlet=True):
    a, b, c = F.P(*shoulder), F.P(*elbow), F.P(*wrist)
    if F.detail == 1:
        r = [q * 1.24 for q in r]
    F.body.limb([a, b], [(F.R(r[0]), F.R(r[1]), 1.02)], k=0.025)
    F.body.limb([b, c], [(F.R(r[2]), F.R(r[3]), 1.08)], k=0.008)
    if bangles:
        band(b, c, 0.74, F.R(r[3] * 1.2), F.R(6), count=2 if F.detail == 1 else 1)
    if armlet:
        band(a, b, 0.52, F.R((r[0] + r[1]) / 2 * 1.04), F.R(7), count=2 if F.detail == 1 else 1)
    return a, b, c


def dhoti(F, hip, knee, r, t):
    """The short cloth: a sleeve over the top of the thigh, with its hem."""
    a, b = F.P(*hip), F.P(*knee)
    F.body.capsule(a, a + (b - a) * t, F.R(r * 1.13), F.R(r * 0.98), k=0.004)
    band(a, b, t + 0.06, F.R(r * 0.93), F.R(6), sides=10)


def foot(F, ankle, toe, w, toes=True):
    """ankle, toe: (px, py, depth); w: half width px."""
    a, t = F.P(*ankle), F.P(*toe)
    heel = a + V(0, -0.02, (t[2] - a[2]) * 0.75)
    F.body.capsule(a, heel, F.R(w * 0.8), F.R(w * 0.75), k=0.02)
    F.body.capsule(heel, t, F.R(w * 0.78), F.R(w * 0.55), k=0.02)
    if toes and F.detail == 1:
        d = unit(t - heel)
        side = unit(np.cross(d, V(0, 0, 1) if abs(d[2]) < 0.8 else V(0, 1, 0)))
        for i, x in enumerate((-0.6, -0.2, 0.2, 0.6)):
            bead(t + side * F.R(w * x) + d * F.R(w * 0.42) - V(0, 0, F.R(w * 0.18)), F.R(w * 0.23), 5)


def cloth(F, pts, y0, y1, k=0.008, soft=True):
    if soft:
        pts = spline(list(pts) + [pts[0]], 6 * len(pts))[:-1]
    F.body.slab([(F.P(px, py, 0)[0], F.P(px, py, 0)[2]) for px, py in pts], y0, y1, k=k)


def folds(F, lines, r, lift=0.004):
    for pts in lines:
        F.cord(pts, F.R(r), n=8, flat=0.6, lift=lift)


# ---------------------------------------------------------------- the two door guardians

def dvarapala_left():
    """Viewer's left of the window: right-hand knee raised onto a reclining lion, sword/club upright."""
    F = Figure(3.9, 28, 1482, 300)
    b = F.body
    torso(F, [(560, 325, 56, .22, .10), (592, 318, 130, .22, .13), (625, 312, 158, .22, .15), (690, 300, 138, .23, .17),
              (760, 278, 114, .23, .16), (815, 264, 110, .23, .16), (880, 257, 126, .22, .17), (950, 254, 126, .21, .16),
              (1000, 250, 90, .2, .12)])
    b.ellipsoid(F.P(272, 802, .27), (F.R(94), .12, F.R(62)), k=0.06)            # soft belly
    for px, py in ((188, 618), (445, 628)):
        b.ellipsoid(F.P(px, py, .22), (F.R(56), .12, F.R(50)), k=0.05)
    for px in (262, 368):
        b.ellipsoid(F.P(px, 668, .34), (F.R(62), .065, F.R(42)), k=0.05)
    # stone left behind the figure
    cloth(F, [(190, 470), (270, 440), (430, 450), (520, 560), (548, 700), (548, 820), (480, 900), (380, 930),
              (170, 930), (100, 820), (75, 700), (130, 560)], 0.0, 0.10)          # stone filling behind the arms
    leg(F, (215, 920, .22), (162, 1125, .25), (138, 1385, .22))
    dhoti(F, (215, 920, .22), (162, 1125, .25), 100, 0.55)
    foot(F, (138, 1385, .22), (122, 1455, .40), 42)
    hip, knee, ankle = leg(F, (285, 915, .25), (458, 960, .42), (365, 1135, .46), r=(90, 58, 54, 32))
    foot(F, (365, 1135, .46), (385, 1192, .58), 38)
    dhoti(F, (285, 915, .25), (458, 960, .42), 96, 0.5)
    F.body.capsule(F.P(362, 1150, .42), F.P(300, 1192, .48), F.R(30), F.R(26), k=0.02)
    # flying sash ends
    cloth(F, [(190, 940), (110, 960), (55, 1120), (45, 1360), (120, 1340), (110, 1150), (180, 1040)], 0.02, 0.11)
    cloth(F, [(350, 990), (470, 1000), (505, 1070), (568, 1100), (560, 1225), (500, 1215), (430, 1150), (420, 1060)],
          0.02, 0.10)
    cloth(F, [(205, 955), (360, 975), (355, 1100), (338, 1200), (345, 1285), (235, 1285), (225, 1150),
              (195, 1050)], 0.10, 0.31)                                            # hanging sash
    cloth(F, [(205, 960), (335, 970), (345, 1060), (300, 1120), (300, 1290), (190, 1330), (200, 1100)], 0.0, 0.09)
    # arms: front pair, then the raised back pair
    a1 = arm(F, (190, 625, .24), (112, 775, .27), (82, 715, .40))
    a2 = arm(F, (432, 632, .26), (505, 848, .30), (462, 838, .45), armlet=True)
    a3 = arm(F, (440, 610, .13), (545, 775, .15), (525, 640, .25), r=(46, 34, 34, 26), armlet=False)
    a4 = arm(F, (195, 610, .11), (80, 650, .10), (62, 545, .17), r=(46, 32, 32, 24), armlet=False)
    hand(F.P(82, 718, .38), (-0.2, 0.3, -0.15), (0.6, 0.2, 0.8), "fist", F.R(122), thumb=-1)
    hand(F.P(462, 842, .45), (-0.15, 0.4, 0.9), (-0.3, 1, -0.2), "point", F.R(135), thumb=-1)
    hand(F.P(525, 645, .26), (0.05, 0.1, 1), (-0.25, 1, 0), "open", F.R(165), thumb=1)
    hand(F.P(62, 550, .17), (0.05, 0.1, 1), (0.6, 0.8, 0), "hold", F.R(125), thumb=-1)
    # sword held upright: hilt below the fist, broad blade rising past the shoulder
    blade = [F.P(56, 832, .44), F.P(86, 690, .46), F.P(100, 640, .45), F.P(128, 470, .36), F.P(160, 318, .28)]
    tube(blade, [F.R(r) for r in (24, 22, 30, 36, 27)], sides=6, flat=0.45)
    disc(F.P(96, 648, .45), F.R(34), .03, 8)
    for pts, rr in ((((66, 505, .17), (38, 420, .13), (60, 385, .11)), 17), (((70, 540, .17), (30, 610, .13), (52, 660, .11)), 17),
                    (((66, 480, .17), (68, 390, .14), (100, 345, .12)), 15)):
        tube(spline([F.P(*q) for q in pts], 6), F.R(rr), sides=5, flat=0.6)

    # head and crown
    to, R = head(F.P(322, 474, .30), F.R(79), 0.20, -0.08, 950)
    crown(to, R, F.R(77), 4.55, 0.28, big=True, knob=True)
    ear_discs(to, R, F.R(77), 0.42)

    lion(F, 334, 1308, 108, 1482, lying=True)

    # necklaces, sacred sash, chest band, belt
    F.cord([(262, 560), (285, 605), (325, 618), (368, 600), (385, 565)], F.R(11), n=11)
    F.cord([(232, 578), (260, 640), (322, 662), (388, 638), (412, 588)], F.R(9), n=13)
    F.beads([(236, 590), (268, 650), (322, 672), (382, 650), (408, 598)], F.R(9), 13)
    F.cord([(222, 588), (245, 680), (315, 725), (392, 668), (418, 598)], F.R(7), n=13)
    F.cord([(432, 600), (390, 660), (320, 725), (240, 800), (170, 850), (98, 896)], F.R(17), n=17, flat=0.45)
    F.cord([(432, 622), (395, 682), (325, 752), (245, 830), (180, 875), (105, 915)], F.R(6), n=15)
    F.ribbon([(175, 750), (240, 765), (300, 792), (375, 802)], 24)
    F.beads([(182, 752), (240, 766), (300, 793), (358, 800)], F.R(8), 8, lift=0.03)
    F.ribbon([(135, 858), (230, 880), (330, 868), (375, 850)], 25, th=0.022)
    F.ribbon([(135, 902), (230, 930), (335, 910), (380, 885)], 17)
    F.boss(222, 915, F.R(38), .035)
    for x, y in ((165, 862), (200, 872), (245, 874), (285, 868), (325, 862)):
        F.boss(x, y, F.R(13), .018, 6)
    for s in ((188, 612), (440, 622)):
        F.boss(s[0], s[1], F.R(20), .018, 8)
    F.ribbon([(215, 940), (185, 1000), (135, 1045)], 20)
    F.ribbon([(305, 935), (345, 990), (415, 1005)], 17)
    wound(F, (215, 920, .22), (162, 1125, .25), (138, 1385, .22), (100, 68, 62, 45))
    band(F.P(162, 1125, .25), F.P(138, 1385, .22), 0.92, F.R(43), F.R(9), count=2)
    band(F.P(458, 960, .42), F.P(365, 1135, .46), 0.88, F.R(41), F.R(9), count=2)
    return F


def dvarapala_right():
    """Viewer's right of the window: left-hand knee raised onto an upright lion, sword held before the shoulder."""
    F = Figure(3.9, 12, 1505, 320)
    b = F.body
    torso(F, [(575, 310, 58, .22, .10), (615, 315, 140, .22, .13), (648, 320, 166, .22, .15), (710, 322, 146, .23, .17),
              (780, 328, 122, .23, .16), (835, 336, 124, .23, .16), (900, 348, 144, .22, .17), (965, 356, 144, .21, .16),
              (1015, 365, 105, .2, .12)])
    b.ellipsoid(F.P(335, 825, .27), (F.R(100), .12, F.R(64)), k=0.06)           # soft belly
    for px, py in ((180, 642), (462, 632)):
        b.ellipsoid(F.P(px, py, .22), (F.R(56), .12, F.R(52)), k=0.05)
    for px in (265, 372):
        b.ellipsoid(F.P(px, 685, .34), (F.R(62), .065, F.R(42)), k=0.05)
    cloth(F, [(170, 500), (260, 460), (400, 470), (505, 560), (548, 690), (545, 830), (515, 930), (440, 960),
              (220, 950), (130, 890), (92, 780), (108, 640)], 0.0, 0.10)           # stone filling behind the arms
    leg(F, (415, 930, .22), (422, 1135, .26), (388, 1405, .22), r=(94, 58, 60, 36))
    dhoti(F, (415, 930, .22), (422, 1135, .26), 100, 0.55)
    foot(F, (388, 1405, .22), (380, 1472, .42), 46)
    leg(F, (292, 925, .25), (118, 962, .42), (188, 1140, .46), r=(90, 58, 56, 33))
    dhoti(F, (292, 925, .25), (118, 962, .42), 96, 0.5)
    foot(F, (188, 1140, .46), (185, 1190, .60), 46)
    F.body.capsule(F.P(150, 1185, .50), F.P(255, 1192, .50), F.R(27), F.R(30), k=0.02)
    # cloth behind the standing leg and the loop before it
    cloth(F, [(440, 950), (540, 900), (575, 1030), (515, 1100), (500, 1300), (525, 1430), (455, 1420), (440, 1150)],
          0.02, 0.11)
    cloth(F, [(272, 985), (385, 995), (372, 1090), (335, 1150), (352, 1260), (335, 1345), (290, 1340), (295, 1180),
              (268, 1060)], 0.10, 0.32)                                            # hanging sash
    cloth(F, [(255, 990), (350, 990), (345, 1180), (350, 1360), (300, 1340), (290, 1150)], 0.0, 0.09)
    # arms
    arm(F, (195, 650, .24), (128, 865, .27), (135, 790, .42))
    arm(F, (462, 650, .26), (530, 885, .30), (480, 975, .42))
    arm(F, (460, 625, .12), (562, 775, .14), (540, 645, .24), r=(46, 34, 34, 26), armlet=False)
    arm(F, (185, 625, .12), (75, 775, .13), (100, 640, .24), r=(46, 34, 34, 26), armlet=False)
    hand(F.P(135, 790, .42), (0.1, 0.45, 0.35), (-0.2, 0.3, -1), "fist", F.R(122), thumb=1)
    hand(F.P(480, 975, .43), (-0.9, 0.1, -0.35), (0.1, -1, 0), "rest", F.R(145), thumb=-1)
    hand(F.P(540, 650, .25), (-0.05, 0.1, 1), (-0.4, 1, 0), "hold", F.R(135), thumb=1)
    hand(F.P(100, 645, .24), (-0.08, 0.1, 1), (0.25, 1, 0), "open", F.R(158), thumb=-1)
    for dx in (-30, 0, 30):
        tube([F.P(544 + dx * 0.4, 578, .26), F.P(550 + dx * 0.9, 540, .25), F.P(550 + dx * 1.2, 512, .23)],
             [F.R(20), F.R(16), F.R(5)], sides=5)
    # sword
    disc(F.P(140, 775, .47), F.R(45), .04, 8)
    lathe(F.P(142, 800, .46), (0, 0, 1), (0, 1, 0), [(0, F.R(38)), (F.R(18), F.R(52)), (F.R(40), F.R(36)),
          (F.R(85), F.R(38)), (F.R(105), F.R(50)), (F.R(125), F.R(30))], 8, depth=0.7)
    tube([F.P(141, 690, .46), F.P(137, 520, .45), F.P(137, 400, .42), F.P(137, 325, .40)],
         [F.R(33), F.R(27), F.R(23), F.R(3)], sides=4, flat=0.55)

    to, R = head(F.P(305, 492, .30), F.R(81), -0.11, 0.06, 950)
    crown(to, R, F.R(79), 4.2, -0.12, big=True)
    ear_discs(to, R, F.R(79), 0.45)

    lion(F, 192, 1312, 108, 1505, lying=False)

    F.cord([(262, 578), (280, 618), (315, 632), (350, 615), (362, 580)], F.R(11), n=11)
    F.cord([(230, 590), (258, 652), (315, 678), (385, 648), (412, 600)], F.R(10), n=13)
    F.beads([(228, 604), (262, 668), (316, 692), (384, 664), (418, 608)], F.R(10), 13)
    F.cord([(425, 605), (370, 690), (325, 750), (300, 800), (310, 880), (322, 950)], F.R(13), n=18, flat=0.45)
    F.beads([(318, 690), (310, 730), (302, 790), (308, 850)], F.R(9), 8, lift=0.02)
    F.ribbon([(230, 814), (300, 808), (365, 785), (432, 776)], 23)
    F.beads([(248, 812), (300, 808), (362, 786), (414, 778)], F.R(8), 8, lift=0.03)
    F.ribbon([(208, 880), (290, 928), (380, 918), (478, 862)], 27, th=0.022)
    F.ribbon([(215, 930), (290, 978), (385, 968), (488, 905)], 18)
    F.boss(338, 935, F.R(38), .035)
    for s in ((180, 632), (462, 628)):
        F.boss(s[0], s[1], F.R(21), .018, 8)
    F.boss(493, 745, F.R(36), .03, 8)                       # mask on the armlet
    F.ribbon([(295, 955), (235, 968), (165, 945)], 20)
    F.ribbon([(400, 965), (445, 1030), (470, 1105)], 18)
    wound(F, (415, 930, .22), (422, 1135, .26), (388, 1405, .22), (102, 70, 68, 48))
    band(F.P(422, 1135, .26), F.P(388, 1405, .22), 0.90, F.R(45), F.R(9), count=2)
    band(F.P(118, 962, .42), F.P(188, 1140, .46), 0.86, F.R(42), F.R(9), count=2)
    return F


# ---------------------------------------------------------------- standing deities

def wound(F, hip, knee, ankle, radii):
    """The diagonal cloth bands round the standing leg, thigh to ankle."""
    a, b, c = F.P(*hip), F.P(*knee), F.P(*ankle)
    for p, q, ra, rb, ts in ((a, b, radii[0], radii[1], (0.68, 0.86)), (b, c, radii[2], radii[3], (0.14, 0.34, 0.54, 0.73))):
        for t in ts:
            F.wrap(p, q, t, F.R((ra + (rb - ra) * t) * 1.2), F.R(15), F.R(30))


def pedestal(F, cx, half):
    z = F.P(0, 1000, 0)[2]
    x = F.P(cx, 0, 0)[0]
    lathe((x, 0.2, z), (0, 0, 1), (0, 1, 0), [(0, F.R(half)), (F.R(18), F.R(half)), (F.R(22), F.R(half * 0.82)),
          (F.R(32), F.R(half * 0.82)), (F.R(36), F.R(half * 0.95)), (F.R(48), F.R(half * 0.9))], 14, depth=0.19 / F.R(half))


def deity(slim):
    """Standing, weight on one leg. Drawn on a 1000 px tall sheet (crown tip 0, ground 1000)."""
    F = Figure(2.4, 0, 1000, 200, detail=0.5)
    b = F.body
    k = 0.90 if slim else 1.0
    g = 1.2                                     # girth
    m = -1 if slim else 1                       # the slim one stands on the other leg
    X = lambda dx: 200 + m * dx                 # positive dx: the side of the weight-bearing leg
    torso(F, [(py, c, w * (g if py > 215 else 1), y, d * 1.1) for py, c, w, y, d in [(205, X(-2), 20 * k, .17, .055), (226, X(-2), 68 * k, .17, .07), (248, X(-1), 80 * k, .17, .085),
              (290, X(0), 59 * k, .18, .095), (345, X(6), 36 * k, .17, .07), (385, X(12), 39 * k, .17, .068),
              (430, X(18), 64 * k, .17, .09), (475, X(20), 66 * k, .165, .09), (510, X(20), 44 * k, .16, .065)]], k=0.015)
    for s in (-1, 1):
        b.ellipsoid(F.P(200 + s * 70 * k, 242, .17), (F.R(29 * k), .07, F.R(27)), k=0.025)
        b.ellipsoid(F.P(200 + s * 29 * k, 270, .24), (F.R(31 * k), .035, F.R(22)), k=0.02)
    # weight leg straight, the other relaxed with the knee eased forward and out
    leg(F, (X(32 * k), 455, .17), (X(33), 672, .19), (X(30), 912, .17), r=(43 * k, 28 * k, 29 * k, 17 * k), heavy=g * 1.08)
    leg(F, (X(-14 * k), 460, .18), (X(-38), 668, .27), (X(-50), 905, .19), r=(43 * k, 27 * k, 28 * k, 17 * k), heavy=g * 1.08)
    foot(F, (X(30), 912, .17), (X(36), 948, .30), 21 * k)
    foot(F, (X(-50), 905, .19), (X(-70), 945, .31), 21 * k)
    pedestal(F, 200, 112 * k)
    dhoti(F, (X(32 * k), 455, .17), (X(33), 672, .19), 43 * k * g, 0.78)         # short cloth, hem above the knee
    dhoti(F, (X(-14 * k), 460, .18), (X(-38), 668, .27), 43 * k * g, 0.78)
    cloth(F, [(X(52), 450), (X(96), 500), (X(82), 640), (X(98), 760), (X(62), 740), (X(48), 560)], 0.02, 0.08)
    cloth(F, [(175, 80), (225, 80), (250, 150), (262, 200), (290, 235), (265, 290), (135, 290), (110, 235), (138, 200), (150, 150)], 0.0, 0.03)

    r = (31 * k, 21 * k, 21 * k, 14 * k)
    if not slim:
        arm(F, (X(68), 242, .18), (X(108), 370, .19), (X(78), 440, .27), r=r)          # hand on the hip
        arm(F, (X(-68), 242, .18), (X(-102), 362, .21), (X(-80), 318, .31), r=r)       # blessing hand
        arm(F, (X(62), 232, .10), (X(122), 292, .09), (X(122), 222, .14), r=r, armlet=False)
        arm(F, (X(-62), 232, .10), (X(-122), 292, .09), (X(-122), 222, .14), r=r, armlet=False)
        hand(F.P(X(78), 440, .27), (-0.45 * m, 0.1, -0.9), (-1 * m, -0.2, 0.3), "rest", F.R(60), thumb=m, tris=60)
        hand(F.P(X(-80), 320, .31), (0.05 * m, 0.1, 1), (0, 1, 0), "open", F.R(62), thumb=-m, tris=60)
        for s in (-1, 1):
            hand(F.P(200 + s * 122, 224, .14), (0, 0.1, 1), (-s, 0.6, 0), "hold", F.R(52), thumb=-s, tris=60)
            x = 200 + s * 126
            tube([F.P(x, 190, .15), F.P(x, 150, .14)], F.R(5), sides=4)
            if s * m > 0:
                disc(F.P(x, 143, .14), F.R(21), .016, 8)                   # discus
            else:
                lathe(F.P(x, 165, .14), (0, 0, 1), (0, 1, 0), [(0, F.R(5)), (F.R(14), F.R(17)), (F.R(34), F.R(12)),
                                                               (F.R(48), F.R(3))], 7, depth=0.6)   # conch
    else:
        arm(F, (X(58), 244, .18), (X(92), 372, .18), (X(92), 478, .20), r=r)           # hanging hand
        arm(F, (X(-58), 244, .18), (X(-96), 358, .21), (X(-68), 300, .30), r=r)        # hand holding a bud
        hand(F.P(X(92), 478, .20), (0.05 * m, 0.15, -1), (-1 * m, 0.4, 0), "rest", F.R(60), thumb=m, tris=60)
        hand(F.P(X(-68), 302, .30), (0.3 * m, 0.1, 1), (0.2 * m, 1, 0), "hold", F.R(58), thumb=-m, tris=60)
        tube(spline([F.P(X(-62), 275, .33), F.P(X(-72), 225, .31), F.P(X(-90), 190, .27)], 6), F.R(4.5), sides=4)
        lathe(F.P(X(-92), 196, .27), (-0.3 * m, 0, 1), (0, 1, 0), [(0, F.R(5)), (F.R(12), F.R(14)), (F.R(26), F.R(10)),
                                                                   (F.R(38), F.R(2))], 7)
    hw = F.R(39 if slim else 43)
    to, R = head(F.P(X(-3), 176, .20), hw, -0.10 * m, 0.05 * m, 320, fine=False)
    crown(to, R, hw, 2.8 if slim else 3.0, 0.0, big=False, finial=not slim)
    ear_discs(to, R, hw, 0.36)

    FINE.append(True)                            # everything from here on is jewellery
    C = lambda pts: [(X(dx), y) for dx, y in pts]
    F.cord(C([(-24 * k, 214), (-10, 232), (8, 232), (22 * k, 213)]), F.R(5), n=8)
    F.cord(C([(-38 * k, 222), (-20, 258), (0, 265), (22, 256), (36 * k, 220)]), F.R(4), n=10)
    if slim:
        F.beads(C([(-40 * k, 228), (-22, 264), (0, 273), (24, 262), (39 * k, 227)]), F.R(4.5), 9)
    F.cord(C([(-54 * k, 232), (-20, 290), (12, 340), (30, 380), (48 * k, 405)]), F.R(4.5), n=14)   # sacred thread
    F.cord(C([(-34 * k, 345), (6, 350), (44 * k, 342)]), F.R(7), n=8, flat=0.4)
    F.ribbon(C([(-46 * k, 428), (16, 447), (80 * k, 420)]), 12, n=7)
    F.ribbon(C([(-48 * k, 455), (16, 478), (84 * k, 445)]), 9, n=7)
    F.boss(X(15), 450, F.R(17 * k), .018, 8)
    for a, c, t in (((X(33), 672, .19), (X(30), 912, .17), 0.93), ((X(-38), 668, .27), (X(-50), 905, .19), 0.93)):
        band(F.P(*a), F.P(*c), t, F.R(22 * k), F.R(4.5), count=2)
    FINE.pop()
    return F


BUILD = {"dvarapala_left": dvarapala_left, "dvarapala_right": dvarapala_right,
         "deity_four_arm": lambda: deity(False), "deity_slim": lambda: deity(True)}
FAR_TRIS = 880
TARGET = {"dvarapala_left": 9950, "dvarapala_right": 9950, "deity_four_arm": 3100, "deity_slim": 2900}


def bake(name):
    start = time.time()
    PIECES.clear()
    F = BUILD[name]()
    # the body takes whatever the head, hands and ornaments leave of the budget
    extra = sum(len(f) for _, f, _ in PIECES)
    bv, bf = F.body.mesh(max(TARGET[name] - extra, 700 if name.startswith("deity") else 2000 if name.startswith("passage") else 2500), flat_back=0.0)
    verts, tris, n = [bv], [bf], len(bv)
    for v, f, _ in PIECES:
        verts.append(v)
        tris.append(f + n)
        n += len(v)
    v, f = np.vstack(verts), np.vstack(tris)
    v[:, 1] = np.maximum(v[:, 1], 0.0)
    if name.startswith(("dvarapala", "gate_")):
        v[:, 1] *= 0.9                                  # about 0.6 m deep
    lo, hi = v.min(0), v.max(0)
    size = hi - lo
    norm = lambda p: (p - V((lo[0] + hi[0]) / 2, 0, lo[2])) / size[2]
    far = None
    if name.startswith("deity"):
        kv, kf, n = [bv], [bf], len(bv)
        for pv, pf, small in PIECES:
            if not small:
                kv.append(pv)
                kf.append(pf + n)
                n += len(pv)
        fv, ff = decimate(np.vstack(kv), np.vstack(kf), FAR_TRIS)
        fv[:, 1] = np.maximum(fv[:, 1], 0.0)
        flo, fhi = fv.min(0), fv.max(0)
        fv = lo + (fv - flo) * size / (fhi - flo)          # exactly the near figure's width, depth and height
        far = norm(fv).astype(np.float32), ff.astype(np.int32)
        print(f"{name} far: {len(ff)} triangles")
    v = norm(v)
    print(f"{name}: {len(f)} triangles (body {len(bf)}), size {size.round(3)} m, at h=1 "
          f"w {size[0] / size[2]:.3f} d {hi[1] / size[2]:.3f}, {time.time() - start:.1f} s")
    out = {"verts": v.astype(np.float32), "tris": f.astype(np.int32)}
    if far:
        out["far_verts"], out["far_tris"] = far
    return out


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--part" in args:
        name, path = args[args.index("--part") + 1:][:2]
        np.savez(path, **bake(name))
        return
    if "--one" in args:
        bake(args[args.index("--one") + 1])
        return
    start = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        jobs = {n: subprocess.Popen([bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1",
                                     "--python", __file__, "--", "--part", n, f"{tmp}/{n}.npz"],
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for n in NAMES}
        data = {}
        for name, job in jobs.items():
            log = job.communicate()[0]
            print("\n".join(l for l in log.splitlines() if l.startswith(name)))
            if job.returncode:
                raise RuntimeError(f"{name} failed:\n{log[-3000:]}")
            with np.load(f"{tmp}/{name}.npz") as d:
                data.update({f"{name}_{k}": d[k] for k in d.files})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT, **data)
    print(f"{OUT.name}: {OUT.stat().st_size / 1e6:.2f} MB, {time.time() - start:.1f} s")


if __name__ == "__main__":
    main()
