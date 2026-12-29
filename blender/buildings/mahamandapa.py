"""The great hall (two chambers) with its grid of pillars."""
from lib.geom import Solid

PARAPET = 0.6
PILASTER_STEP = 2.6


def build(ctx):
    D = ctx.D
    m = "mahamandapa"
    x0, x1 = D.v(f"{m}.x_min"), D.v(f"{m}.x_max")
    half, floor = D.v(f"{m}.half_width_wall"), D.v(f"{m}.floor_z")
    cornice, parapet = D.v(f"{m}.cornice_z"), D.v(f"{m}.front_parapet_top_z")
    door_w, door_h = D.v(f"{m}.east_door_width") / 2, D.v(f"{m}.east_door_height")
    inner_w, inner_h = D.v(f"{m}.inner_door_width") / 2, D.v(f"{m}.inner_door_height")
    west_w = D.v("ardhamandapa.east_door_width") / 2
    west_h = D.v("ardhamandapa.east_door_height")
    main = [D.v(f"{m}.main_hall.{k}") for k in ("x_min", "x_max", "y_min", "y_max", "ceiling_z")]
    east = [D.v(f"{m}.east_hall.{k}") for k in ("x_min", "x_max", "y_min", "y_max", "ceiling_z")]

    p = ctx.part("mahamandapa-walls", "mahamandapa", "chola", "approximate")
    s = Solid()
    s.add(x0, x1, -half, half, floor, cornice, "granite")
    y = x0 + 0.8
    while y < x1 - 1.0:  # pilasters down the long sides
        s.add(y, y + 0.5, -half - 0.15, half + 0.15, floor, cornice - 0.6, "granite")
        y += PILASTER_STEP
    s.add(x0, x1, -half - 0.45, half + 0.45, cornice - 0.6, cornice, "granite")
    for hx0, hx1, hy0, hy1, ceiling in (main, east):
        s.cut(hx0, hx1, hy0, hy1, floor, ceiling)
    s.cut(x0 - 0.01, main[0], -west_w, west_w, floor, floor + west_h)
    s.cut(main[1], east[0], -inner_w, inner_w, floor, floor + inner_h)
    s.cut(east[1], x1 + 0.01, -door_w, door_w, floor, floor + door_h)
    # front parapet over the eastern chamber
    s.add(east[0], x1, -half, half, cornice, parapet, "stucco")
    s.cut(east[0] + PARAPET, x1 - PARAPET, -half + PARAPET, half - PARAPET, cornice, parapet)
    p.solid(s)

    q = ctx.part("mahamandapa-pillars", "mahamandapa", "chola", "approximate")
    side = D.v(f"{m}.main_hall.pillar_side") / 2
    s = Solid()
    for hall, spec in (("main_hall", main), ("east_hall", east)):
        ceiling = spec[4]
        for x in D.v(f"{m}.{hall}.pillar_x"):
            for y in D.v(f"{m}.{hall}.pillar_y"):
                s.add(x - side * 1.25, x + side * 1.25, y - side * 1.25, y + side * 1.25, floor, floor + 0.45, "granite")
                s.add(x - side, x + side, y - side, y + side, floor, ceiling, "granite")
                s.add(x - side * 1.7, x + side * 1.7, y - side, y + side, ceiling - 0.45, ceiling, "granite")
                s.add(x - side, x + side, y - side * 1.7, y + side * 1.7, ceiling - 0.45, ceiling, "granite")
    q.solid(s)
