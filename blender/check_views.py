"""What each tour stop actually shows, measured on the exported files.

For every stop: how much of its main subject is unobstructed and in frame at the default 65 degree
view, and which highlight markers can be seen (same rule as the viewer: in range, in frame, not
behind collision geometry other than bounds). `--search` ranks alternative viewpoints.
  Blender -b --factory-startup --python-exit-code 1 --python blender/check_views.py [-- --search nandi]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
exec(compile((HERE / "check.py").read_text().replace("\nmain()\n", "\n"), str(HERE / "check.py"), "exec"))  # loader and ray cast

EYE, TAN_V, ASPECT = 1.65, math.tan(math.radians(65 / 2)), 1.6
SUBJECT = {  # stop -> prefixes of the objects it is meant to show
    "outer-gate": ("maratha-entrance",), "keralantakan": ("keralantakan-gopuram",),
    "rajarajan": ("rajarajan-gopuram", "rajarajan-dvarapalas"), "nandi": ("nandi",),
    "sanctum": ("lingam",), "karana-gallery": ("karana-panels",),
    "vimana-exterior": ("vimana-tower", "vimana-crown", "vimana-finial", "vimana-walls", "vimana-capstone"),
    "subrahmanya": ("subrahmanya-shrine",), "amman": ("amman-shrine",), "chandikeshwara": ("chandikeshvara-shrine",),
    "ganesha": ("ganesha-shrine",), "varahi": ("varahi-shrine",),
}


def is_subject(name, prefixes):
    return name == "nandi" if prefixes == ("nandi",) else name.startswith(prefixes)


def samples(tris, count, seed=1):
    rng = np.random.default_rng(seed)
    normal = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    area = np.linalg.norm(normal, axis=1)
    pick = rng.choice(len(tris), count, p=area / area.sum())
    r1, r2 = np.sqrt(rng.random(count)), rng.random(count)
    weights = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)
    return (tris[pick] * weights[..., None]).sum(1), normal[pick] / area[pick, None]


def camera(feet, look):
    eye = np.array(feet, float) + (0, 0, EYE)
    f = np.array(look, float) - eye
    f /= np.linalg.norm(f)
    right = np.cross(f, (0, 0, 1))
    right /= np.linalg.norm(right)
    return eye, f, right, np.cross(right, f)


def in_frame(cam, points):
    eye, f, right, up = cam
    d = points - eye
    z = d @ f
    return (z > 0.1) & (np.abs(d @ right) < z * TAN_V * ASPECT) & (np.abs(d @ up) < z * TAN_V)


def clear(occluders, eye, points, margin=0.05):
    out = np.zeros(len(points), bool)
    for i, p in enumerate(points):
        d = p - eye
        dist = np.linalg.norm(d)
        out[i] = hit(occluders, eye, d / dist) >= dist - margin
    return out


def seen(objects, stop_id, feet, look, count=250):
    """(share of the camera-facing subject in frame, share of that which is unobstructed)."""
    prefixes = SUBJECT[stop_id]
    subject = np.concatenate([t for n, (_, t) in objects.items() if is_subject(n, prefixes)])
    others = np.concatenate([t for n, (_, t) in objects.items() if not is_subject(n, prefixes)])
    cam = camera(feet, look)
    points, normals = samples(subject, count * 4)
    facing = ((cam[0] - points) * normals).sum(1) > 0
    points = points[facing][:count]
    framed = in_frame(cam, points)
    open_view = clear(others, cam[0], points[framed])
    return framed.mean(), open_view.mean() if len(open_view) else 0.0


def markers(solid, tour, feet, look):
    cam = camera(feet, look)
    out, near = [], []
    for h in tour["highlights"]:
        p = np.array(h["position"], float)
        dist = np.linalg.norm(p - cam[0])
        if dist >= h.get("range", 18):
            continue
        near.append(h["id"])
        if in_frame(cam, p[None])[0] and hit(solid, cam[0], (p - cam[0]) / dist) >= dist - 0.3:
            out.append(h["id"])
    return out, near


def overlaps(tour, shown, feet, look, width=1440, height=900, gap=30):
    """Pairs of shown markers whose centres are too close on screen to click both."""
    eye, f, right, up = camera(feet, look)
    at = {}
    for h in tour["highlights"]:
        if h["id"] in shown:
            d = np.array(h["position"], float) - eye
            at[h["id"]] = np.array((d @ right, d @ up)) / (d @ f) * (height / 2 / TAN_V)
    ids = sorted(at)
    return [f"{a}/{b}" for i, a in enumerate(ids) for b in ids[i + 1:] if np.linalg.norm(at[a] - at[b]) < gap]


def search(objects, stop_id):
    bull = objects["nandi"][1]
    if stop_id == "nandi":
        near = np.concatenate([objects[n][1] for n in ("nandi-mandapa", "flagpole", "bali-pitha")])
        points, normals = samples(bull, 1200)
        head = points[:, 0] < 119.15 - 1.3  # the western end
        rows = []
        for x in np.arange(101, 119, 0.4):
            for y in np.arange(-11, 0.1, 0.4):
                if (112.4 < x and y > -6.8) or (106.6 < x < 110.4 and y > -1.9) or (103.6 < x < 106.4 and y > -1.5):
                    continue
                feet = (x, y, 0.45)
                eye = np.array(feet) + (0, 0, EYE)
                facing = ((eye - points) * normals).sum(1) > 0
                h, b = points[facing & head][:60], points[facing & ~head][:60]
                vh, vb = clear(near, eye, h).mean(), clear(near, eye, b).mean() if len(b) else 0
                dist = math.hypot(119.15 - x, y)
                angle = math.degrees(math.atan2(-y, 119.15 - x))
                score = min(vh, vb) * 0.7 + (vh + vb) * 0.15
                if 15 <= angle <= 75:  # three quarter view: face and flank
                    rows.append((round(score - 0.008 * dist, 3), round(float(vh), 2), round(float(vb), 2),
                                 round(float(x), 1), round(float(y), 1), round(dist, 1), round(angle)))
        for row_ in sorted(rows, reverse=True)[:12]:
            print("score head body x y dist angle", row_)


def report():
    models = ROOT / "web" / "public" / "models"
    objects, _ = load(models / "temple.glb")
    solids, _ = load(models / "collision.glb")
    solid = np.concatenate([t for n, (_, t) in solids.items() if not n.endswith("--bounds")])
    tour = json.loads((ROOT / "web" / "public" / "data" / "tour.json").read_text())
    for s in tour["stops"]:
        feet, look = s["position"], s["lookAt"]
        line = f"{s['id']:17s}"
        if s["id"] in SUBJECT:
            framed, open_view = seen(objects, s["id"], feet, look)
            line += f" subject in frame {framed:4.0%}, unobstructed {open_view:4.0%}"
        shown, near = markers(solid, tour, feet, look)
        line += f" | markers shown {len(shown)}/{len(near)} in range: {', '.join(shown) or '-'}"
        close = overlaps(tour, shown, feet, look)
        print(line + (f" | OVERLAP {', '.join(close)}" if close else ""))


if "--search" in sys.argv:
    search(load(ROOT / "web" / "public" / "models" / "temple.glb")[0], sys.argv[sys.argv.index("--search") + 1])
else:
    report()
