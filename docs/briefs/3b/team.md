# Step 3b team rules: the main tower (vimana)

Private hobby 3D walkthrough of the Brihadeeswarar temple, Thanjavur, as it stands today. Blender (Python) builds it, Three.js shows it. Read docs/PLAN.md (contract), then docs/research/tower-front.md (sizes, shapes, confidence). blender/lib/geom.py, shapes.py, context.py and export.py are shared and READ-ONLY; if you need a change there, say so in the report.

Photos, open and study them: reference/downloads/step3/tower-*.jpg, and reference/downloads/step3b/ when it exists. Look-only photos are never textures.

| Worker | Files it owns |
|---|---|
| WALLS (Sonnet) | blender/buildings/vimana.py, base.py |
| TIERS (Neon) | blender/buildings/tower.py |
| CROWN (Sonnet) | blender/buildings/tower_crown.py |
| Carvings (Hydrogen, one each) | blender/lib/carvings/yali.py, kumbha_panjara.py, kudu.py |
| POLISH (Sonnet) | blender/lib/surface.py, export.py, buildings/court.py |
| EAST FRONT (Neon) | blender/buildings/porch.py, mahamandapa.py, ardhamandapa.py |
| FIGURES (Sonnet) | blender/sculpt/figures.py, blender/assets/figures.npz, blender/lib/carvings/figures.py |
| Research (Neon) | docs/research/tower-front.md, courtyard-today.md |

Rules
- Units metres, +X east, +Y north, +Z up, origin at the tower's centre. Read sourced sizes from blender/dimensions.json; do not edit it.
- Sizes: use the study's STOREY FRACTIONS for wall parts, because the model keeps mid_cornice_z (12.60-14.05), which lines up with the painted passage inside.
- Fine detail goes only in Part.vis. Collision stays as simple as it is now. Keep part names, ids, era and confidence.
- No parallel faces closer than 1 cm where they overlap (flicker). No open gaps to the inside.
- Stone material names stay as they are now; surfaces are handled centrally.
- Judge by the OUTLINE from slanted views as well as by measured numbers, and compare with the photo side by side. If your report says "matches", the picture must show it.
- Build only with --only <your modules> --out <your scratch>; never into web/public. Commands are in docs/HANDOFF.md. Keep each check under about a minute.
- No commits, installs, servers or test suites. Do not touch other workers' files or processes. Scratch: /private/tmp/claude-501/s/752084970177/scratchpad/3b/<your name>/
- Neon and Hydrogen sessions end their report with SUPERSET_WORKER_DONE (task, summary, files, checks, handoff), or SUPERSET_WORKER_BLOCKED.

Carving modules all have the same shape: `add(mesh, place, w, h, d, mat)`. `place(u, v, z)` returns a world point: u runs along the wall to the RIGHT as seen by someone facing the wall, v runs outward from the wall, z up; u = 0 is the centre, v = 0 the wall surface, z = 0 the bottom. w, h, d are the full size in metres. Faces must point outward for that viewer (u x z = v).

Decision, 29 Dec: the base follows the photos: lower step 0-2.10 m, upper part 2.10-4.98 m. WALLS makes this change, including the matching entries in dimensions.json (main_base, side_stairs.upper_flight.z_bottom) and the hall and porch bases in base.py. The floor stays at 4.98 m.
