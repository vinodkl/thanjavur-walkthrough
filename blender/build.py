"""Builds the greybox. Run:
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python blender/build.py -- [--only part,part]
"""
import argparse
import importlib
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True

from lib.context import Context  # noqa: E402
from lib.dims import Dims  # noqa: E402

# Each module has build(ctx). Later phases replace one at a time.
BUILDINGS = ["ground", "fort", "gopurams", "enclosure", "court", "nandi_pavilion", "nandi_bull", "base", "porch", "mahamandapa",
             "ardhamandapa", "vimana", "passage", "gallery", "tower", "tower_crown", "sanctum", "shrines", "trees"]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="comma-separated building modules (writes to blender/out/)")
    ap.add_argument("--out", default="", help="output directory for the GLBs and tour.json")
    args = ap.parse_args(argv)
    only = [x for x in args.only.split(",") if x]
    unknown = set(only) - set(BUILDINGS)
    if unknown:
        raise SystemExit(f"unknown building(s) {sorted(unknown)}; choose from {BUILDINGS}")

    start = time.time()
    ctx = Context(Dims(HERE / "dimensions.json"))
    for name in only or BUILDINGS:
        importlib.import_module(f"buildings.{name}").build(ctx)

    from lib.export import export
    from lib.tour import write_tour
    # A partial build must never replace the real assets.
    public = Path(args.out).resolve() if args.out else (HERE / "out" if only else ROOT / "web" / "public")
    export(ctx, public / "models")
    write_tour(ctx.D, HERE, public / "data" / "tour.json")
    print(f"build finished in {time.time() - start:.1f} s -> {public}")


main()
