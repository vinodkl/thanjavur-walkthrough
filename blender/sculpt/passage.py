"""The three great images of the lower passage. Bakes blender/assets/passage.npz:
  Blender -b --factory-startup --python-exit-code 1 --python blender/sculpt/passage.py [-- --one NAME]

INTERPRETATION: no photograph of these was available. South: a standing eight-armed Shiva; west: a
ten-armed dancing Shiva; north: a seated eight-armed goddess. Each is drawn on a sheet 1000 units tall
(ground 1000, crown tip about 0), centre x = 220.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figures as fg
import gate
from figures import V

OUT = Path(__file__).resolve().parent.parent / "assets" / "passage.npz"
C = 220


def lotus_seat(F, z_px, half):
    """A round lotus pedestal from the ground up to z_px."""
    h = 1000 - z_px
    p = F.P(C, 1000, .22)
    fg.lathe(p, (0, 0, 1), (0, 1, 0), [(0, F.R(half)), (F.R(h * .22), F.R(half)), (F.R(h * .3), F.R(half * .82)),
             (F.R(h * .55), F.R(half * .8)), (F.R(h * .8), F.R(half * .97)), (F.R(h), F.R(half * .9))], 16,
             depth=0.2 / F.R(half))
    for x in np.linspace(-half * .85, half * .85, 9):
        fg.disc(F.P(C + x, 1000 - h * .68, .22 + .19 * np.sqrt(1 - (x / half)**2)), F.R(h * .2), F.R(8), 6)


def upper_body(F, hip, female=False, dx=0):
    """Torso from the hips (y = hip) to the neck, head and crown above."""
    c, k = C + dx, 0.88 if female else 1.0
    rows = [(hip - 285, c, 26, .20, .08), (hip - 250, c, 62 * k, .20, .10), (hip - 222, c, 76 * k, .20, .11),
            (hip - 165, c, 57, .21, .12), (hip - 100, c, 42 * k, .20, .09), (hip - 45, c, 46, .20, .09),
            (hip + 5, c, 52, .19, .075), (hip + 35, c, 40, .18, .07)]
    fg.torso(F, rows)
    for s in (-1, 1):
        F.body.ellipsoid(F.P(c + s * 66 * k, hip - 242, .20), (F.R(29), .11, F.R(27)), k=0.04)
        F.body.ellipsoid(F.P(c + s * 29, hip - 208, .29), (F.R(29), .05 if female else .04, F.R(23)), k=0.02)
    if female:
        F.cord([(c - 66, hip - 212), (c, hip - 200), (c + 66, hip - 212)], F.R(17), n=11, flat=0.4)   # breast band


def jewels(F, hip, dx=0):
    c = C + dx
    F.cord([(c - 28, hip - 268), (c - 12, hip - 248), (c + 12, hip - 248), (c + 28, hip - 268)], F.R(5), n=8)
    F.beads([(c - 46, hip - 258), (c - 25, hip - 218), (c, hip - 204), (c + 25, hip - 218), (c + 46, hip - 258)],
            F.R(5), 13)
    F.cord([(c + 55, hip - 250), (c + 20, hip - 185), (c - 8, hip - 120), (c - 40, hip - 20)], F.R(6), n=14, flat=0.45)
    F.ribbon([(c - 45, hip - 110), (c, hip - 100), (c + 45, hip - 112)], 9)
    F.ribbon([(c - 68, hip - 18), (c, hip + 2), (c + 68, hip - 20)], 14, th=0.022)
    F.ribbon([(c - 68, hip + 10), (c, hip + 34), (c + 68, hip + 8)], 9)
    F.boss(c, hip, F.R(13), .016)


def head(F, y, dx=0, tilt=0.0, fierce=False, tall=3.0):
    hw = F.R(38)
    to, R = fg.head(F.P(C + dx, y, .28), hw, tilt, 0.0, 750)
    fg.crown(to, R, hw, tall, 0.0, big=True)
    fg.ear_discs(to, R, hw, 0.40)
    if fierce:
        for s in (-1, 1):
            fg.lathe(to((s * 0.2, 1.02, -0.62)), R @ V(s * 0.2, 0.2, -1), (0, 1, 0), [(0, 0.08 * hw), (0.26 * hw, 0.01 * hw)], 5)


def attribute(F, at, kind):
    """Something held in a back hand; `at` is the hand's (px, py, depth)."""
    px, py, y = at
    p = F.P(px, py - 34, y)
    if kind == "trident":
        fg.tube([F.P(px, py + 70, y), F.P(px, py - 62, y)], F.R(4.5), sides=4)
        for d in (-16, 0, 16):
            fg.tube([F.P(px, py - 58, y), F.P(px + d, py - 76, y), F.P(px + d, py - 104, y)], [F.R(5), F.R(5), F.R(1.5)])
    elif kind == "drum":
        fg.lathe(F.P(px, py - 46, y), (0, 0, 1), (0, 1, 0), [(0, F.R(13)), (F.R(14), F.R(6)), (F.R(28), F.R(13))], 8)
    elif kind == "flame":
        fg.lathe(p, (0, 0, 1), (0, 1, 0), [(0, F.R(9)), (F.R(18), F.R(15)), (F.R(48), F.R(2))], 7, depth=0.6)
    elif kind == "disc":
        fg.disc(F.P(px, py - 46, y), F.R(19), F.R(7), 9)
    elif kind == "conch":
        fg.lathe(p, (0, 0, 1), (0.0, 1, 0), [(0, F.R(4)), (F.R(14), F.R(15)), (F.R(34), F.R(9)), (F.R(46), F.R(2))], 7, depth=0.7)
    elif kind == "sword":
        fg.tube([F.P(px, py - 6, y), F.P(px, py - 70, y), F.P(px, py - 135, y)], [F.R(9), F.R(8), F.R(1.5)], sides=4, flat=0.4)
    elif kind == "bow":
        fg.tube(fg.spline([F.P(px + d, py + e, y) for d, e in ((0, 90), (-22, 40), (-4, 0), (-22, -40), (0, -90))], 11), F.R(5))
    elif kind == "bud":
        fg.lathe(p, (0, 0, 1), (0, 1, 0), [(0, F.R(5)), (F.R(14), F.R(13)), (F.R(34), F.R(2))], 6)


def fan(F, hip, pairs, dx=0):
    """Back arms spread fan-wise: rows of (elbow dx, elbow dy, hand dx, hand dy, right item, left item)."""
    c = C + dx
    for i, (ex, ey, hx, hy, right, left) in enumerate(pairs):
        y = 0.13 - 0.028 * i
        for s, item in ((1, right), (-1, left)):
            sh = (c + s * 68, hip - 245, y)
            el, hd = (c + s * ex, hip + ey, y), (c + s * hx, hip + hy, y + 0.07)
            fg.arm(F, sh, el, hd, r=(21, 15, 15, 11), armlet=i == 0)
            fg.hand(F.P(*hd), (0.1 * s, 0.15, 1), (-0.25 * s, 1, 0), "hold", F.R(50), thumb=s, tris=80)
            attribute(F, hd, item)


def south():
    """Standing Shiva, eight arms, weight on one leg."""
    F = fg.Figure(3.9, 0, 1000, C, detail=1.0)
    hip = 500
    upper_body(F, hip)
    fg.cloth(F, [(120, 170), (220, 110), (320, 170), (370, 330), (335, 520), (300, 640), (140, 640), (105, 520), (70, 330)],
             0.0, 0.055)
    fg.leg(F, (C + 36, hip + 5, .18), (C + 40, 725, .20), (C + 36, 930, .18), r=(32, 25, 28, 17))
    fg.leg(F, (C - 34, hip + 5, .19), (C - 58, 718, .28), (C - 72, 925, .21), r=(32, 24, 27, 17))
    for s, hx, kx in ((1, 36, 40), (-1, -34, -58)):
        fg.dhoti(F, (C + hx, hip + 5, .18), (C + kx, 725 if s > 0 else 718, .24), 33, 0.75)
    fg.foot(F, (C + 36, 930, .18), (C + 44, 965, .33), 20)
    fg.foot(F, (C - 72, 925, .21), (C - 96, 960, .34), 20)
    lotus_seat(F, 962, 150)
    # front pair: blessing hand and hand on the hip
    fg.arm(F, (C - 68, hip - 245, .22), (C - 112, hip - 120, .26), (C - 82, hip - 165, .37), r=(25, 17, 17, 12))
    fg.hand(F.P(C - 82, hip - 162, .38), (0.05, 0.1, 1), (0, 1, 0), "open", F.R(62), thumb=1, tris=170)
    fg.arm(F, (C + 68, hip - 245, .22), (C + 116, hip - 115, .24), (C + 78, hip - 38, .31), r=(25, 17, 17, 12))
    fg.hand(F.P(C + 76, hip - 36, .32), (-0.5, 0.1, -0.85), (-1, -0.2, 0.3), "rest", F.R(60), thumb=1, tris=170)
    fan(F, hip, [(128, -200, 140, -268, "sword", "bow"), (158, -262, 160, -350, "drum", "flame"),
                 (112, -325, 112, -420, "trident", "bud")])
    head(F, hip - 318, tall=3.1)
    jewels(F, hip)
    return F


def west():
    """Dancing Shiva, ten arms, one leg raised across on the other."""
    F = fg.Figure(3.9, 0, 1000, C, detail=1.0)
    hip = 505
    upper_body(F, hip, dx=8)
    fg.cloth(F, [(110, 160), (225, 100), (340, 160), (395, 330), (350, 520), (300, 690), (140, 690), (90, 520), (50, 330)],
             0.0, 0.055)
    fg.leg(F, (C + 40, hip + 8, .18), (C + 78, 700, .24), (C + 30, 895, .18), r=(33, 25, 28, 16))     # bent standing leg
    fg.leg(F, (C - 24, hip + 8, .24), (C - 120, 610, .36), (C - 20, 725, .40), r=(33, 25, 28, 16))    # raised leg
    fg.dhoti(F, (C + 40, hip + 8, .18), (C + 78, 700, .24), 35, 0.6)
    fg.dhoti(F, (C - 24, hip + 8, .24), (C - 120, 610, .36), 35, 0.6)
    fg.foot(F, (C + 30, 895, .18), (C + 2, 918, .32), 21)
    fg.foot(F, (C - 20, 725, .40), (C + 26, 745, .46), 19)
    F.body.ellipsoid(F.P(C + 5, 945, .24), (F.R(75), .15, F.R(28)), k=0.03)                            # the dwarf
    F.body.ellipsoid(F.P(C - 72, 932, .28), (F.R(27), .10, F.R(27)), k=0.02)
    F.body.capsule(F.P(C + 55, 945, .28), F.P(C + 105, 955, .28), F.R(20), F.R(14), k=0.02)
    lotus_seat(F, 965, 160)
    fg.arm(F, (C - 60, hip - 245, .24), (C - 70, hip - 130, .34), (C + 18, hip - 165, .42), r=(26, 18, 18, 12))
    fg.hand(F.P(C + 20, hip - 165, .43), (0.9, 0.1, -0.3), (0, 1, 0), "rest", F.R(64), thumb=1, tris=170)  # arm across
    fg.arm(F, (C + 76, hip - 245, .22), (C + 122, hip - 130, .24), (C + 70, hip - 170, .34), r=(26, 18, 18, 12))
    fg.hand(F.P(C + 70, hip - 168, .35), (0.0, 0.1, 1), (0, 1, 0), "open", F.R(62), thumb=-1, tris=170)
    fan(F, hip, [(122, -205, 150, -250, "sword", "bow"), (162, -268, 188, -325, "drum", "flame"),
                 (150, -335, 165, -420, "trident", "disc"), (92, -365, 98, -470, "conch", "bud")], dx=8)
    head(F, hip - 318, dx=2, tilt=-0.12, tall=2.9)
    jewels(F, hip, dx=8)
    for s in (-1, 1):                                                                                  # flying locks
        for d, e in ((95, -330), (120, -290), (100, -255)):
            fg.tube(fg.spline([F.P(C + 8 + s * 30, hip - 330, .16), F.P(C + 8 + s * d * .6, hip + e - 20, .14),
                               F.P(C + 8 + s * d, hip + e, .13)], 7), np.linspace(F.R(9), F.R(2), 7), sides=4)
    return F


def north():
    """A seated goddess, eight arms, one leg folded and one hanging."""
    F = fg.Figure(3.9, 0, 1000, C, detail=1.0)
    hip = 640
    upper_body(F, hip, female=True)
    fg.cloth(F, [(110, 320), (220, 250), (330, 320), (380, 500), (345, 660), (95, 660), (60, 500)], 0.0, 0.055)
    fg.cloth(F, [(65, 690), (375, 690), (385, 1000), (55, 1000)], 0.0, 0.20, soft=False)              # throne
    fg.leg(F, (C + 40, hip + 10, .24), (C + 92, 740, .40), (C + 72, 905, .34), r=(46, 28, 29, 17))     # hanging leg
    fg.leg(F, (C - 40, hip + 10, .22), (C - 150, 690, .36), (C - 25, 692, .42), r=(46, 28, 28, 16))    # folded leg
    fg.foot(F, (C + 72, 905, .34), (C + 80, 942, .44), 22)
    fg.foot(F, (C - 25, 692, .42), (C + 20, 690, .42), 18)
    lotus_seat(F, 948, 170)
    for x in (-150, 150):
        fg.disc(F.P(C + x, 720, .20), F.R(20), F.R(10), 8)
    fg.arm(F, (C - 60, hip - 245, .22), (C - 105, hip - 125, .28), (C - 74, hip - 160, .38), r=(22, 15, 15, 11))
    fg.hand(F.P(C - 74, hip - 158, .39), (0.05, 0.1, 1), (0, 1, 0), "open", F.R(56), thumb=1, tris=170)
    fg.arm(F, (C + 60, hip - 245, .22), (C + 110, hip - 115, .28), (C + 98, hip + 10, .42), r=(22, 15, 15, 11))
    fg.hand(F.P(C + 98, hip + 12, .43), (0, 0.2, -1), (0, 1, 0), "open", F.R(56), thumb=-1, tris=170)
    fan(F, hip, [(122, -200, 145, -265, "sword", "bow"), (148, -268, 158, -355, "disc", "conch"),
                 (100, -325, 102, -425, "trident", "bud")])
    head(F, hip - 318, tall=2.8)
    jewels(F, hip)
    return F


ALL = {"passage_south": south, "passage_west": west, "passage_north": north}
fg.BUILD.update(ALL)
fg.TARGET.update({n: 8900 for n in ALL})


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [args[args.index("--one") + 1]] if "--one" in args else list(ALL)
    start = time.time()
    data = {}
    if OUT.exists():
        with np.load(OUT) as old:
            data.update({k: old[k] for k in old.files})
    for name in names:
        data.update({f"{name}_{k}": a for k, a in fg.bake(name).items()})
    np.savez_compressed(OUT, **data)
    print(f"{OUT.name}: {time.time() - start:.1f} s")


main()
