You are one of several workers on a private hobby project: a walkable 3D model of the Brihadeeswarar temple in Thanjavur. Blender (Python) builds it, Three.js shows it. Repository: the current directory. Work in this one session; do not start other agents.

YOUR PIECE: the pavilion (mandapa) that shelters the Nandi bull. Replace the rough boxes in blender/buildings/nandi_pavilion.py with a convincing detailed version, and make its painted ceiling texture.

FILES YOU MAY WRITE (nothing else in the repository, others are being edited by other workers right now):
- blender/buildings/nandi_pavilion.py
- blender/textures/ceiling.jpg (create the folder)
- your scratch folder /private/tmp/claude-501/s/837548585853/scratchpad/pavilion/ (helper scripts, renders)
Do not commit, install anything, or start servers. If you need a change in a shared file, say so in your report.

READ FIRST: blender/lib/geom.py (Mesh, Solid; poly() accepts uv= and smooth=), blender/lib/shapes.py, blender/lib/export.py (material names: use "pavilion-granite" for stone, "ceiling" for the painted panels), blender/lib/context.py, and "nandi_mandapa" in blender/dimensions.json.

REFERENCE PHOTOS (open and study them): reference/downloads/step3/
- pavilion-front.jpg: seen from the WEST, with the flagpole in front
- nandi-side.jpg, nandi-pillar.jpg, nandi-head.jpg, nandi-frontal-1858.jpg: pillars, bracket capitals, beams, ceiling layout
- ceiling-oblique.jpg: Richard Mortel, CC BY 2.0. The ONLY photo you may turn into a texture.
- ceiling-frontal-LOOK-ONLY-bysa.jpg: only for understanding the layout. Never copy pixels from it.

WHAT TO MODEL
- Units metres, +X east, +Y north, +Z up. Footprint x 113.0..125.3, y -6.15..6.15; floor top z 1.95; outer roof top 7.2; raised centre roof top 8.4. Read these from dimensions.json, as the current code does.
- Moulded plinth (several projecting and receding courses, as in the front photo) with dark joints suggested by real recesses.
- 4 x 4 pillars at the offsets in dimensions.json. Composite pillars: square base block, octagonal or sixteen-sided shaft bands between square blocks, and a bracket capital with curved corbels ending in a pendant bud. The pillars around the centre bay are bigger and richer than the outer ones.
- Granite beams on the pillar lines, a flat roof with a thin projecting curved eave (kapota), low parapet lines, and the raised centre bay with stepped corbels as in the front photo.
- The ceiling between beams: painted panels, using material "ceiling" with UVs, facing DOWN. The centre bay is the large panel with the medallion.
- The bull (another worker) occupies x 116.2..122.1, y -1.3..1.3, z 1.95..5.95. Keep that volume clear, and keep the west side open so its head can be seen from x = 108.
- Keep the part name, part id, era and confidence as they are now: ctx.part("nandi-mandapa", "nandi-mandapa", "nayaka", "approximate").
- Collision (Part.col) must stay SIMPLE boxes: plinth, one box per pillar, roof slab, as now. Put fine detail only in Part.vis. Visitors cannot climb the plinth and that must stay true.
- Budget: under 40,000 visible triangles. No coplanar overlapping faces (they flicker): leave at least 1 cm between overlapping parallel surfaces.

THE CEILING TEXTURE
- Correct the perspective of ceiling-oblique.jpg, take the panel with the blue field and medallion, and complete the cut-off half by mirroring. Even out the lighting. Result: one square panel, 2048 x 2048 JPG, quality about 85, no beam stone or black corners in it. ImageMagick ("magick") is installed; Blender's Python has numpy.
- Real colours are deep blue #261d83 and cream #a19e9a. Do not oversaturate.

CHECK YOUR WORK (each takes about 2 seconds):
  B=/Applications/Blender.app/Contents/MacOS/Blender
  $B -b --factory-startup --python-exit-code 1 --python blender/build.py -- --only nandi_pavilion --out /private/tmp/claude-501/s/837548585853/scratchpad/pavilion/build
  $B -b --factory-startup --python blender/preview.py -- /private/tmp/claude-501/s/837548585853/scratchpad/pavilion/build/models/temple.glb /private/tmp/claude-501/s/837548585853/scratchpad/pavilion/front.png 98,-6,4 119,0,4.5
Always use --only and --out exactly like that; never build into web/public. Look at your renders, compare them with the photos, and improve at least three times. Render at least: from the west at eye height, a corner view, and from under the roof looking up at the ceiling.

REPORT when done, in under 250 words: what you built, triangle count, the final render paths, what is guessed rather than seen in the photos, and anything unfinished.
