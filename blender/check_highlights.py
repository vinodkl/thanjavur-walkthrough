"""Checks blender/highlight_positions.json. Plain Python: python3 blender/check_highlights.py

Hard checks use highlights.json, tour_base.json and dimensions.json and set the exit code.
The collision.glb section is advisory: it never changes the exit code.
"""
import datetime
import json
import math
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GLB = HERE.parent / "web/public/models/collision.glb"
RANGE, MARGIN, EYE, SPACING = 18.0, 0.3, 1.65, 1.5  # RANGE and MARGIN as in web/src/markers.ts

# Markers further than RANGE from their stop's eye point, and why that is accepted.
FAR = {
    "world-heritage": "beside the path past the outer entrance, on the way to the next stop",
    "rajarajan-reliefs": "the stop stands 20 m back from the gate to frame it; walk up",
    "giant-guardians": "same",
    "temple-loans": "inside the gate passage",
    "returned-bronzes": "in the ardhamandapa, west of the great hall stop",
    "tripurantaka-mural": "north side of the passage; walk round",
    "king-and-guru": "far end of the passage at chamber 10; walk round",
    "karanas-unfinished": "north-west corner of the gallery; walk round",
    "maratha-inscription": "on the enclosure wall behind the Ganesha shrine",
    "cloister-builder": "place says south cloister; the stop is in the north cloister",
}
# The tower stop is a distant view (about 30 m from the nearest corner); all its markers need a walk.
FAR_STOPS = {"vimana-exterior": "distant overview stop; walk round the tower"}

# A place to stand (feet, Blender axes) from which each marker should be seen.
# A place to stand (feet, Blender axes) from which each marker should be seen; shared with the browser test.
VIEW = {k: tuple(v) for k, v in json.loads((HERE / "highlight_views.json").read_text()).items()}

failures = []
REACH = {}  # id -> marker range, filled by hard_checks


def check(ok, message):
    if not ok:
        failures.append(message)


def dims():
    data = json.loads((HERE / "dimensions.json").read_text())

    def v(path):
        cur = data
        for key in path.split("."):
            if isinstance(cur, dict) and "value" in cur and "confidence" in cur:
                cur = cur["value"]
            cur = cur[int(key)] if isinstance(cur, list) else cur[key]
        return cur["value"] if isinstance(cur, dict) and "value" in cur and "confidence" in cur else cur

    return v


def rooms(v):
    """Interior markers: id -> (x0, x1, y0, y1, z0, z1) of open space. Passages are handled apart."""
    pw = v("rajarajan_gopuram.passage_width") / 2
    san = v("sanctum.width") / 2
    f = v("sanctum.floor_z")
    ardha = tuple(v(f"ardhamandapa.interior_{k}") for k in ("x_min", "x_max", "y_min", "y_max"))
    hall = tuple(v(f"mahamandapa.main_hall.{k}") for k in ("x_min", "x_max", "y_min", "y_max"))
    door = v("sanctum.entry_width") / 2
    inside = (-san, san, -san, san, f, v("sanctum.ceiling_z"))
    return {
        "temple-loans": (v("rajarajan_gopuram.x_min"), v("rajarajan_gopuram.x_max"), -pw, pw,
                         0, v("rajarajan_gopuram.passage_height")),
        "returned-bronzes": ardha + (v("ardhamandapa.floor_z"), v("ardhamandapa.ceiling_z")),
        "hall-rebuilt": hall + (v("mahamandapa.floor_z"), v("mahamandapa.main_hall.ceiling_z")),
        "linga": inside, "linga-legend": inside,
        "consecrations": (san, v("sanctum.entry_x.1"), -door, door, f, f + v("sanctum.door_height")),
    }


PASSAGE = {  # id -> (level, side)
    "hidden-murals": ("lower", "south"), "peeling-layers": ("lower", "south"),
    "tripurantaka-mural": ("lower", "north"), "king-and-guru": ("lower", "north"),
    "karanas": ("upper", "south"), "karanas-unfinished": ("upper", "north"),
}


def base_half(v, z):
    """Half width of the plain body of the vimana at height z (no cornices or ornament)."""
    if z <= v("main_base.upapitha_height"):
        return v("main_base.upapitha_width") / 2
    if z <= v("main_base.interior_floor_z"):
        return v("main_base.adhishthana_width") / 2
    if z <= v("vimana_walls.wall_top_z"):
        return v("vimana_walls.outer_width") / 2
    for tier in v("vimana_tower.tiers"):
        bottom, height, width = (t["value"] for t in (tier["z_bottom"], tier["height"], tier["width"]))
        if z <= bottom + height:
            return width / 2 - 0.65
    if z <= v("vimana_tower.finial.z_bottom"):
        return v("vimana_tower.neck.width") / 2 - 0.5 if z <= v("vimana_tower.dome.z_bottom") else 0.0
    return 0.0


def hard_checks():
    v = dims()
    highlights = json.loads((HERE.parent / "docs/research/highlights.json").read_text())
    base = json.loads((HERE / "tour_base.json").read_text())
    pairs = json.loads((HERE / "highlight_positions.json").read_text(), object_pairs_hook=list)
    names = [k for k, _ in pairs]
    check(len(names) == len(set(names)), "duplicate ids in highlight_positions.json")
    placed = {k: dict(val) for k, val in pairs}
    wanted = {h["id"]: h for h in highlights}
    check(not set(wanted) - set(placed), f"missing: {sorted(set(wanted) - set(placed))}")
    check(not set(placed) - set(wanted), f"extra: {sorted(set(placed) - set(wanted))}")

    pos = {}
    for k, item in placed.items():
        REACH[k] = item.get("range", RANGE)
        check(REACH[k] > 0, f"{k}: bad range")
        p = item.get("position")
        good = isinstance(p, list) and len(p) == 3 and all(type(c) in (int, float) and math.isfinite(c) for c in p)
        check(good, f"{k}: position is not three finite numbers")
        check(item.get("confidence") in ("measured", "derived", "approximate"), f"{k}: bad confidence")
        check(bool(item.get("note")), f"{k}: no note")
        if good and k in wanted:
            pos[k] = p

    b, top = base["mapBounds"], v("vimana_tower.total_height")
    for k, (x, y, z) in pos.items():
        check(b["minX"] <= x <= b["maxX"] and b["minY"] <= y <= b["maxY"] and 0 <= z <= top, f"{k}: outside the site")

    ids = sorted(pos)
    for i, a in enumerate(ids):
        for c in ids[i + 1:]:
            d = math.dist(pos[a], pos[c])
            check(d >= SPACING, f"{a} and {c} are {d:.2f} m apart")

    stops = {s["id"]: s for s in base["stops"]}
    far = []
    for k, p in pos.items():
        stop = wanted[k]["stopId"]
        sx, sy, sz = stops[stop]["position"]
        d = math.dist(p, (sx, sy, sz + EYE))
        if d > REACH[k]:
            reason = FAR.get(k) or FAR_STOPS.get(stop)
            check(reason, f"{k}: {d:.1f} m from stop {stop} with no stated reason")
            far.append(f"  {k}: {d:.1f} m from {stop} - {reason}")

    for k, (x0, x1, y0, y1, z0, z1) in rooms(v).items():
        if k in pos:
            x, y, z = pos[k]
            check(x0 < x < x1 and y0 < y < y1 and z0 < z < z1, f"{k}: not inside its room")
    if "returned-bronzes" in pos:
        x, y, _ = pos["returned-bronzes"]
        half = v("ardhamandapa.pillar_side") / 2
        check(all(abs(x - px) > half or abs(y - py) > half for px, py in v("ardhamandapa.pillar_centres_xy")),
              "returned-bronzes: inside a pillar")
    for k in ("linga", "linga-legend"):
        if k in pos:
            x, y, z = pos[k]
            r = math.hypot(x, y)
            check(r > v("sanctum.linga_diameter") / 2, f"{k}: inside the lingam")
            check(z > v("sanctum.floor_z") + v("sanctum.pedestal_height") or r > v("sanctum.pedestal_diameter") / 2,
                  f"{k}: inside the pedestal")

    for k, (level, side) in PASSAGE.items():
        if k not in pos:
            continue
        x, y, z = pos[k]
        amb = f"{level}_ambulatory"
        inner, outer = v(f"{amb}.half_inner"), v(f"{amb}.half_outer")
        across = {"south": -y, "north": y, "west": -x, "east": x}[side]
        along = x if side in ("south", "north") else y
        check(inner < across < outer and abs(along) < outer, f"{k}: not within the {side} {level} passage")
        check(v(f"{amb}.floor_z") < z < v(f"{amb}.ceiling_z"), f"{k}: wrong level")

    for k, p in pos.items():
        if wanted[k]["stopId"] == "vimana-exterior":
            x, y, z = p
            reach = max(abs(x), abs(y))
            check(reach > base_half(v, z),
                  f"{k}: inside the tower wall or base plane ({reach:.2f} <= {base_half(v, z):.2f})")

    check(set(VIEW) == set(wanted), "VIEW table does not match the highlight ids")
    return pos, wanted, stops, far


# ---------------------------------------------------------------- advisory: collision.glb

def load_glb(path):
    """[(name, lo, hi, [triangle, ...])] in Blender axes."""
    raw = path.read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + n])
    blob = raw[20 + n + 8:]

    def read(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        fmt = {5126: "f", 5123: "H", 5125: "I", 5121: "B"}[a["componentType"]]
        width = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        size = struct.calcsize(fmt) * width
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = view.get("byteStride", size)
        return [struct.unpack_from(f"<{width}{fmt}", blob, start + j * stride) for j in range(a["count"])]

    parts = []
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        if {"rotation", "scale", "matrix", "children"} & set(node):
            raise ValueError("node transforms other than translation are not handled")
        t = node.get("translation", (0, 0, 0))
        tris = []
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            pts = [(x + t[0], -(z + t[2]), y + t[1]) for x, y, z in read(prim["attributes"]["POSITION"])]
            index = [i for (i,) in read(prim["indices"])]
            tris += [(pts[index[i]], pts[index[i + 1]], pts[index[i + 2]]) for i in range(0, len(index), 3)]
        cols = list(zip(*(p for tri in tris for p in tri)))
        parts.append((node.get("name", "?"), [min(c) for c in cols], [max(c) for c in cols], tris))
    return parts


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def box_hit(origin, d, lo, hi, far):
    t0, t1 = 0.0, far
    for i in range(3):
        if abs(d[i]) < 1e-12:
            if not lo[i] - 1e-6 <= origin[i] <= hi[i] + 1e-6:
                return False
            continue
        a, b = (lo[i] - origin[i]) / d[i], (hi[i] - origin[i]) / d[i]
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        if t0 > t1 + 1e-9:
            return False
    return True


def raycast(parts, origin, d, far):
    """(distance, part name, leaving) of the first triangle hit, or None."""
    best = None
    for name, lo, hi, tris in parts:
        if not box_hit(origin, d, lo, hi, best[0] if best else far):
            continue
        for a, b, c in tris:
            e1, e2 = sub(b, a), sub(c, a)
            p = cross(d, e2)
            det = dot(e1, p)
            if abs(det) < 1e-12:
                continue
            s = sub(origin, a)
            u = dot(s, p) / det
            if u < -1e-9 or u > 1 + 1e-9:
                continue
            q = cross(s, e1)
            w = dot(d, q) / det
            if w < -1e-9 or u + w > 1 + 1e-9:
                continue
            t = dot(e2, q) / det
            if 1e-6 < t < (best[0] if best else far):
                best = (t, name, dot(cross(e1, e2), d) > 0)
    return best


def inside_solid(parts, p):
    """Names of parts that enclose p: most rays leave through a back face of that part."""
    dirs = [(0.999, 0.031, 0.027), (-0.999, 0.029, 0.033), (0.023, 0.999, 0.037), (0.031, -0.999, 0.021),
            (0.027, 0.035, 0.999), (0.033, 0.025, -0.999)]
    found = []
    for part in parts:
        _, lo, hi, _ = part
        if not all(lo[i] < p[i] < hi[i] for i in range(3)):
            continue
        hits = [raycast([part], p, d, 1000) for d in dirs]
        if sum(1 for h in hits if h and h[2]) >= 4:
            found.append(part[0])
    return found


def line(parts, feet, target):
    eye = (feet[0], feet[1], feet[2] + EYE)
    dist = math.dist(eye, target)
    d = tuple((target[i] - eye[i]) / dist for i in range(3))
    hit = raycast(parts, eye, d, dist)
    return dist, (hit[1] if hit and hit[0] < dist - MARGIN else None)


def advisory(pos, wanted, stops):
    if not GLB.exists():
        print("collision.glb: not found, skipped")
        return
    stamp = datetime.datetime.fromtimestamp(GLB.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    parts = load_glb(GLB)
    solid = [p for p in parts if not p[0].endswith("--bounds")]  # role "bounds": never hides a marker
    print(f"\nADVISORY, collision.glb modified {stamp}, {sum(len(p[3]) for p in parts)} triangles")
    buried = {k: inside_solid(solid, p) for k, p in pos.items()}
    buried = {k: n for k, n in buried.items() if n}
    print(f"markers inside solid geometry: {len(buried)}")
    for k, n in buried.items():
        print(f"  {k}: {', '.join(n)}")

    bad = []
    for k, p in pos.items():
        feet = VIEW[k]
        dist, blocker = line(solid, feet, p)
        floor = raycast(parts, (feet[0], feet[1], feet[2] + 0.4), (0.0, 0.0, -1.0), 5)
        if dist >= REACH.get(k, RANGE) or blocker or not floor or abs(floor[0] - 0.4) > 0.4:
            drop = f"floor {feet[2] + 0.4 - floor[0]:.2f}" if floor else "no floor"
            bad.append(f"  {k}: from {feet} distance {dist:.1f}, blocked by {blocker}, {drop}")
    print(f"markers not visible from their listed viewing spot: {len(bad)}")
    print("\n".join(bad)) if bad else None

    seen, hidden, out = [], [], []
    for k, p in pos.items():
        dist, blocker = line(solid, stops[wanted[k]["stopId"]]["position"], p)
        if dist >= REACH.get(k, RANGE):
            out.append(k)
        elif blocker:
            hidden.append(f"  {k}: behind {blocker}")
        else:
            seen.append(k)
    print(f"from the stop itself: {len(seen)} visible, {len(hidden)} hidden, {len(out)} out of range")
    print("\n".join(hidden)) if hidden else None


def main():
    pos, wanted, stops, far = hard_checks()
    print(f"{len(pos)} positions; {len(far)} beyond their own marker range from their stop:")
    print("\n".join(far))
    try:
        advisory(pos, wanted, stops)
    except Exception as error:  # the model is still changing; never fail the hard checks on it
        print(f"collision.glb check skipped: {error!r}")
    print(f"\nHARD CHECKS: {'PASS' if not failures else 'FAIL'}")
    for message in failures:
        print(f"  {message}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
