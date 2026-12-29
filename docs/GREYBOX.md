# Greybox build spec (phase 2)

> Built 29 Dec 2026. Kept for the rulings below. Its test criteria no longer apply (see PLAN.md, Testing).

Goal: the whole complex at true size in plain shapes, walkable from the causeway to the lingam, both passages, and all round the tower. Judge scale and route, not beauty.

## Architecture
- `blender/lib/` helpers (dimension loader, box/prism/stair/ramp/cylinder makers, tagging, export); one module per building in `blender/buildings/`; `blender/build.py` runs headless and writes both GLBs. Later phases replace one building module at a time.
- Command: `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python blender/build.py -- [--only part,part]`
- Read every sourced figure from `dimensions.json`. Design choices the file does not cover go in a clearly named constant with a one-line reason, and the object is tagged `approximate`.
- An object's `confidence` is the weakest confidence among the figures that shape it.
- Amman shrine core: era `pandya`.
- Repeated parts (pillars, ridge Nandis, niches) share mesh data and join sensibly: target under 300 draw calls and under 40 MB for temple.glb.
- Simple flat materials only: granite, painted stucco, brick paving, grass, sand, water, gilded metal, whitewash. No image textures.
- Keep a separate named part per later addition, so it can be hidden for 1010 CE without leaving a hole.

## Orchestrator's rulings
- Vimana height: 63.40 m, one parameter.
- The model stays in temple axes. True east lies 20.05 degrees clockwise from +X seen from above; only the sun uses this.
- Ardhamandapa: the two southern pillars at y -4.36 and -1.41 fall inside the inferred stair. Absorb them into the stair's solid side walls; leave each flight at least 0.75 m clear. Tag the stair and those walls `approximate`.
- The stair shaft passes through the ceiling (12.6) and upper floor (13.2), then a doorway goes west through the 3.19 m vimana wall into the upper passage. Model all of it as openings, with headroom of at least 2.0 m.
- The sanctum is open to the hollow tower, closed at the top.
- Lingam and pedestal are plain, dignified forms at the stated sizes. The visitor can walk right round them but not onto them.
- Upper passage: 108 panel positions, 81 raised and 27 blank. Lower passage: 3 large sculpture placeholders.
- Collision: ramps for all stairs, no gap or lip above 0.15 m on the route, guard edges on high drops the visitor could walk off, invisible bounds so nobody leaves the site or enters the moat.

## Tour base
`blender/tour_base.json`: spawn on the causeway outside the Maratha gate looking west at the tower, stops, and map footprints generated from the dimensions. A script merges it with highlights into `web/public/data/tour.json`; highlights are placed in a separate task, so accept an empty list.
Stop ids in order: outer-gate, keralantakan, rajarajan, nandi, mandapa, sanctum, painted-passage, karana-gallery, vimana-exterior, subrahmanya, amman, chandikeshwara, ganesha, varahi, cloister.

## Done when
1. Build runs from a clean checkout in one command, and fails loudly on error.
2. A check script measures the exported GLB against dimensions.json (total height, vimana width, sanctum width, enclosure, gopuram heights, door widths) within 2 cm.
3. A browser test on the real files walks the full route using movement input, not teleports: causeway -> three gates -> round Nandi -> porch stair -> halls -> sanctum -> round the lingam -> lower passage -> stair -> upper passage -> back down -> side door -> right round the tower -> each shrine -> cloister. It asserts position and floor height at each waypoint.
4. Walls block at sampled points on every building.
5. Frame rate on the real model, measured alone at 3024x1954.
6. Screenshots at every stop plus an aerial view, opened and inspected.
