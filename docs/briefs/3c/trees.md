# TREES: the trees and shrubs seen from the finished area (step 3c)
Read docs/PLAN.md (contract), docs/research/courtyard-today.md (sections 3 and 5; newest and wins any conflict), docs/research/surroundings.md and surroundings.json.

GOAL: standing at Nandi, on the front stair, or in the courtyard, the greenery looks like the November 2026 photos: a row of tall coconut palms above the south cloister roof, a few large round trees inside, and other treetops over the walls.

YOU OWN: a new blender/buildings/trees.py (add "trees" at the end of BUILDINGS in blender/build.py), new texture files named blender/textures/tree-*, tree entries in docs/research/surroundings.json, and new tree materials in blender/lib/export.py and web/src/loaders.ts (additions only; another worker edits the ground materials there later). Credits for any borrowed picture or model go in web/src/credits.ts.
Someone is running final checks until the coordinator says otherwise: do NOT edit web/src before you are told. Work in Blender and scratch first: /private/tmp/claude-501/s/752084970177/scratchpad/3c/trees/.

BUILD
1. Coconut palm (3 variants), neem (2), a big round broadleaf (2), golden shower tree, leaning vanni on its two masonry props, small umbrella tree, clipped shrub. Shapes from the photos listed in the research, looked at with your own eyes. Real trunks and boughs, with leaves as cut-out cards; shape the lighting normals so crowns look round, not like flat cards.
2. Leaf pictures: paint them with a script, or use CC0 / CC BY sources that allow changes, with credit. LOOK-ONLY photos never become textures. Free sources only, no accounts, no sign-ups.
3. Position every court tree from the research. Coconut palms outside the south wall and other treetops outside: use the JSON positions; anything not measured is tagged confidence "approximate". Vary turn, height and lean.
4. Repeated trees must share one mesh in the GLB (instances), not copies. If export.py joins or copies meshes, find the smallest change that keeps them shared. Report file size added: aim for under 4 MB.
5. Collision: a simple post for each trunk inside the court, nothing for leaves.
6. Gentle wind sway is welcome later, in the viewer; leave it out for now but say how you would do it.
BUDGET: under 1,000 triangles per tree, under 150,000 drawn in total; watch the cost of overlapping see-through leaves.

CHECK: beside the photos: view from the raised platform to the south cloister with its palms, the neem by the Amman shrine, the big south-west tree, and a tree from 3 m. No tree through a building or wall. At least three honest passes. No test suites, no commit, never write web/public.
Report in under 200 words: picture paths, triangles, megabytes, guesses, what still looks wrong.
