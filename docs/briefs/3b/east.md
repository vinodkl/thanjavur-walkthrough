# EAST FRONT: the hall front, porch and stair, as seen from Nandi
Read docs/briefs/3b/team.md, then your own updated docs/research/tower-front.md (east approach). You now BUILD: you own blender/buildings/porch.py, mahamandapa.py and ardhamandapa.py. Scratch: /private/tmp/claude-501/s/752084970177/scratchpad/3b/east/.

GOAL: the view in reference/downloads/step3b/east-front-nandi-view-tiers.jpg, east-front-porch-stair.jpg and south-east-hall-porch-vimana.jpg, seen from about x = 100, eye 1.6 m above the platform.
1. Porch: the big double-curved ribbed stone roof (kodungai) with its thin drooping edge, main part and lower wings; the carved row above it; the carved pillars with brackets; the railing between them.
2. Front stair: 17 steps, sloping solid side walls with the coiled foot and the lion shoulder.
3. Hall front (mahamandapa): wall with pilasters, niches with frames (figures come from blender/lib/carvings/figures.py when it exists; stand-in until then), the heavy uneven cornice, and the two plain high parapets with the gap in the middle.
4. Behind the gap: the orange-plastered front of the inner hall with its two dark openings one above the other, pilasters and small relief panels, rising to meet the tower. The very large horseshoe arch and figure row above belong to TIERS (tower.py).
5. The long south and north outer walls of the halls: simple pilaster rhythm and cornice, less detail.
KEEP: every inside room, floor, doorway, ceiling and all collision exactly as they are. Visitors walk up this stair and through these halls. The stair stays a ramp in collision. base.py (all platforms) belongs to WALLS.
BUDGET: under 120,000 visible triangles.
CHECK: --only base,porch,mahamandapa,ardhamandapa,vimana,tower,tower_crown for pictures (others are editing base, vimana and tower at the same time; leave out what fails). Camera angles of the three photos, side by side. At least three honest passes, outlines first. Confirm collision is unchanged.
Report in under 200 words with picture paths, triangles, guesses, what still looks wrong. End with SUPERSET_WORKER_DONE.
