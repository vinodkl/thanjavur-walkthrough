"""81 dance reliefs for the upper gallery: a four-armed Shiva in karana poses on a low plinth.
Writes blender/assets/karana.npz:
  Blender -b --factory-startup --python-exit-code 1 --python blender/sculpt/karana.py

INTERPRETATION: the poses follow the usual published descriptions of the Natya Shastra karanas (standing
bends, knee lifts, high kicks, crossed legs), not measurements of the Thanjavur panels.

Frame at height 1: x to the viewer's right (within +-0.19), y out of the wall (0 to 0.075), z up.
Angles are degrees from straight down, positive toward that limb's own side, negative across the body;
180 is straight up. Legs: (thigh, shin). Arms: (upper arm, forearm).
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figures as fg
from figures import V, unit

OUT = Path(__file__).resolve().parent.parent / "assets" / "karana.npz"
HALF_W, DEPTH = 0.188, 0.075
BASE = 0.062        # top of the plinth
ROUGH = {17, 38, 52, 66, 79}     # left half finished, as some blocks are

# name, right leg, left leg, front right arm, front left arm, back right arm, back left arm, hip shift, lean, head tilt
POSES = [
    ("talapushpaputa", (8, 2), (28, -22), (20, -60), (25, -70), (55, 160), (60, 165), .02, -6, 8),
    ("vartita", (32, -8), (32, -8), (35, -75), (35, -75), (60, 170), (60, 170), 0, 0, 0),
    ("valitoru", (38, -20), (-12, 38), (30, -40), (50, 130), (65, 165), (20, -20), .02, 8, -10),
    ("apaviddha", (25, -10), (78, -5), (10, -80), (40, 120), (60, 170), (40, -5), -.01, 6, -6),
    ("lina", (6, 0), (20, -30), (8, -100), (8, -100), (45, 165), (45, 165), 0, 0, 12),
    ("svastikarecita", (-14, -26), (-8, -20), (15, -85), (15, -85), (55, 140), (55, 140), 0, 0, 0),
    ("mandalasvastika", (44, -28), (44, -28), (30, -95), (30, -95), (70, 175), (70, 175), 0, 0, 0),
    ("nikuttaka", (10, 0), (48, 8), (35, 140), (-5, -90), (60, 170), (50, 40), .02, -7, 7),
    ("katisama", (4, 0), (22, -12), (42, -55), (15, 20), (55, 165), (60, 165), .035, -9, 10),
    ("bhujangatrasita", (26, -6), (72, -60), (20, -70), (-20, -55), (62, 170), (55, 130), .01, -4, 6),
    ("urdhvajanu", (6, 0), (105, -2), (10, -50), (55, 100), (55, 170), (35, 160), -.01, 4, -6),
    ("lalatatilaka", (4, 0), (150, 176), (-15, -130), (45, 150), (60, 170), (30, 20), -.02, 10, -10),
    ("bhujangancita", (30, -8), (80, -70), (15, -95), (60, 95), (55, 175), (35, -10), 0, -5, 8),
    ("chatura", (36, -12), (14, -34), (38, 165), (30, -65), (60, 120), (50, 175), .02, -6, 6),
    ("dandapaksha", (8, 0), (92, 84), (-25, -92), (52, 120), (60, 170), (60, 60), -.02, 6, -4),
    ("vrischika", (6, 0), (55, -150), (30, 150), (40, 130), (60, 170), (60, 170), -.01, 14, -12),
    ("atikranta", (18, -4), (62, 35), (25, -60), (65, 110), (55, 165), (50, 20), .01, -8, 8),
    ("anandatandava", (24, -14), (58, -78), (28, 148), (-28, -78), (62, 168), (62, 100), .01, -5, 5),
    ("urdhvatandava", (10, 0), (168, 178), (20, -90), (40, 140), (50, 175), (20, 10), -.025, 12, -14),
    ("alidha", (40, -5), (12, 6), (50, 95), (-10, -110), (55, 160), (60, 140), -.02, 10, -8),
    ("pratyalidha", (12, 6), (40, -5), (-10, -110), (50, 95), (60, 140), (55, 160), .02, -10, 8),
    ("garudapluta", (50, -40), (35, -130), (65, 120), (65, 120), (40, 180), (40, 180), 0, 8, -6),
    ("nisumbhita", (8, 0), (35, -95), (40, 130), (15, -20), (55, 170), (45, 60), .02, -5, 4),
    ("talasamsphotita", (10, 0), (95, 5), (25, -100), (25, -100), (50, 175), (50, 175), -.01, 0, 0),
    ("suci", (-6, -4), (45, 40), (60, 100), (5, -35), (45, 170), (55, 130), .01, -5, 9),
    ("ardhasvastika", (10, 0), (-18, -42), (45, 150), (10, -80), (65, 120), (45, 175), .02, -6, 6),
    ("parsvajanu", (20, -6), (84, -35), (50, 40), (25, -60), (55, 170), (55, 170), 0, -6, 7),
]


_HANDS = {}


def pieces():
    out, n = ([], []), 0
    for v, f, _ in fg.PIECES:
        out[0].append(v)
        out[1].append(f + n)
        n += len(v)
    fg.PIECES.clear()
    return np.vstack(out[0]), np.vstack(out[1])


def unit_hand(gesture):
    if gesture not in _HANDS:
        fg.PIECES.clear()
        fg.hand((0, 0, 0), (0, 0, 1), (0, 1, 0), gesture, 1.0, 1, tris=64)
        _HANDS[gesture] = pieces()
    return _HANDS[gesture]


def put(v, f):
    fg.PIECES.append((np.array(v, float), np.array(f, int), False))


def cloth_fan(f, top, hipline):
    """A flat pleated cloth fan falling from the belt, wider at its zigzag hem. Separate strips keep the creases."""
    cols = 9
    grid = []
    for t, half in ((0.0, 0.026), (0.5, 0.036), (1.0, 0.052)):
        row = []
        for j in range(cols):
            x = -1 + 2 * j / (cols - 1)
            p = top + hipline * (x * half)
            p[2] -= t * (0.088 + (0.012 if j % 2 == 0 else 0.0)) + 0.004
            y = f.front(p[0], p[2])
            y = top[1] - 0.008 if y is None or not np.isfinite(y) else max(y + 0.002, top[1] - 0.008)
            p[1] = y + (0.0065 if j % 2 == 0 else 0.001)
            row.append(p)
        grid.append(row)
    for j in range(cols - 1):
        v = [grid[r][c] for r in range(3) for c in (j, j + 1)]
        put(v, [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)])


def figure(pose, index):
    name, legR, legL, armR, armL, backR, backL, hip, lean, head = pose
    hip, lean = hip * 2.2, lean * 1.3
    if legR[0] >= 70:
        armR = (-25, -92)
        backR = (18, 35) if legR[1] > 100 else backR
    if legL[0] >= 70:
        armL = (-25, -92)
        backL = (18, 35) if legL[1] > 100 else backL
    rough = index in ROUGH
    bun = index % 5 == 3
    Y = 0.036

    def d(side, ang):
        a = np.radians(ang)
        return V(side * np.sin(a), 0, -np.cos(a))

    def seg(start, side, ang, length, lim=0.165):
        """The far end of a limb segment; one that would leave the narrow panel is folded up instead."""
        e = start + d(side, ang) * length
        if abs(e[0]) > lim:
            x = np.clip(e[0], -lim, lim)
            dz = np.sqrt(max(length**2 - (x - start[0])**2, 0.0))
            e = V(x, start[1], start[2] + (dz if np.cos(np.radians(ang)) < 0 else -dz))
        return e

    hips = {s: V(hip + s * 0.043, Y, 0) for s in (1, -1)}
    legs = {}
    for s, (t, sh) in ((1, legR), (-1, legL)):
        length = 0.205
        if t < 60:                      # knees bent and turned outward
            t, sh = t + 15, sh - 8
        elif 70 <= t < 130:             # a lifted knee comes toward the viewer, so the thigh is foreshortened
            t, length = (125 if t >= 90 else 112), 0.15
            sh = -55 if sh > 50 else (-15 if sh > -30 else sh)
        sh = max(sh, -100)              # a shin folded further back would vanish behind the thigh
        knee = seg(hips[s], s, t, length, 0.158)
        legs[s] = (hips[s], knee, seg(knee, s, sh, 0.205, 0.13))
    drop = min(leg[2][2] for leg in legs.values())
    base = V(0, 0, BASE + 0.028 - drop)
    legs = {s: tuple(p + base for p in leg) for s, leg in legs.items()}
    pelvis = V(hip, Y, base[2])
    up = V(np.sin(np.radians(lean)), 0, np.cos(np.radians(lean)))
    across = V(up[2], 0, -up[0])
    tip = np.radians(-hip * 130)        # the hips tilt against the shift
    hipline = V(np.cos(tip), 0, np.sin(tip))
    waist, chest, neck = pelvis + up * 0.085, pelvis + up * 0.19, pelvis + up * 0.262
    htilt = np.radians(head)
    hup = V(np.sin(htilt), 0, np.cos(htilt))
    face = neck + hup * 0.062 + V(0, 0.006, 0)

    for g in ("open", "rest", "hold"):      # baked once, before this figure starts collecting pieces
        unit_hand(g)
    fg.PIECES.clear()
    f = fg.Field((-0.215, -0.012, 0.03), (0.215, 0.108, 1.12), 0.0042)
    kk = 2.2 if rough else 1.0
    f.capsule(pelvis - hipline * 0.028, pelvis + hipline * 0.028, 0.048, 0.048, k=0.02 * kk)
    f.capsule(pelvis + up * 0.01, waist, 0.056, 0.036, k=0.022 * kk)
    f.capsule(waist, chest, 0.036, 0.054, k=0.025 * kk)
    f.capsule(chest + across * -0.04, chest + across * 0.04, 0.038, 0.038, k=0.022 * kk)
    for x in (-1, 1):
        f.capsule(chest + up * 0.04, chest + up * 0.028 + across * (x * 0.078), 0.026, 0.025, k=0.016 * kk)
    f.capsule(chest + up * 0.03, neck + up * 0.04, 0.022, 0.020, k=0.012)
    raised = [s for s, (t, sh) in ((1, legR), (-1, legL)) if t >= 70 or (t >= 40 and sh <= -60)]
    for s in raised:                    # carved in front of the body, not melted into it
        h, k, a = legs[s]
        legs[s] = (h, k + V(0, 0.024, 0), a + V(0, 0.040, 0))
    lifted = []
    for s, (h, k, a) in legs.items():
        if s in raised and not rough:
            g = fg.Field((-0.215, -0.012, 0.03), (0.215, 0.135, 1.12), 0.0042)
            g.limb([h, k, a], [(0.043, 0.025, 1.12), (0.025, 0.0145, 1.18)], k=0.006)
            g.capsule(h, h + (k - h) * 0.5, 0.046, 0.037, k=0.004)
            g.capsule(a, a + V(s * 0.04, 0.012, -0.014), 0.015, 0.012, k=0.008)
            f.ellipsoid(h, (0.045, 0.034, 0.045), k=0.012)
            lifted.append(g.mesh(150, flat_back=0.0))
            continue
        f.limb([h, k, a], [(0.048, 0.028, 1.14), (0.028, 0.016, 1.18)], k=0.012 * kk)
        f.ellipsoid(k, (0.029, 0.028, 0.030), k=0.009)
        f.capsule(h, h + (k - h) * 0.62, 0.052, 0.042, k=0.006)             # the short cloth, ending in a hem
        f.capsule(a, a + V(s * 0.04, 0.012, -0.014), 0.015, 0.012, k=0.008)
    hands = []

    def arm(s, angles, y, sh_z, gesture):
        sh = pelvis + up * sh_z + across * (s * 0.084)
        sh[1] = y
        el = seg(sh, s, angles[0], 0.118, 0.162)
        wr = seg(el, s, angles[1], 0.108, 0.150)
        f.limb([sh, el, wr], [(0.028, 0.0175, 1.1), (0.0185, 0.0115, 1.16)], k=0.006 * kk)
        hands.append((wr, unit(wr - el), s, gesture, y))
        return sh, el, wr

    arms = [arm(1, armR, 0.062, 0.212, "open"), arm(-1, armL, 0.068, 0.200, "rest"),
            arm(1, backR, 0.018, 0.228, "hold"), arm(-1, backL, 0.018, 0.228, "hold")]
    f.ellipsoid(face, (0.048, 0.037, 0.057), k=0.008, axes=((hup[2], 0, -hup[0]), (0, 1, 0), tuple(hup)))
    f.capsule(face + V(0, 0.030, 0.010), face + V(0, 0.040, -0.010), 0.004, 0.007, k=0.005)
    if bun:
        f.ellipsoid(face + hup * 0.066, (0.040, 0.030, 0.036), k=0.012)
        f.ellipsoid(face + hup * 0.108, (0.024, 0.020, 0.022), k=0.008)
        f.ellipsoid(face + hup * 0.030 + V(0, -0.006, 0), (0.046, 0.034, 0.030), k=0.008)
    if rough:
        for hd in hands:
            f.ellipsoid(hd[0] + hd[1] * 0.026, (0.018, 0.012, 0.03), k=0.008)
        f.capsule(face + hup * 0.04, face + hup * 0.11, 0.044, 0.030, k=0.012)

    def onfront(p, lift=0.001):
        y = f.front(p[0], p[2])
        return V(p[0], (Y + 0.03 if y is None or not np.isfinite(y) else y) + lift, p[2])

    front = {}
    if not rough:
        front["neck"] = [onfront(neck - up * 0.012 + across * w - up * (0.028 * (1 - (w / 0.036)**2)))
                         for w in (-0.036, -0.02, 0.0, 0.02, 0.036)]
        a, b = neck - up * 0.015 - across * 0.05, pelvis + up * 0.035 + across * 0.035
        front["thread"] = [onfront(a + (b - a) * t + across * (0.022 * np.sin(np.pi * t)), 0.0) for t in np.linspace(0, 1, 6)]
        front["belt"] = [onfront(pelvis + up * 0.026 + hipline * w + V(0, 0, -0.008 * (1 - (w / 0.055)**2)), 0.002)
                         for w in (-0.055, -0.028, 0.0, 0.028, 0.055)]
    body_v, body_t = f.mesh(600 if rough else 678 - 135 * len(lifted), flat_back=0.0)
    fg.PIECES.clear()

    if rough:
        jitter = np.random.default_rng(index).normal(0, 0.0022, body_v.shape)
        body_v = body_v + jitter
    else:
        fg.tube(front["neck"], 0.008, sides=3)
        fg.tube(front["thread"], 0.0032, sides=3)
        fg.tube(front["belt"], 0.0085, sides=4)
        cloth_fan(f, front["belt"][2], hipline)
        for s in (-1, 1):                                                        # sash end flying from the hip
            a = pelvis + hipline * (s * 0.05)
            a[1] = 0.02
            if s == (1 if index % 2 else -1):
                fg.tube([a, a + V(s * 0.05, 0, -0.035), a + V(s * 0.072, 0, -0.10), a + V(s * 0.055, 0, -0.14)],
                        [0.011, 0.014, 0.010, 0.002], sides=4, flat=0.4)
        for h, k, a in legs.values():
            fg.band(h, k, 0.62, 0.043, 0.005, sides=6)           # hem of the short cloth
            fg.band(k, a, 0.88, 0.0195, 0.0055, sides=4)          # anklet
        for i, (sh, el, wr) in enumerate(arms):
            if i < 2:
                fg.band(el, wr, 0.86, 0.015, 0.0048, sides=5)
                fg.band(sh, el, 0.55, 0.0245, 0.005, sides=5)
        for wr, out, s, gesture, y in hands:
            hv, ht = unit_hand(gesture)
            n = unit(V(0, 1, 0) - out * out[1])
            side = np.cross(n, out) * -s
            pts = wr - out * 0.004 + 0.062 * (hv[:, :1] * side + hv[:, 1:2] * n + hv[:, 2:] * out)
            put(pts, ht if np.dot(np.cross(side, n), out) > 0 else ht[:, ::-1])
        fg.tube([onfront(face + V(0, 0, 0.012), 0.0), onfront(face + V(0, 0, -0.012), 0.009)], [0.0035, 0.0085], sides=4)  # nose
        for x in (-1, 1):
            fg.tube([onfront(face + V(x * a, 0, b), 0.002) for a, b in ((0.006, 0.021), (0.019, 0.027), (0.033, 0.020))],
                    [0.0022, 0.0034, 0.0016], sides=3)                                               # brows
            eye = face + V(x * 0.019, 0.0, 0.007)
            fg.tube([onfront(eye + V(-0.012, 0, 0)), onfront(eye + V(0, 0, 0.002), 0.003), onfront(eye + V(0.012, 0, 0))],
                    [0.002, 0.0064, 0.002], sides=4)
            fg.disc(face + V(x * 0.050, 0.014, -0.022), 0.016, 0.006, sides=6)                      # round earrings
        fg.tube([onfront(face + V(-0.017, 0, -0.024)), onfront(face + V(0, 0, -0.029), 0.003),
                 onfront(face + V(0.017, 0, -0.024))], [0.0025, 0.0062, 0.0025], sides=4)                # mouth
        if bun:
            fg.tube([face + hup * 0.036 + V(x, 0.032 - abs(x) * 0.25, 0) for x in (-0.036, 0, 0.036)], 0.006, sides=4)
        else:                                                                    # tall tiered crown
            fg.lathe(face + hup * 0.028, hup, (0, 1, 0), [(0, 0.052), (0.016, 0.054), (0.020, 0.044), (0.040, 0.045),
                     (0.044, 0.036), (0.064, 0.035), (0.068, 0.027), (0.088, 0.023), (0.094, 0.012), (0.106, 0.016),
                     (0.116, 0.003)], sides=8, depth=0.7)
        back = [hd for hd in hands[2:]]
        drum = back[0][0] + back[0][1] * 0.058
        fg.lathe(drum + V(0, 0, -0.014), (0, 0, 1), (0, 1, 0), [(0, 0.013), (0.014, 0.006), (0.028, 0.013)], 6)
        flame = back[1][0] + back[1][1] * 0.055
        fg.lathe(flame + V(0, 0, -0.008), (0, 0, 1), (0, 1, 0), [(0, 0.008), (0.018, 0.012), (0.046, 0.001)], 5)

    fg.PIECES.append((body_v, body_t, False))
    fg.PIECES += [(lv, lt, False) for lv, lt in lifted]
    v, faces = pieces()
    # one uniform scale: fill the panel's height without leaving its width
    low = BASE
    k = min(HALF_W / np.abs(v[:, 0]).max(), (0.962 - low) / (v[:, 2].max() - low), 1.12)
    v[:, 0] *= k
    v[:, 2] = low + (v[:, 2] - low) * k
    v[:, 1] = np.maximum(v[:, 1], 0.0)
    v[:, 1] *= DEPTH / max(v[:, 1].max(), DEPTH)
    return v, faces, k


def plinth():
    fg.PIECES.clear()
    for z0, z1, w, dp in ((0.0, 0.028, 0.185, DEPTH), (0.028, 0.045, 0.165, 0.062), (0.045, BASE + 0.004, 0.18, 0.07)):
        fg.rings_mesh([np.array([V(-w, 0, z), V(w, 0, z), V(w, dp, z), V(-w, dp, z)]) for z in (z0, z1)])
    return pieces()


def specs():
    """The 81 (pose, variant) pairs, ordered so that panels near each other look clearly different."""
    n = len(POSES)
    out = []
    for i in range(81):
        p, turn = i % n, i // n
        name, legR, legL, armR, armL, backR, backL, hip, lean, head = POSES[p]
        if turn == 2:
            backR, backL, head = POSES[(i + 11) % n][5], POSES[(i + 11) % n][6], head - 8
        pose = (name, legR, legL, armR, armL, backR, backL, hip, lean, head)
        if turn == 1:
            pose = (name, legL, legR, armL, armR, backL, backR, -hip, -lean, -head)
        out.append(pose)

    def features(q):
        _, legR, legL, armR, armL, backR, backL, hip, lean, head = q
        raised = [3.0 * (leg[0] >= 70) + 1.5 * (leg[1] > 100) + 1.5 * (leg[1] < -55) + 1.5 * (leg[0] < 0) for leg in (legR, legL)]
        return np.r_[np.array(legR + legL) / 30, raised, np.array(armR + armL) / 90, np.array(backR + backL) / 120,
                     hip * 30, lean / 6]

    F = np.array([features(q) for q in out])
    D = np.linalg.norm(F[:, None] - F[None], axis=2)
    pos = np.arange(81)
    W = np.array([[{1: 1.0, 2: 0.6, 3: 0.3}.get(abs(a - b), 0.0) for b in range(81)] for a in range(81)])
    cost = lambda o: (W * np.exp(-D[np.ix_(o, o)] / 1.5)).sum()
    rng, best = np.random.default_rng(3), cost(pos)
    for _ in range(12000):
        a, b = rng.integers(0, 81, 2)
        trial = pos.copy()
        trial[[a, b]] = trial[[b, a]]
        c = cost(trial)
        if c < best:
            pos, best = trial, c
    near = [D[pos[i], pos[i + 1]] for i in range(80)]
    print(f"neighbouring panels differ by {min(near):.1f} at least, {np.mean(near):.1f} on average")
    return [out[i] for i in pos]


def main():
    start = time.time()
    pv, pf = plinth()
    data, tris, scales = {}, [], []
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    count = int(args[0]) if args else 81
    order = specs()
    for i in range(count):
        v, f, size = figure(order[i], i)
        scales.append(size)
        f = np.vstack([f, pf + len(v)])
        v = np.vstack([v, pv])
        data[f"v{i:02d}"], data[f"f{i:02d}"] = v.astype(np.float32), f.astype(np.int32)
        tris.append(len(f))
    if count == 81:
        np.savez_compressed(OUT, **data)
    else:
        np.savez_compressed(args[1], **data)
    print(f"{count} reliefs, {min(tris)}-{max(tris)} triangles (total {sum(tris)}), scale {min(scales):.2f}-"
          f"{max(scales):.2f}, {time.time() - start:.0f} s")


main()
