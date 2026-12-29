"""Ground, paving, lawns, moat, canal and causeway. One closed rectilinear solid, so nothing z-fights."""
from lib.geom import Solid

EDGE = (-1500.0, 1600.0, -1500.0, 1600.0)  # flat land well past the site, so no edge shows on the horizon
MOAT_NORTH = 360.0  # the east and west moats are not modelled beyond the fort wall
SKIN = -0.2  # depth of the surface layer that carries the paving material


def build(ctx):
    D = ctx.D
    p = ctx.part("ground", "ground", "unknown", "approximate")
    s = Solid()
    x0, x1, y0, y1 = EDGE
    s.add(x0, x1, y0, y1, -6, 0, "sand")

    def cover(ax0, ax1, ay0, ay1, mat):
        s.add(ax0, ax1, ay0, ay1, SKIN, 0, mat)

    def bounds(path):
        return [D.v(f"{path}.{k}") for k in ("x_min", "x_max", "y_min", "y_max")]

    cover(*bounds("enclosure"), "brick")
    for lawn in ("lawn_north", "lawn_south"):
        cover(*bounds(f"site.paving.{lawn}"), "grass")
    gap0, gap1 = D.v("space_between_gopurams.x_min"), D.v("space_between_gopurams.x_max")
    lane = D.v("space_between_gopurams.lane_width_west_end")
    cover(gap0, gap1, -lane - 4, -4, "grass")
    cover(gap0, gap1, 4, lane + 4, "grass")
    # axial flags, from the porch stair to the causeway
    half = D.v("site.paving.path_width") / 2
    cover(D.v("mukhamandapa_porch.front_stair.x_bottom") - 1, D.v("moat.causeway.x_min"), -half, half, "granite")
    half = D.v("space_between_gopurams.approach_path_width") / 2
    cover(gap0, gap1, -half, half, "granite")

    depth = -D.v("moat.depth")
    water = D.v("moat.south_canal.water_z")
    north, south = D.v("moat.south_canal.y_north_bank"), D.v("moat.south_canal.y_south_bank")
    east0, east1 = D.v("moat.east.x_min"), D.v("moat.east.x_max")
    west0, west1 = D.v("moat.west.x_min"), D.v("moat.west.x_max")
    pools = [(x0, x1, south, north), (east0, east1, north, MOAT_NORTH), (west0, west1, north, MOAT_NORTH)]
    for a, b, c, d in pools:
        s.cut(a, b, c, d, depth, 0)
    for a, b, c, d in pools:
        s.add(a, b, c, d, depth, water, "water")
    cy = D.v("maratha_entrance.centre_y")
    w = D.v("moat.causeway.width") / 2
    s.add(east0, east1, cy - w, cy + w, -6, 0, "sand")
    cover(D.v("moat.causeway.x_min"), D.v("moat.causeway.x_max"), cy - w, cy + w, "granite")
    p.solid(s)
