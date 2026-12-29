"""Plain-data mesh building. Everything is in Blender world coordinates (+X east, +Y north, +Z up).

Solid is a rectilinear CSG: boxes are added and cut in order, then only the faces between filled
and empty space are emitted. That gives closed, outward-facing walls with real openings and no
coplanar faces inside one object.
"""
import math

import numpy as np


class Mesh:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.mats = []
        self.uvs = {}        # face index -> [(u, v), ...], one per corner; faces without an entry have no texture
        self.smooth = set()  # indices of faces shaded smoothly

    def __bool__(self):
        return bool(self.faces)

    def poly(self, pts, mat, uv=None, smooth=False):
        """A face; points run counter-clockwise seen from the side it faces."""
        n = len(self.verts)
        if uv is not None:
            if len(uv) != len(pts):
                raise ValueError("uv needs one pair per corner")
            self.uvs[len(self.faces)] = [(float(u), float(v)) for u, v in uv]
        if smooth:
            self.smooth.add(len(self.faces))
        self.verts.extend(tuple(float(c) for c in p) for p in pts)
        self.faces.append(tuple(range(n, n + len(pts))))
        self.mats.append(mat)

    def indexed(self, verts, faces, mat, smooth=True):
        """Adds a surface whose faces share vertices, so that smooth shading works across them."""
        n, f = len(self.verts), len(self.faces)
        self.verts.extend(tuple(float(c) for c in p) for p in verts)
        self.faces.extend(tuple(int(i) + n for i in face) for face in faces)
        self.mats.extend([mat] * len(faces))
        if smooth:
            self.smooth.update(range(f, len(self.faces)))

    def extend(self, other):
        n, f = len(self.verts), len(self.faces)
        self.uvs.update((i + f, uv) for i, uv in other.uvs.items())
        self.smooth.update(i + f for i in other.smooth)
        self.verts.extend(other.verts)
        self.faces.extend(tuple(i + n for i in f) for f in other.faces)
        self.mats.extend(other.mats)

    def loft(self, lower, z0, upper, z1, mat, inward=False):
        """Side faces between two rings of equal length, both counter-clockwise seen from above."""
        n = len(lower)
        for i in range(n):
            j = (i + 1) % n
            q = [(*lower[i], z0), (*lower[j], z0), (*upper[j], z1), (*upper[i], z1)]
            self.poly(q[::-1] if inward else q, mat)

    def cap(self, ring, z, mat, up=True):
        pts = [(x, y, z) for x, y in ring]
        self.poly(pts if up else pts[::-1], mat)

    def prism(self, ring, z0, z1, mat, top=None):
        """A closed extrusion (or frustum when `top` is another ring)."""
        top = top or ring
        self.loft(ring, z0, top, z1, mat)
        self.cap(top, z1, mat)
        self.cap(ring, z0, mat, up=False)

    def box(self, x0, x1, y0, y1, z0, z1, mat):
        self.prism(rect(x0, x1, y0, y1), z0, z1, mat)

    def cylinder(self, cx, cy, r, z0, z1, mat, n=12, r_top=None, phase=0.0):
        self.prism(circle(cx, cy, r, n, phase), z0, z1, mat, circle(cx, cy, r if r_top is None else r_top, n, phase))

    def revolve(self, cx, cy, profile, mat, n=16, phase=0.0):
        """profile = [(z, radius), ...] rising in z; capped at both ends."""
        rings = [(circle(cx, cy, max(r, 0.01), n, phase), z) for z, r in profile]
        for (a, za), (b, zb) in zip(rings, rings[1:]):
            self.loft(a, za, b, zb, mat)
        self.cap(rings[0][0], rings[0][1], mat, up=False)
        self.cap(rings[-1][0], rings[-1][1], mat)

    def ramp(self, x0, x1, y0, y1, axis, za, zb, mat, base=None):
        """Sloping block: top is at za on the low-coordinate end of `axis`, zb on the high end."""
        base = min(za, zb) - 0.12 if base is None else base
        ring = rect(x0, x1, y0, y1)
        zs = [(za if (p[0] if axis == "x" else p[1]) == (x0 if axis == "x" else y0) else zb) for p in ring]
        top = [(*p, z) for p, z in zip(ring, zs)]
        bot = [(*p, base) for p in ring]
        self.poly(top, mat)
        self.poly(bot[::-1], mat)
        for i in range(4):
            j = (i + 1) % 4
            self.poly([bot[i], bot[j], top[j], top[i]], mat)


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle(cx, cy, r, n, phase=0.0):
    return [(cx + r * math.cos(phase + 2 * math.pi * i / n), cy + r * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)]


class Solid:
    def __init__(self):
        self.ops = []
        self.names = []

    def add(self, x0, x1, y0, y1, z0, z1, mat):
        if mat not in self.names:
            self.names.append(mat)
        self._op((x0, x1, y0, y1, z0, z1), self.names.index(mat) + 1)
        return self

    def cut(self, x0, x1, y0, y1, z0, z1):
        self._op((x0, x1, y0, y1, z0, z1), 0)
        return self

    def _op(self, b, value):
        b = tuple(round(float(c), 4) for c in b)
        if b[1] > b[0] and b[3] > b[2] and b[5] > b[4]:
            self.ops.append((b, value))

    def mesh(self):
        out = Mesh()
        if not self.ops:
            return out
        coords = [np.unique([c for b, _ in self.ops for c in b[2 * a:2 * a + 2]]) for a in range(3)]
        grid = np.zeros([len(c) - 1 for c in coords], np.int8)
        for b, value in self.ops:
            sl = tuple(slice(*np.searchsorted(coords[a], b[2 * a:2 * a + 2])) for a in range(3))
            grid[sl] = value
        for axis in range(3):
            u, v = (axis + 1) % 3, (axis + 2) % 3
            g = np.transpose(grid, (axis, u, v))
            padded = np.zeros((g.shape[0] + 2,) + g.shape[1:], np.int8)
            padded[1:-1] = g
            for sign in (1, -1):
                neighbour = padded[2:] if sign > 0 else padded[:-2]
                faces = np.where(neighbour == 0, g, 0)
                for layer in np.nonzero(faces.any(axis=(1, 2)))[0]:
                    plane = coords[axis][layer + (1 if sign > 0 else 0)]
                    for i0, i1, j0, j1, m in merge(faces[layer]):
                        corners = [(i0, j0), (i1, j0), (i1, j1), (i0, j1)]
                        pts = []
                        for i, j in corners if sign > 0 else corners[::-1]:
                            p = [0.0, 0.0, 0.0]
                            p[axis], p[u], p[v] = plane, coords[u][i], coords[v][j]
                            pts.append(p)
                        out.poly(pts, self.names[m - 1])
        return out


def merge(cells):
    """Greedy rectangles over a 2-D array of material ids (0 = nothing)."""
    cells = cells.tolist()
    rows, cols = len(cells), len(cells[0])
    for i in range(rows):
        row = cells[i]
        j = 0
        while j < cols:
            m = row[j]
            if not m:
                j += 1
                continue
            j1 = j + 1
            while j1 < cols and row[j1] == m:
                j1 += 1
            i1 = i + 1
            while i1 < rows and all(c == m for c in cells[i1][j:j1]):
                cells[i1][j:j1] = [0] * (j1 - j)
                i1 += 1
            yield i, i1, j, j1, m
            j = j1
