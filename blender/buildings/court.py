"""Courtyard furniture on the axis: raised platform, Nandi and its pavilion, mast, altar, dais."""
from lib.geom import Mesh, Solid
from lib.shapes import nandi, stepped_platform

PLINTH_BULL = 0.3  # the bull's own slab above the pavilion floor


def build(ctx):
    D = ctx.D

    def bounds(path):
        return [D.v(f"{path}.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]

    top = D.v("site.raised_platform.top_z")
    p = ctx.part("raised-platform", "raised-platform", "unknown", "approximate")
    path = D.v("site.paving.path_width") / 2
    stepped_platform(p, *bounds("site.raised_platform"), top, "brick", strip=(path, "granite"))

    p = ctx.part("kuravanji-platform", "kuravanji-platform", "maratha", "approximate")
    stepped_platform(p, *bounds("site.kuravanji_platform"), D.v("site.kuravanji_platform.top_z"), "granite", steps=4, tread=0.3)

    x0, x1, y0, y1 = bounds("nandi_mandapa")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    floor = D.v("nandi_mandapa.floor_z")
    outer_top, centre_top = D.v("nandi_mandapa.outer_roof_top_z"), D.v("nandi_mandapa.centre_roof_top_z")
    offs, side = D.v("nandi_mandapa.pillar_grid_xy_offsets"), D.v("nandi_mandapa.pillar_side") / 2
    p = ctx.part("nandi-mandapa", "nandi-mandapa", "nayaka", "approximate")
    s = Solid()
    s.add(x0 + 0.25, x1 - 0.25, y0 + 0.25, y1 - 0.25, 0, floor - 0.3, "granite")
    s.add(x0, x1, y0, y1, 0, 0.9, "granite")
    s.add(x0, x1, y0, y1, floor - 0.3, floor, "granite")
    under = outer_top - 1.0
    for ox in offs:
        for oy in offs:
            s.add(cx + ox - side, cx + ox + side, cy + oy - side, cy + oy + side, floor, under, "granite")
            s.add(cx + ox - side * 1.5, cx + ox + side * 1.5, cy + oy - side * 1.5, cy + oy + side * 1.5, under - 0.4, under, "granite")
    s.add(x0, x1, y0, y1, under, outer_top, "stucco")
    inner = offs[2] + side  # the raised centre bay
    s.cut(cx - inner, cx + inner, cy - inner, cy + inner, under, outer_top)
    s.add(cx - inner - 0.6, cx + inner + 0.6, cy - inner - 0.6, cy + inner + 0.6, outer_top, centre_top, "stucco")
    s.cut(cx - inner, cx + inner, cy - inner, cy + inner, outer_top, centre_top - 0.4)
    p.solid(s)

    p = ctx.part("nandi", "nandi", "nayaka", "approximate")
    m = Mesh()
    bx, by = D.v("nandi.centre_x"), D.v("nandi.centre_y")
    length, width, height = D.v("nandi.length"), D.v("nandi.width"), D.v("nandi.height")
    z = D.v("nandi.plinth_z")
    m.box(bx - length / 2 - 0.15, bx + length / 2 + 0.15, by - width / 2 - 0.15, by + width / 2 + 0.15, z, z + PLINTH_BULL, "granite")
    nandi(m, bx, by, z + PLINTH_BULL, length, width, height, "-x", "granite-dark")
    p.add(m, col=True)

    p = ctx.part("flagpole", "flagpole", "maratha", "approximate")
    fx, fy = D.v("flagpole.x"), D.v("flagpole.y")
    half, bh = D.v("flagpole.base_side") / 2, D.v("flagpole.base_height")
    p.box(fx - half, fx + half, fy - half, fy + half, top, top + bh * 0.3, "granite")
    p.box(fx - half * 0.7, fx + half * 0.7, fy - half * 0.7, fy + half * 0.7, top + bh * 0.3, top + bh, "granite")
    m = Mesh()
    r, h = D.v("flagpole.shaft_diameter") / 2, D.v("flagpole.height")
    m.cylinder(fx, fy, r, top + bh, top + h - 0.6, "gilded", n=10)
    m.box(fx - 0.05, fx + 0.05, fy - 0.9, fy + 0.9, top + h - 1.0, top + h - 0.55, "gilded")
    m.revolve(fx, fy, [(top + h - 0.6, r), (top + h - 0.3, r * 2), (top + h, 0.02)], "gilded", n=8)
    p.add(m, col=True)

    p = ctx.part("bali-pitha", "bali-pitha", "unknown", "approximate")
    ax, ay, half, h = D.v("bali_pitha.x"), D.v("bali_pitha.y"), D.v("bali_pitha.side") / 2, D.v("bali_pitha.height")
    p.box(ax - half, ax + half, ay - half, ay + half, top, top + h * 0.6, "granite")
    p.box(ax - half * 0.6, ax + half * 0.6, ay - half * 0.6, ay + half * 0.6, top + h * 0.6, top + h, "granite")
