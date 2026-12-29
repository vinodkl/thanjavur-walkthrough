"""The upper passage: 81 carved dance panels and 27 blank blocks round the inner wall, with their framing.

The layout (clockwise from beside the east entrance) is from Venkataraman; every size here is approximate.
"""
from lib.carvings import figures
from lib.geom import Mesh

from buildings.vimana import dancer, face_box, placer, quad_box

FRAME = "granite"
BEAM_SPACING = 1.8


def karanas(ctx):
    D = ctx.D
    a = "upper_ambulatory"
    half, outer = D.v(f"{a}.half_inner"), D.v(f"{a}.half_outer")
    ceil = D.v(f"{a}.ceiling_z")
    z0, z1 = D.v(f"{a}.karana_band_z")
    carved, blank = D.v(f"{a}.karana_panels_carved"), D.v(f"{a}.karana_panels_blank")
    p = ctx.part("karana-panels", "karana-panel", "chola", "approximate")
    # One walk round the inner wall from the east entrance: south wing of the east face, south, west
    # (81 carved, ending at the north-west corner), then north and the north wing of the east (27 blank).
    # Runs are (face, start, direction, length, panels); the spacing differs between the two groups.
    runs = [("east", 0.0, -1, half, 16), ("south", half, -1, half * 2, 33), ("west", -half, 1, half * 2, 32),
            ("north", -half, 1, half * 2, 18), ("east", half, -1, half, 9)]
    if sum(r[4] for r in runs[:3]) != carved or sum(r[4] for r in runs[3:]) != blank:
        raise ValueError("karana panel runs do not match the carved and blank counts")
    karana = getattr(figures, "karana", None)
    m = Mesh()
    i = 0
    for face, origin, direction, length, count in runs:
        pitch = length / count
        width = pitch - 0.05
        for k in range(count):
            along = origin + direction * (k + 0.5) * pitch
            place = placer(face, along, half, z0)
            if i < carved:
                quad_box(m, place, -width / 2, width / 2, 0.0, 0.02, 0.0, z1 - z0, "granite-dark")
                if karana:
                    karana(m, i, placer(face, along, half + 0.02, z0 + 0.02), z1 - z0 - 0.08, FRAME)
                else:
                    dancer(m, place, 0.0, 0.03, 0.98, 1 if (i * 7) % 3 else -1)
            else:
                quad_box(m, place, -width / 2, width / 2, 0.0, 0.04 + 0.012 * (i % 3), 0.0, z1 - z0, FRAME)
            i += 1
        # little pilasters between the panels
        for k in range(count + 1):
            step = min(max(k * pitch, 0.03), length - 0.03)
            place = placer(face, origin + direction * step, half, z0)
            quad_box(m, place, -0.018, 0.018, 0.0, 0.075, 0.0, z1 - z0 - 0.09, FRAME)
            quad_box(m, place, -0.028, 0.028, 0.0, 0.095, z1 - z0 - 0.09, z1 - z0, FRAME)

    # continuous mouldings under and over the band; south and north run through the corners
    for face in ("south", "north", "west", "east"):
        for d, lo_z, hi_z in ((0.16, z0 - 0.30, z0 - 0.14), (0.11, z0 - 0.14, z0), (0.12, z1, z1 + 0.14),
                              (0.18, z1 + 0.14, z1 + 0.24), (0.09, z1 + 0.24, z1 + 0.34)):
            end = half + d if face in ("south", "north") else half
            m.box(*face_box(face, -end, end, half, half + d), lo_z, hi_z, FRAME)
        # ceiling lintels across the passage
        n = int(2 * half / BEAM_SPACING)
        for k in range(n + 1):
            along = -half + 0.4 + k * (2 * half - 0.8) / n
            m.box(*face_box(face, along - 0.16, along + 0.16, half, outer), ceil - 0.26, ceil + 0.01, FRAME)
    p.add(m)


def build(ctx):
    karanas(ctx)
