"""Merges tour_base.json, footprints from the dimensions and the highlights into tour.json.

Highlight text comes from docs/research/highlights.json; position, confidence and the optional
range come from blender/highlight_positions.json. The two are joined by id.
"""
import json

STOP_IDS = ["outer-gate", "keralantakan", "rajarajan", "nandi", "mandapa", "sanctum", "painted-passage",
            "karana-gallery", "vimana-exterior", "ganesha", "subrahmanya", "chandikeshwara", "amman",
            "varahi", "cloister"]


def footprints(D):
    def box(x0, x1, y0, y1):
        return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]

    def bounds(path):
        return box(D.v(f"{path}.x_min"), D.v(f"{path}.x_max"), D.v(f"{path}.y_min"), D.v(f"{path}.y_max"))

    half = D.v("main_base.upapitha_width") / 2
    encl = bounds("enclosure")
    out = [("enclosure", "Cloister", encl),
           ("vimana", "Vimana", box(-half, half, -half, half)),
           ("ardhamandapa", "Ardhamandapa", box(half, D.v("ardhamandapa.x_max"), -8.4, 8.4)),
           ("mahamandapa", "Mahamandapa", box(D.v("mahamandapa.x_min"), D.v("mahamandapa.x_max"),
                                             -D.v("mahamandapa.half_width_at_base"), D.v("mahamandapa.half_width_at_base"))),
           ("porch", "Porch", box(D.v("mahamandapa.x_max"), D.v("mukhamandapa_porch.east_part.x_max"), -8.4, 8.4)),
           ("nandi", "Nandi", bounds("nandi_mandapa")),
           ("rajarajan", "Rajarajan gate", bounds("rajarajan_gopuram")),
           ("keralantakan", "Keralantakan gate", bounds("keralantakan_gopuram"))]
    cy, w = D.v("maratha_entrance.centre_y"), D.v("maratha_entrance.width")
    out.append(("maratha", "Outer gate", box(D.v("maratha_entrance.x_min"), D.v("maratha_entrance.x_max"), cy - w / 2, cy + w / 2)))
    labels = {"amman": "Amman", "subrahmanya": "Subrahmanya", "chandikeshvara": "Chandikeshvara",
              "ganesha": "Ganesha", "karuvurar": "Karuvurar", "nataraja_mandapa": "Nataraja hall", "varahi": "Varahi"}
    for key, label in labels.items():
        out.append((key.replace("_", "-"), label, bounds(f"subsidiary_shrines.{key}")))
    return [{"id": i, "label": label, "polygon": poly} for i, label, poly in out]


TEXT = ("id", "title", "stopId", "summary", "body", "status", "sources")  # contract fields only


def _unique(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError(f"duplicate keys: {sorted(k for k in set(keys) if keys.count(k) > 1)}")
    return dict(pairs)


def highlights(here):
    text = json.loads((here.parent / "docs" / "research" / "highlights.json").read_text())
    placed = json.loads((here / "highlight_positions.json").read_text(), object_pairs_hook=_unique)
    ids = [h["id"] for h in text]
    missing, extra = sorted(set(ids) - set(placed)), sorted(set(placed) - set(ids))
    if missing or extra or len(ids) != len(set(ids)):
        raise ValueError(f"highlights do not join: missing positions {missing}, extra positions {extra}")
    out = []
    for h in text:
        where = placed[h["id"]]
        item = {k: h[k] for k in TEXT}
        item["position"], item["confidence"] = where["position"], where["confidence"]
        if "range" in where:
            if not where["range"] > 0:
                raise ValueError(f"{h['id']}: range must be positive")
            item["range"] = where["range"]
        out.append(item)
    return out


def write_tour(D, here, path):
    base = json.loads((here / "tour_base.json").read_text())
    ids = [s["id"] for s in base["stops"]]
    if ids != STOP_IDS:
        raise ValueError(f"tour_base.json stop ids must be {STOP_IDS}, got {ids}")
    notes = highlights(here)
    stops = [{**s, "order": i + 1} for i, s in enumerate(base["stops"])]
    tour = {"spawn": base["spawn"], "stops": stops, "highlights": notes,
            "map": {"bounds": base["mapBounds"], "footprints": footprints(D)}}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(tour, indent=1) + "\n")
    print(f"tour.json: {len(stops)} stops, {len(notes)} highlights")
