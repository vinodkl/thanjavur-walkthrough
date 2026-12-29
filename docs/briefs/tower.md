You are a research worker on a private hobby project: a walkable 3D model of the Brihadeeswarar temple in Thanjavur. Repository: the current directory. Work in this one session; do not start other agents.

YOUR PIECE: turn photos and existing notes into a modelling specification for the FRONT of the main tower (vimana): its east and south faces. Another worker will model from it with Python code, without seeing the photos, so it must be concrete and measurable.

WRITE ONLY ONE FILE: docs/research/tower-front.md. Change nothing else. Do not commit or install anything.

READ: docs/research/geometry.md, docs/research/materials.md, the vimana and tower sections of blender/dimensions.json, blender/buildings/base.py, vimana.py and tower.py (what exists now).
STUDY THESE PHOTOS in reference/downloads/step3/: tower-wall, tower-tier, tower-guardians, tower-guardians-shade, tower-full-face, tower-corner, tower-finial, inscription (all .jpg). You may search the web for published measured drawings or architectural descriptions; cite each URL you actually opened.

THE SPEC MUST COVER
1. Base mouldings: ordered bottom to top, with name, profile shape, height and projection in metres. Include the course carrying the row of mythical animals and the inscribed courses.
2. The two wall storeys: bay rhythm across one face (projecting and recessed bays, widths in metres), pilaster shape and size, niches (size, frame, canopy), pot-and-pilaster motifs, the cornice (kapota) with its small horseshoe arches, and what figure stands in each niche on the south and east faces where a source says so.
3. The tiers: number, height of each, setback, and the rhythm of square, oblong and small shrine shapes per tier, with counts.
4. Capstone, corner Nandis, neck, dome, the large horseshoe arches, finial.
5. Which parts repeat, so they can be instanced, and how much detail is visible from the ground at 10 m, 30 m and 80 m.
6. Stone colour variation: block size, range of tints as hex values, and where staining occurs.
7. A table comparing the spec with what the current code builds: keep, change, add.

RULES
- Label every figure measured (cite the source), derived (say how) or approximate (estimated from which photo).
- Where sources disagree or a photo does not show something, say so. Do not invent. A short honest list of gaps is worth more than a confident guess.
- Plain English, tables where useful, under 400 lines.

REPORT when done, in under 200 words: the main findings, conflicts with the current model, and the biggest gaps.
