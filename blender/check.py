"""Measures the exported temple.glb against dimensions.json (tolerance 2 cm).

Reads the GLB bytes itself, so it checks what the viewer will load. Run:
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python blender/check.py
"""
import json
import struct
import subprocess
import tempfile
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "blender"))
sys.dont_write_bytecode = True
from lib.dims import Dims  # noqa: E402

TOLERANCE = 0.02


def squeeze(*args):
    """Runs web/scripts/compress into a temporary file and returns the result's bytes."""
    tool = Path(__file__).resolve().parent.parent / "web" / "scripts" / "compress"
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "temple.glb"
        subprocess.run([str(tool), *map(str, args), str(out)], check=True, stdout=subprocess.DEVNULL)
        return out.read_bytes()


def load(path):
    """name -> (extras, triangles[n,3,3] in Blender axes), plus the primitive count."""
    data = path.read_bytes()
    if b"EXT_meshopt_compression" in data[:20 + struct.unpack_from("<I", data, 12)[0]]:
        data = squeeze("--decode", path)
    magic, _, _ = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, "not a GLB"
    n = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + n])
    binary = data[20 + n + 8:]

    def array(index):
        a = doc["accessors"][index]
        view = doc["bufferViews"][a["bufferView"]]
        dtype = {5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]
        width = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        assert "byteStride" not in view or view["byteStride"] == width * np.dtype(dtype).itemsize
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(binary, dtype, a["count"] * width, start).reshape(-1, width)

    out, primitives, counted = {}, 0, set()
    for node in doc["nodes"]:
        if node.get("extras", {}).get("shared"):  # one mesh placed many times; it has a transform by design
            if node["mesh"] not in counted:  # the viewer draws all copies in one call
                counted.add(node["mesh"])
                primitives += len(doc["meshes"][node["mesh"]]["primitives"])
            continue
        assert not any(k in node for k in ("translation", "rotation", "scale", "matrix")), f"{node['name']}: transform not applied"
        tris = []
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            primitives += 1
            p = array(prim["attributes"]["POSITION"]).astype(float)
            tris.append(p[array(prim["indices"]).ravel()].reshape(-1, 3, 3))
        t = np.concatenate(tris)
        # glTF is Y-up: (x, y, z) here was Blender (x, -z, y)
        out[node["name"]] = (node.get("extras", {}), np.stack([t[..., 0], -t[..., 2], t[..., 1]], -1))
    return out, primitives


def hit(tris, origin, direction):
    """Distance to the nearest triangle along a ray."""
    o, d = np.array(origin, float), np.array(direction, float)
    a, e1, e2 = tris[:, 0], tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    p = np.cross(d, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-9
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o - a
    u = (s * p).sum(1) * inv
    q = np.cross(s, e1)
    v = (q * d).sum(1) * inv
    t = (e2 * q).sum(1) * inv
    ok &= (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-6)
    return t[ok].min() if ok.any() else np.inf


def main():
    D = Dims(ROOT / "blender" / "dimensions.json")
    models = ROOT / "web" / "public" / "models"
    objects, primitives = load(models / "temple.glb")
    rows, floor_rows = [], []

    def row(label, got, want):
        rows.append((label, got, want, abs(got - want) <= TOLERANCE))

    def top(name):
        return objects[name][1][..., 2].max()

    def width(name, centre, axis):
        """Clear width of a void: rays both ways from a point inside it."""
        t = objects[name][1]
        d = [0, 0, 0]
        d[axis] = 1
        return hit(t, centre, d) + hit(t, centre, [-x for x in d])

    def span(name, axis, at, reach):
        """Outer width of a solid: rays inward from both sides."""
        t = objects[name][1]
        faces = []
        for sign in (-1, 1):
            o = list(at)
            o[axis] = sign * reach
            d = [0, 0, 0]
            d[axis] = -sign
            faces.append(o[axis] - sign * hit(t, o, d))
        return faces[1] - faces[0]

    every = np.concatenate([t for _, t in objects.values()])
    row("total height", every[..., 2].max(), D.v("vimana_tower.total_height"))
    # plain wall of a corner bay, clear of the cornices, recesses and projecting bays
    row("vimana wall width E-W", span("vimana-walls", 0, (0, -11.5, 15.0), 40), D.v("vimana_walls.outer_width"))
    row("vimana wall width N-S", span("vimana-walls", 1, (-11.5, 0, 15.0), 40), D.v("vimana_walls.outer_width"))
    # the foot course; higher up the dado and its upright strips stand back from the sourced width
    row("upapitha width", span("main-base", 1, (-5, 0, 0.15), 40), D.v("main_base.upapitha_width"))
    # the flat inscribed course of a corner bay, below the half-round moulding
    row("adhishthana width", span("main-base", 1, (-11, 0, 3.0), 40), D.v("main_base.adhishthana_width"))
    row("sanctum width N-S", width("vimana-walls", (0, 0, 12), 1), D.v("sanctum.width"))
    row("sanctum width E-W", width("vimana-walls", (0, 0, 12), 0), D.v("sanctum.width"))

    encl = objects["enclosure-wall"][1]
    # y 30 is plain wall face; the outer pilasters and niches stand 0.11 to 0.24 m proud of the sourced plan
    w = -70 + hit(encl, (-70, 30, 4), (1, 0, 0))
    e = 200 - hit(encl, (200, 30, 4), (-1, 0, 0))
    s = -80 + hit(encl, (30, -80, 4), (0, 1, 0))
    n = 80 - hit(encl, (30, 80, 4), (0, -1, 0))
    row("enclosure length E-W", e - w, D.v("enclosure.length_ew"))
    row("enclosure width N-S", n - s, D.v("enclosure.width_ns"))
    row("enclosure wall height", top("enclosure-wall"), D.v("enclosure.wall_total_height"))
    row("Keralantakan height", top("keralantakan-gopuram"), D.v("keralantakan_gopuram.height"))
    row("Rajarajan height", top("rajarajan-gopuram"), D.v("rajarajan_gopuram.height"))

    row("Keralantakan passage", width("keralantakan-gopuram", (249, 0, 5), 1), D.v("keralantakan_gopuram.passage_width"))
    row("Rajarajan passage", width("rajarajan-gopuram", (177, 0, 5), 1), D.v("rajarajan_gopuram.passage_width"))
    row("outer arch width", width("maratha-entrance", (277, D.v("maratha_entrance.centre_y"), 2), 1), D.v("maratha_entrance.arch_width"))
    row("great hall east door", width("mahamandapa-walls", (66.3, 0, 7), 1), D.v("mahamandapa.east_door_width"))
    row("great hall inner door", width("mahamandapa-walls", (50.6, 0, 7), 1), D.v("mahamandapa.inner_door_width"))
    row("inner hall east door", width("ardhamandapa-walls", (17.7, 0, 7), 1), D.v("ardhamandapa.east_door_width"))
    for side, name in ((-1, "south"), (1, "north")):
        row(f"{name} side door", width("ardhamandapa-walls", (15.5, side * 7.6, 6), 0), D.v("side_stairs.door_clear_width"))
    row("sanctum entry", width("vimana-walls", (5.6, 0, 7), 1), D.v("sanctum.entry_width"))
    row("sanctum door frame", width("vimana-walls", (4.05, 0, 7), 1), D.v("sanctum.door_jamb_width"))
    row("lower wall opening", width("vimana-walls", (0, -11.5, 8), 0), D.v("vimana_openings.lower_width"))
    row("upper wall opening", width("vimana-walls", (0, -11.5, 16), 0), D.v("vimana_openings.upper_width"))
    row("cloister side entrance", width("enclosure-wall", (0, -60, 2), 0), D.v("enclosure.side_entrances.width"))
    row("pedestal diameter", span("lingam-pedestal", 0, (0, 0, D.v("sanctum.floor_z") + 0.1), 10), D.v("sanctum.pedestal_diameter"))
    row("lingam height", top("lingam") - D.v("sanctum.floor_z"), D.v("sanctum.linga_height"))
    bull = objects["nandi"][1]
    lo, hi = bull.reshape(-1, 3).min(0), bull.reshape(-1, 3).max(0)
    base = D.v("nandi.plinth_z") + 0.3  # above the bull's own slab
    row("Nandi height", hi[2] - base, D.v("nandi.height"))

    # the viewer and the route: every stop's height must be the floor under it
    solid, _ = load(models / "collision.glb")
    ground = np.concatenate([t for _, t in solid.values()])
    tour = json.loads((ROOT / "web" / "public" / "data" / "tour.json").read_text())
    for name, place in [("spawn", tour["spawn"])] + [(s["id"], s) for s in tour["stops"]]:
        x, y, z = place["position"]
        drop = hit(ground, (x + 0.0013, y + 0.0017, z + 0.5), (0, 0, -1))
        got = z + 0.5 - drop
        floor_rows.append((name, got, z, abs(got - z) <= 0.05))

    # the great hall stands on its base: rays just under its floor, between |y| 8.4 and 12.18, meet stone
    hall_x0, hall_x1 = D.v("mahamandapa.x_min"), D.v("mahamandapa.x_max")
    # at z 4.9 the first stone is the base's top ledge, 0.34 m proud of the hall's end
    for side in (-1, 1):
        for y in (8.5, 10.3, 12.1):
            row(f"base under hall west end {side * y:+.1f}", 18 + hit(every, (18, side * y, 4.9), (1, 0, 0)), hall_x0 - 0.34)
    for x in (20.0, 45.0, 66.0):
        row(f"hall base width at x {x:.0f}", span("main-base", 1, (x, 0, 3.0), 40), D.v("main_base.adhishthana_width"))

    bad_tags = [n for n, (x, _) in objects.items()
                if x.get("era") not in ("chola", "pandya", "nayaka", "maratha", "modern", "unknown")
                or x.get("confidence") not in ("measured", "derived", "approximate") or not x.get("part")]

    for label, got, want, ok in rows:
        print(f"{'ok  ' if ok else 'FAIL'} {label:26s} model {got:8.3f}  dimensions {want:8.3f}")
    for name, got, want, ok in floor_rows:
        if not ok:
            print(f"FAIL floor under {name}: {got:.3f}, stop says {want:.3f}")
    print(f"stops and spawn on their floor within 5 cm: {sum(r[3] for r in floor_rows)}/{len(floor_rows)}")
    # the budget is for what visitors download: the compressed file, whether or not it has been compressed yet
    path = models / "temple.glb"
    plain = b"EXT_meshopt_compression" not in path.read_bytes()[:2_000_000]
    size = len(squeeze(path)) if plain else path.stat().st_size
    print(f"objects {len(objects)}, primitives (draw calls, main pass) {primitives}, triangles {len(every)}, temple.glb {size / 1e6:.2f} MB compressed")
    print(f"objects with missing or invalid tags: {bad_tags or 'none'}")
    failed = [r[0] for r in rows if not r[3]] + [r[0] for r in floor_rows if not r[3]] + bad_tags
    if primitives >= 300 or size >= 35e6:
        failed.append("budget")
    if failed:
        raise SystemExit(f"CHECK FAILED: {failed}")
    print("CHECK PASSED")


main()
