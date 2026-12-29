"""The lower passage round the sanctum: chambers, sills, plastered walls and three great sculptures.

Four chambers carry CC0 photographs of Chola mural panels now in the temple museum (Rainer Halama,
Wikimedia Commons), placed for illustration: their original places are not shown. The walls have scripted
textures of worn colour on lime plaster (tools/passage_textures.py) with no invented scenes. All approximate.
"""
import math

from lib.carvings import figures
from lib.geom import Mesh, Solid

from buildings.mahamandapa import floor_slabs
from buildings.vimana import face_box, placer, quad_box

SILL_HEIGHT = 4.0  # clear height of the openings between chambers; unpublished
# On the east side the two sills beside the entrance stand further out, to leave room for the guardians.
EAST_BAYS = ((-8.99, -6.7), (-6.25, -4.4), (-3.9, 3.9), (4.4, 6.05), (6.5, 8.99))
FACES = ("south", "north", "west", "east")


def bays_of(D, face):
    return EAST_BAYS if face == "east" else D.v("lower_ambulatory.chamber_breaks_along_side")


def mural(m, place, width, height, material, u0, u1):
    """One painted panel: a single quad showing the texture from u0 to u1 over its full height."""
    a, b = -width / 2, width / 2
    m.poly([place(a, 0.0, 0.0), place(b, 0.0, 0.0), place(b, 0.0, height), place(a, 0.0, height)], material,
           uv=[(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)])


def floors(ctx):
    """Slabs with open joints over the one-piece floors of the sanctum, its entry, both passages."""
    D = ctx.D
    hi, lo = D.v("lower_ambulatory.half_outer"), D.v("lower_ambulatory.half_inner")
    cell, entry = D.v("sanctum.width") / 2, D.v("sanctum.entry_width") / 2
    ring = [(-hi, hi, -hi, -lo), (-hi, hi, lo, hi), (-hi, -lo, -lo, lo)]  # south, north, west
    for name, building, z, rects in (
            ("sanctum-floor", "vimana", D.v("sanctum.floor_z"),
             [(-cell, cell, -cell, cell), (cell, D.v("ardhamandapa.interior_x_min"), -entry, entry)]),
            ("passage-floor", "lower-ambulatory", D.v("lower_ambulatory.floor_z"),
             ring + [(lo, hi, -lo, -entry), (lo, hi, entry, lo)]),
            ("gallery-floor", "upper-ambulatory", D.v("upper_ambulatory.floor_z"), ring + [(lo, hi, -lo, lo)])):
        part = ctx.part(name, building, "chola", "approximate")
        m = Mesh()
        for seed, (x0, x1, y0, y1) in enumerate(rects):
            floor_slabs(m, x0, x1, y0, y1, z, 41 + seed)
        part.add(m)


# The museum's Chola panels, in the order a visitor walking clockwise from the entrance meets them: the
# chamber numbers in docs/research/history.md (5, 7, 9, 11), read as south, west, west, north.
# (face, chamber bay, texture, width / height of the texture)
SCENES = (("south", 1, "dakshinamurti", 1536 / 1061), ("west", 1, "sundarar", 1536 / 928),
          ("west", 3, "nataraja", 1536 / 1183), ("north", 1, "tripurantaka", 1536 / 914))


def scene(m, place, width, height, material, seed):
    """A painting on the wall, centred on u = 0, z = 0, its outline broken like the edge of old plaster."""
    a, b = width / 2, height / 2
    corners = ((-a, -b), (a, -b), (a, b), (-a, b), (-a, -b))
    ring = []
    for (u0, z0), (u1, z1) in zip(corners, corners[1:]):
        n = round(math.hypot(u1 - u0, z1 - z0) / 0.11)
        for k in range(n):
            u, z = u0 + (u1 - u0) * k / n, z0 + (z1 - z0) * k / n
            pull = 0.06 * (math.sin((len(ring) + seed) * 127.1) * 43758.5453 % 1.0)  # the same on every build
            ring.append((u * (1 - pull / a), z * (1 - pull / b)))
    for p0, p1 in zip(ring, ring[1:] + ring[:1]):
        pts = ((0.0, 0.0), p0, p1)
        m.poly([place(u, 0.0, z) for u, z in pts], material, uv=[(0.5 + u / width, 0.5 + z / height) for u, z in pts])


def reveals(ctx):
    """The openings in the outer wall are cut in the tower's red outdoor stone. Their inner 2 m get a skin
    of the passage's neutral stone, 1.2 cm proud; the outer part, seen from the court, is left as it was."""
    D = ctx.D
    hi = D.v("lower_ambulatory.half_outer")
    m = Mesh()
    for storey in ("lower", "upper"):
        w = D.v(f"vimana_openings.{storey}_width") / 2
        z0, z1 = D.v(f"vimana_openings.{storey}_z")
        for face in D.v("vimana_openings.cardinal"):
            place = placer(face, 0.0, hi, 0.0)
            a, b, c = -w + 0.012, w - 0.012, 2.0
            for pts in (((a, 0, z0), (a, c, z0), (a, c, z1), (a, 0, z1)),  # one side, facing across
                        ((b, c, z0), (b, 0, z0), (b, 0, z1), (b, c, z1)),  # the other
                        ((a, 0, z1 - 0.012), (a, c, z1 - 0.012), (b, c, z1 - 0.012), (b, 0, z1 - 0.012)),
                        ((a, c, z0 + 0.012), (a, 0, z0 + 0.012), (b, 0, z0 + 0.012), (b, c, z0 + 0.012))):
                world = [place(*p) for p in pts]
                # turn each quad to face into the opening
                e1 = [world[1][k] - world[0][k] for k in range(3)]
                e2 = [world[2][k] - world[0][k] for k in range(3)]
                normal = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
                middle = place(0.0, c / 2, (z0 + z1) / 2)
                if sum(normal[k] * (middle[k] - world[0][k]) for k in range(3)) < 0:
                    world.reverse()
                m.poly(world, "hall-granite")
    part = ctx.part("passage-reveals", "lower-ambulatory", "chola", "approximate")
    part.add(m)


def lower_passage(ctx):
    D = ctx.D
    a = "lower_ambulatory"
    hi, lo = D.v(f"{a}.half_outer"), D.v(f"{a}.half_inner")
    floor, ceil = D.v(f"{a}.floor_z"), D.v(f"{a}.ceiling_z")
    jamb = (hi - lo - D.v(f"{a}.sill_opening_width")) / 2
    p = ctx.part("lower-passage-sills", "lower-ambulatory", "chola", "derived")
    s = Solid()
    for face in FACES:
        bays = bays_of(D, face)
        for (_, a0), (a1, _) in zip(bays, bays[1:]):
            for d0, d1 in ((lo, lo + jamb), (hi - jamb, hi)):
                s.add(*face_box(face, a0, a1, d0, d1), floor, ceil, "hall-granite")
            s.add(*face_box(face, a0, a1, lo, hi), floor + SILL_HEIGHT, ceil, "hall-granite")
    p.solid(s)

    paint = ctx.part("lower-passage-paintings", "lower-ambulatory", "chola", "approximate")
    m = Mesh()
    for face in FACES:
        for i, (a0, a1) in enumerate(bays_of(D, face)):
            if i == 2:  # the centre bays hold the great figures, the openings or the entry
                continue
            for wall, limit in (("inner", lo), ("outer", hi - 0.05)):
                b0, b1 = max(a0, -limit) + 0.2, min(a1, limit) - 0.2
                if b1 - b0 < 0.5:
                    continue
                along, z, width = (b0 + b1) / 2, floor + 0.55, b1 - b0
                if wall == "inner":
                    place = placer(face, along, lo + 0.015, z)
                    seen = along  # the panel's centre, counted to a viewer's right
                else:
                    on = placer(face, along, hi - 0.015, z)
                    seen = -along

                    def place(u, v, zz, on=on):
                        return on(-u, -v, zz)

                # each texture covers half a side (9 m); the two halves differ, so nothing repeats along it
                half = 0 if seen < 0 else 1
                first = ((face in ("south", "west")) == (wall == "inner")) == (half == 0)
                u = [(seen + edge + 9.0) / 9.0 - half for edge in (-width / 2, width / 2)]
                mural(m, place, width, 5.3, "mural-wall-a" if first else "mural-wall-b", *u)
                for n, (s_face, bay, name, aspect) in enumerate(SCENES):
                    if wall == "outer" and face == s_face and i == bay:
                        w = min(width - 0.1, 2.3 * aspect)
                        on = placer(face, along, hi - 0.029, floor + 1.9)

                        def front(u, v, zz, on=on):
                            return on(-u, -v, zz)

                        scene(m, front, w, w / aspect, f"mural-chola-{name}", n * 31)
    paint.add(m)

    fig = ctx.part("lower-passage-figures", "lower-ambulatory", "chola", "approximate")
    for face in D.v("vimana_openings.cardinal"):
        m = Mesh()
        place = placer(face, 0.0, lo, floor)
        # collision: the same simple block shapes as before
        for w, depth, z0, z1 in ((2.0, 0.36, 0.0, 0.5), (1.0, 0.30, 0.5, 2.9), (1.6, 0.22, 2.2, 2.9),
                                 (0.6, 0.30, 2.9, 3.8)):
            fig.col.box(*face_box(face, -w / 2, w / 2, lo, lo + depth), floor + z0, floor + z1, "granite")
        quad_box(m, place, -1.05, 1.05, 0.0, 0.38, 0.0, 0.16, "granite-dark")
        quad_box(m, place, -0.92, 0.92, 0.0, 0.32, 0.16, 0.38, "granite-dark")
        quad_box(m, place, -1.0, 1.0, 0.0, 0.36, 0.38, 0.50, "granite-dark")
        name = f"passage_{face}"
        if name not in figures.NAMES:
            name = "deity_four_arm"
        h = min(4.2, 1.9 / figures.WIDTH[name])
        back = placer(face, 0.0, lo + 0.02, floor + 0.5)

        def relief(u, v, z, back=back):
            return back(u, v * 0.55, z)  # carved flatter than modelled, to leave the walking width clear

        figures.add(m, name, relief, h, "gate-guardian")  # paler stone, so it reads against the wall
        # stone frame and arched glory on the wall round the figure
        for side in (-1, 1):
            quad_box(m, place, side * 1.12 - 0.11, side * 1.12 + 0.11, 0.0, 0.16, 0.0, 4.35, "hall-granite")
            quad_box(m, place, side * 1.12 - 0.17, side * 1.12 + 0.17, 0.0, 0.22, 4.35, 4.55, "hall-granite")
        steps = 16
        for k in range(steps):
            t0, t1 = math.pi * k / steps, math.pi * (k + 1) / steps
            ring = [(r * math.cos(t), 4.55 + r * math.sin(t) * 0.9) for r, t in
                    ((1.28, t0), (1.28, t1), (0.98, t1), (0.98, t0))]
            front = [place(u, 0.12, z) for u, z in ring]
            back = [place(u, 0.0, z) for u, z in ring]
            m.poly(front[::-1], "hall-granite")
            m.poly([back[0], back[1], front[1], front[0]], "hall-granite")
            m.poly([front[3], front[2], back[2], back[3]], "hall-granite")
        fig.add(m)


def build(ctx):
    floors(ctx)
    reveals(ctx)
    lower_passage(ctx)
