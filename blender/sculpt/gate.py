"""The Rajarajan gate's two monolithic guardians and the small stucco figures of the gate tiers.
Bakes blender/assets/gate.npz:
  Blender -b --factory-startup --python-exit-code 1 --python blender/sculpt/gate.py [-- --one NAME]

Poses are written in the pixel coordinates of two crops (look-only) of the CC BY-SA photo of the gate by
KARTY JazZ (reference/downloads/step4/figures/gate_pair.jpg): left crop 754 x 1300, right crop 768 x 1300.
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figures as fg
from figures import V

OUT = Path(__file__).resolve().parent.parent / "assets" / "gate.npz"


def club(F, top, foot, r):
    """The great club the raised foot rests on, with the python coiled round it swallowing an elephant."""
    a, b = F.P(*top), F.P(*foot)
    F.body.capsule(a, b, F.R(r * 0.72), F.R(r), k=0.015)
    F.body.ellipsoid(a, (F.R(r * 1.15), F.R(r), F.R(r * 0.55)), k=0.02)
    F.body.ellipsoid(b + V(0, 0, F.R(30)), (F.R(r * 1.35), F.R(r * 1.1), F.R(38)), k=0.02)
    t = np.linspace(0, 1, 26)
    ang = t * 4.6 * np.pi
    c = a + (b - a) * (0.18 + 0.62 * t)[:, None]
    rad = F.R(r) * (0.72 + 0.28 * (0.18 + 0.62 * t)) + F.R(8)
    path = c + np.stack([np.cos(ang) * rad, np.sin(ang) * rad, 0 * t], 1)
    path[:, 1] = np.maximum(path[:, 1], 0.03)
    fg.tube(path, np.linspace(F.R(9), F.R(19), 26), sides=4)
    head = path[-1]
    fg.lathe(head, (b - a) * -1 + V(0.3, 0, 0), (0, 1, 0), [(0, F.R(19)), (F.R(20), F.R(28)), (F.R(46), F.R(14))], 6)
    e = b + V(-F.R(r * 0.7), F.R(r * 0.8), F.R(95))                    # the elephant's head and trunk
    fg.bead(e, F.R(30), 6)
    for s in (-1, 1):
        fg.disc(e + V(s * F.R(32), 0, F.R(4)), F.R(20), F.R(6), 6)
    fg.tube([e + V(0, F.R(20), 0), e + V(F.R(-6), F.R(34), F.R(-30)), e + V(F.R(-24), F.R(30), F.R(-55))],
            [F.R(14), F.R(9), F.R(5)], sides=4)


def fierce_head(F, px, py, hw_px, tilt, yaw, crown_h, lean):
    hw = F.R(hw_px)
    to, R = fg.head(F.P(px, py, .30), hw, tilt, yaw, 1000)
    fg.crown(to, R, hw, crown_h, lean, big=True)
    fg.ear_discs(to, R, hw, 0.40)
    for s in (-1, 1):
        fg.bead(to((s * 0.43, 0.93, 0.02)), 0.12 * hw, 6)                        # bulging eyes
        fg.lathe(to((s * 0.22, 1.02, -0.62)), R @ V(s * 0.25, 0.25, -1), (0, 1, 0),
                 [(0, 0.085 * hw), (0.30 * hw, 0.01 * hw)], 5)                  # fangs
        fg.tube([to((s * 0.05, 1.04, -0.47)), to((s * 0.32, 1.03, -0.52)), to((s * 0.58, 0.82, -0.40))],
                [0.07 * hw, 0.055 * hw, 0.015 * hw], sides=4)                   # moustache


def dress(F, chest, waist, hips):
    """Necklaces, sacred thread, chest band and broad hip bands: points in photo pixels."""
    (cx, cy), (wx, wy), (hx, hy) = chest, waist, hips
    F.cord([(cx - 60, cy - 55), (cx - 30, cy - 18), (cx, cy - 8), (cx + 32, cy - 20), (cx + 60, cy - 55)], F.R(10), n=11)
    F.beads([(cx - 90, cy - 45), (cx - 55, cy + 18), (cx, cy + 36), (cx + 55, cy + 16), (cx + 90, cy - 45)], F.R(10), 13)
    F.cord([(cx + 100, cy - 40), (cx + 40, cy + 40), (wx - 5, wy - 10), (hx - 60, hy - 20)], F.R(12), n=16, flat=0.45)
    F.ribbon([(wx - 100, wy), (wx, wy + 14), (wx + 100, wy - 6)], 17)
    F.ribbon([(hx - 130, hy - 45), (hx, hy), (hx + 120, hy - 50)], 24, th=0.022)
    F.ribbon([(hx - 130, hy), (hx, hy + 45), (hx + 120, hy - 5)], 15)
    F.boss(hx, hy - 5, F.R(36), .032)


def gate_left():
    """Viewer's left of the doorway: the right-hand leg raised across onto the club."""
    F = fg.Figure(3.9, 25, 1275, 360)
    b = F.body
    fg.torso(F, [(420, 372, 50, .22, .10), (462, 370, 120, .22, .13), (500, 368, 148, .22, .15), (560, 352, 118, .23, .16),
                 (620, 335, 98, .23, .15), (665, 322, 100, .22, .15), (730, 300, 118, .22, .16), (790, 290, 112, .2, .15),
                 (830, 285, 80, .2, .11)])
    b.ellipsoid(F.P(345, 622, .27), (F.R(80), .11, F.R(55)), k=0.06)
    for px in (255, 490):
        b.ellipsoid(F.P(px, 488, .22), (F.R(54), .12, F.R(50)), k=0.05)
    for px in (312, 418):
        b.ellipsoid(F.P(px, 520, .33), (F.R(60), .06, F.R(40)), k=0.05)
    fg.cloth(F, [(230, 400), (320, 300), (450, 300), (530, 420), (650, 500), (610, 640), (540, 700), (540, 940),
                 (420, 930), (320, 800), (190, 720), (110, 560), (140, 450)], 0.0, 0.09)
    fg.leg(F, (245, 770, .22), (228, 985, .26), (232, 1175, .22), r=(84, 52, 54, 32))
    fg.foot(F, (232, 1175, .22), (285, 1240, .40), 44)
    fg.leg(F, (250, 735, .28), (428, 752, .46), (482, 905, .46), r=(86, 56, 50, 30))
    fg.dhoti(F, (245, 770, .22), (228, 985, .26), 92, 0.5)
    fg.dhoti(F, (250, 735, .28), (428, 752, .46), 92, 0.55)
    fg.foot(F, (482, 905, .46), (548, 958, .52), 40)
    club(F, (545, 990, .30), (545, 1262, .30), 62)
    fg.cloth(F, [(175, 820), (265, 830), (250, 960), (205, 1050), (135, 1075), (170, 940)], 0.08, 0.30)
    fg.cloth(F, [(290, 800), (390, 815), (375, 920), (345, 1010), (300, 1000), (310, 900)], 0.06, 0.24)
    fg.arm(F, (258, 480, .24), (88, 492, .28), (103, 385, .34), r=(48, 33, 33, 23))
    fg.arm(F, (505, 492, .28), (556, 575, .42), (500, 612, .50), r=(48, 33, 33, 23))
    fg.arm(F, (505, 470, .12), (668, 555, .14), (615, 455, .24), r=(42, 31, 31, 23), armlet=False)
    fg.arm(F, (260, 505, .14), (175, 672, .14), (135, 615, .30), r=(42, 31, 31, 23), armlet=False)
    fg.hand(F.P(103, 388, .35), (-0.15, 0.2, 1), (0.4, 1, 0), "hold", F.R(115), thumb=-1)
    fg.hand(F.P(498, 616, .51), (-0.35, 0.1, -1), (0, 1, -0.1), "rest", F.R(118), thumb=1)
    fg.hand(F.P(615, 458, .25), (-0.05, 0.1, 1), (-0.25, 1, 0), "open", F.R(135), thumb=1)
    fg.hand(F.P(138, 618, .31), (0.0, 0.25, 1), (0.6, 0.8, 0), "point", F.R(105), thumb=-1)
    fg.lathe(F.P(132, 600, .34), (-0.05, 0, 1), (0, 1, 0), [(0, F.R(16)), (F.R(45), F.R(24)), (F.R(110), F.R(3))], 6)
    fg.lion(F, 392, 1100, 66, 1272, lying=False, tris=500)
    fierce_head(F, 375, 368, 76, 0.10, -0.05, 3.25, 0.30)
    dress(F, (368, 525), (335, 640), (300, 745))
    fg.wound(F, (245, 770, .22), (228, 985, .26), (232, 1175, .22), (80, 56, 52, 34))
    fg.band(F.P(228, 985, .26), F.P(232, 1175, .22), 0.90, F.R(40), F.R(8), count=2)
    fg.band(F.P(428, 752, .46), F.P(482, 905, .46), 0.86, F.R(38), F.R(8), count=2)
    return F


def gate_right():
    """Viewer's right: the left-hand leg raised, one arm thrown across the chest."""
    F = fg.Figure(3.9, 40, 1285, 385)
    b = F.body
    fg.torso(F, [(400, 362, 50, .22, .10), (445, 372, 116, .22, .13), (485, 385, 142, .22, .15), (545, 405, 116, .23, .16),
                 (605, 430, 98, .23, .15), (650, 448, 100, .22, .15), (715, 475, 118, .22, .16), (775, 488, 112, .2, .15),
                 (815, 495, 80, .2, .11)])
    b.ellipsoid(F.P(428, 608, .27), (F.R(78), .11, F.R(52)), k=0.06)
    for px, py in ((268, 478), (505, 452)):
        b.ellipsoid(F.P(px, py, .22), (F.R(54), .12, F.R(50)), k=0.05)
    for px in (325, 432):
        b.ellipsoid(F.P(px, 505, .30), (F.R(58), .06, F.R(40)), k=0.05)
    fg.cloth(F, [(230, 400), (310, 280), (430, 290), (540, 400), (640, 450), (580, 600), (590, 900), (540, 930),
                 (430, 900), (330, 800), (180, 660), (100, 520), (150, 420)], 0.0, 0.09)
    fg.leg(F, (525, 770, .22), (552, 985, .26), (540, 1185, .22), r=(84, 52, 54, 32))
    fg.foot(F, (540, 1185, .22), (482, 1250, .40), 46)
    fg.leg(F, (515, 725, .28), (312, 732, .46), (252, 885, .48), r=(86, 56, 50, 30))
    fg.dhoti(F, (525, 770, .22), (552, 985, .26), 92, 0.5)
    fg.dhoti(F, (515, 725, .28), (312, 732, .46), 92, 0.55)
    fg.foot(F, (252, 885, .48), (150, 915, .52), 42)
    club(F, (232, 955, .30), (218, 1270, .30), 60)
    F.body.capsule(F.P(268, 655, .22), F.P(240, 955, .28), F.R(30), F.R(38), k=0.015)
    fg.disc(F.P(268, 668, .28), F.R(40), F.R(14), 8)
    fg.cloth(F, [(385, 800), (455, 810), (500, 1010), (470, 980), (440, 1030), (410, 985), (375, 1015)], 0.06, 0.24, soft=False)
    fg.cloth(F, [(545, 800), (625, 790), (640, 960), (665, 1090), (600, 1060), (570, 920)], 0.06, 0.24)
    fg.arm(F, (262, 482, .16), (92, 590, .18), (98, 355, .30), r=(46, 32, 32, 22))
    fg.arm(F, (505, 455, .28), (405, 548, .46), (215, 556, .54), r=(52, 36, 36, 24))
    fg.arm(F, (505, 432, .14), (662, 482, .16), (598, 385, .26), r=(46, 33, 33, 23), armlet=False)
    fg.arm(F, (268, 505, .12), (120, 625, .12), (115, 530, .32), r=(40, 30, 30, 22), armlet=False)
    fg.hand(F.P(98, 358, .31), (-0.25, 0.15, 1), (0.4, 1, 0), "hold", F.R(120), thumb=-1)
    fg.hand(F.P(208, 558, .55), (-0.65, 0.1, -0.8), (0, 1, -0.1), "rest", F.R(125), thumb=-1)
    fg.hand(F.P(598, 388, .27), (-0.1, 0.15, 1), (-0.3, 1, 0), "hold", F.R(115), thumb=1)
    fg.hand(F.P(115, 532, .33), (0.15, 0.3, 1), (0.5, 0.8, 0), "fist", F.R(100), thumb=-1)
    fierce_head(F, 355, 350, 74, -0.13, 0.06, 3.5, -0.15)
    dress(F, (388, 515), (425, 625), (475, 735))
    fg.wound(F, (525, 770, .22), (552, 985, .26), (540, 1185, .22), (80, 56, 52, 34))
    fg.band(F.P(552, 985, .26), F.P(540, 1185, .22), 0.90, F.R(40), F.R(8), count=2)
    fg.band(F.P(312, 732, .46), F.P(252, 885, .48), 0.86, F.R(38), F.R(8), count=2)
    return F


def stucco(seated):
    """A small plaster figure, 1 m tall in the frame, seen from far below."""
    fg.PIECES.clear()
    f = fg.Field((-0.45, -0.06, -0.03), (0.45, 0.4, 1.05), 0.012)
    P = lambda x, z, y=0.12: V(x, y, z)
    drop = 0.0
    if seated:
        f.ellipsoid((0, 0.14, 0.07), (0.33, 0.13, 0.08), k=0.02)                    # plinth and folded legs
        for s in (-1, 1):
            f.capsule(P(s * 0.07, 0.19), P(s * 0.27, 0.16, 0.2), 0.085, 0.065, k=0.03)
        f.capsule(P(-0.22, 0.14, 0.23), P(0.08, 0.14, 0.25), 0.05, 0.055, k=0.02)
        f.capsule(P(0, 0.2), P(0, 0.34), 0.11, 0.075, k=0.04)
        drop = 0.0
    else:
        for s in (-1, 1):
            f.capsule(P(s * 0.075, 0.42), P(s * 0.085 + 0.01, 0.035), 0.075, 0.042, k=0.02)
            f.ellipsoid((s * 0.09 + 0.01, 0.15, 0.02), (0.05, 0.08, 0.025), k=0.01)
        f.ellipsoid((0, 0.12, 0.43), (0.135, 0.09, 0.09), k=0.03)
        f.capsule(P(0, 0.44), P(0, 0.55), 0.09, 0.07, k=0.03)
    chest = 0.46 if seated else 0.60
    f.capsule(P(0, chest - 0.10), P(0, chest), 0.075, 0.115, k=0.035)
    f.ellipsoid((0, 0.12, chest), (0.175, 0.085, 0.07), k=0.03)
    head = chest + 0.17
    f.ellipsoid((0, 0.15, head), (0.082, 0.085, 0.095), k=0.015)
    f.capsule(P(0, chest), P(0, head - 0.05), 0.045, 0.045, k=0.015)
    f.loft([(head + 0.05, 0, 0.13, 0.092, 0.08), (head + 0.13, 0, 0.12, 0.068, 0.06), (1.0, 0, 0.11, 0.025, 0.025)], k=0.01)
    for s in (-1, 1):
        sh = P(s * 0.17, chest + 0.01)
        if s > 0:                                        # one hand raised in blessing
            el, wr = P(0.27, chest - 0.14), P(0.22, chest - 0.02, 0.22)
        elif seated:
            el, wr = P(-0.26, chest - 0.17), P(-0.20, 0.22, 0.24)
        else:
            el, wr = P(-0.24, chest - 0.16), P(-0.17, chest - 0.27, 0.18)
        f.capsule(sh, el, 0.05, 0.035, k=0.02)
        f.capsule(el, wr, 0.035, 0.026, k=0.008)
        f.ellipsoid(wr + V(0, 0.005, 0.03 if s > 0 else -0.02), (0.035, 0.025, 0.048), k=0.008)
    f.slab([(-0.12, head - 0.1), (-0.14, head + 0.09), (0, head + 0.16), (0.14, head + 0.09), (0.12, head - 0.1)],
           0.0, 0.07)
    v, t = f.mesh(440, flat_back=0.0)
    lo, hi = v.min(0), v.max(0)
    v = (v - V((lo[0] + hi[0]) / 2, 0, lo[2])) / (hi[2] - lo[2])
    v[:, 1] = np.maximum(v[:, 1], 0)
    return {"verts": v.astype(np.float32), "tris": t.astype(np.int32)}


fg.BUILD.update(gate_guardian_left=gate_left, gate_guardian_right=gate_right)
fg.TARGET.update(gate_guardian_left=9000, gate_guardian_right=9000)
SMALL = {"stucco_seated": lambda: stucco(True), "stucco_standing": lambda: stucco(False)}
ALL = ("gate_guardian_left", "gate_guardian_right", *SMALL)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [args[args.index("--one") + 1]] if "--one" in args else ALL
    start = time.time()
    data = {}
    if OUT.exists():
        with np.load(OUT) as old:
            data.update({k: old[k] for k in old.files})
    for name in names:
        out = SMALL[name]() if name in SMALL else fg.bake(name)
        if name in SMALL:
            print(f"{name}: {len(out['tris'])} triangles")
        data.update({f"{name}_{k}": a for k, a in out.items()})
    np.savez_compressed(OUT, **data)
    print(f"{OUT.name}: {time.time() - start:.1f} s")


if __name__ == "__main__":
    main()
