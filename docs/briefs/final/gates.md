# GATES: Rajarajan and Keralantakan gate towers
gopurams.py is a rough block model. Turn both into the real ones; every visit starts here.
- Rajarajan gate (inner, x 169-185.5): stone base with mouldings, pilasters, rows of relief panels low on the outer (east) face, deep passage with side platforms and pillars, big doorway, two giant monolithic guardians about as tall as the sourced value, three stucco tiers, barrel roof with end arches and finials.
- Keralantakan gate (outer, x 240.4-258): stone base, five stucco tiers crowded with niches, small shrines and figures, barrel roof, finials.
- Real colours: weathered cream/grey-brown stucco, not bright paint, unless today's photos show otherwise (docs/research/materials.md).
- FIGURES is making `gate_guardian_left`, `gate_guardian_right`, and small stucco figures `stucco_seated`, `stucco_standing` for lib/carvings/figures.py add(). Until `figures.NAMES` has them use dvarapala_left/right and deity_slim, and switch over automatically.
- Existing shapes to reuse: barrel roofs and miniature shrines in tower.py, kudu arches.
- Keep the walk through both passages clear and level as now. Rounded, broken outline matters more than small detail: the towers must not read as stacked boxes.
Budget 130,000 triangles for both, guardians included.
