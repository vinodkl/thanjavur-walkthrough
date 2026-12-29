"""A Part is one tagged building piece: a visible mesh and, separately, its collision mesh."""
from .geom import Mesh, Solid

ERAS = ("chola", "pandya", "nayaka", "maratha", "modern", "unknown")
CONFIDENCE = ("measured", "derived", "approximate")


class Part:
    def __init__(self, name, part, era, confidence):
        if era not in ERAS or confidence not in CONFIDENCE:
            raise ValueError(f"{name}: bad tags {era}/{confidence}")
        self.name, self.part, self.era, self.confidence = name, part, era, confidence
        self.vis = Mesh()
        self.col = Mesh()
        self.bounds = Mesh()  # invisible limits: block the visitor, never hide markers

    def solid(self, solid: Solid, vis=True, col=True):
        mesh = solid.mesh()
        if vis:
            self.vis.extend(mesh)
        if col:
            self.col.extend(mesh)

    def add(self, mesh: Mesh, vis=True, col=False):
        if vis:
            self.vis.extend(mesh)
        if col:
            self.col.extend(mesh)

    def box(self, x0, x1, y0, y1, z0, z1, mat, col=True, vis=True):
        m = Mesh()
        m.box(x0, x1, y0, y1, z0, z1, mat)
        self.add(m, vis=vis, col=col)

    def rail(self, x0, x1, y0, y1, z0, height=1.3):
        """Invisible guard along a drop or a site limit."""
        self.bounds.box(x0, x1, y0, y1, z0, z0 + height, "granite")


class Context:
    def __init__(self, dims):
        self.D = dims
        self.parts = {}

    def part(self, name, part, era, confidence) -> Part:
        if name in self.parts:
            raise ValueError(f"duplicate part name {name}")
        self.parts[name] = Part(name, part, era, confidence)
        return self.parts[name]
