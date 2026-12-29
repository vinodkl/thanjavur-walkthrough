# TIERS: the thirteen storeys of the tower
Read docs/briefs/3b/team.md, then sections 3, 5, 6 and 7 of docs/research/tower-front.md. You own blender/buildings/tower.py only (the crown is now in tower_crown.py, another worker's file). Scratch: /private/tmp/claude-501/s/752084970177/scratchpad/3b/tiers/.

GOAL: replace the plain steps and block shrines with the real tier design, so the tower reads as the photographed one from 30-80 m: tower-full-face.jpg, tower-tier.jpg, tower-corner.jpg in reference/downloads/step3/, and /private/tmp/claude-501/s/752084970177/scratchpad/mast/c26_11_36.jpg (November 2026, front, look only).
1. Tier heights and widths from dimensions.json and the study. Each tier has a recessed wall with short pilasters, a curved overhanging cornice, and a row of miniature shrines in front.
2. The five shrine types (K, K_s, S, P, B) as reusable functions with real profiles: square domed, barrel-roofed, horseshoe-fronted. Rhythm per tier as in the study's table. They get smaller toward the top; keep detail only where a visitor can see it (tiers 1-3 rich, 4-8 medium, 9-13 simple).
3. Tier 1-2 centre: the dark hatch and the very large horseshoe arch above it, on each face.
4. The outline matters most: straight, steep pyramid sides with a finely stepped edge, no smooth cone and no big plain ledges. Compare outlines against tower-full-face.jpg and tower-corner.jpg.
5. blender/lib/carvings/kudu.py (another worker) gives the small arch; use a stand-in until it exists.
KEEP: the hollow inner shaft, the capstone slab, its top height, and collision exactly as they are (collision may stay the present plain steps while the visible mesh gets the detail).
BUDGET: under 220,000 visible triangles.
CHECK: --only vimana,tower,tower_crown for pictures (vimana is being rebuilt by someone else; if it fails for a moment, use --only tower,tower_crown). Render from the photo angles and from eye height at 30, 60 and 80 m, beside the photos. At least three honest passes. Confirm collision is unchanged.
Subagents: use what your tool offers for small parts if it helps; you answer for the result.
Report in under 200 words with picture paths, triangles, guesses, and what still looks wrong. End with SUPERSET_WORKER_DONE.
