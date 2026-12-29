# PAVILION: review, round 1

The painted ceiling, the simple collision boxes and the stepped brackets are good. Keep them. The building itself does not match `reference/downloads/step3/pavilion-front.jpg` yet. Open that photo beside your `west_eye.png` and fix the points below, in this order.

Scale used: the front pillar row is about 11.5 m wide = 990 px in the photo, so about 86 px per metre. All figures are estimates from the photo, good to about 10-15%.

1. **Roof edge.** Part of this was my brief's mistake: it asked for a projecting curved eave, and the photo has none on this pavilion. The side roofs end in a deep, plain stone beam (about 0.7 m high) with a thin flat lip on top, almost flush with the outer faces of the corner pillars (overhang 0.15 m at most). Remove the wide curved eaves and the dentil row, on the raised centre too.
2. **Outer pillars look like stacked beads.** In the photo they are slender (about 0.4 m), tall and nearly straight-sided. Make the square blocks and the shaft almost the same width (blocks project 2-3 cm at most) and show the bands by shallow carving, not by silhouette. Smaller capitals, short brackets.
3. **Centre opening is too narrow, its piers too light.** In the photo each front centre pier covers about 2.0 to 3.2 m from the axis, so the clear opening is about 4 m at the floor. Move the centre pillar rows to about y = +/-2.6 (now 1.9) and make those piers about 1.2 m wide north-south: a solid square pier with an engaged carved figure/bracket side facing the opening. Keep the x offsets as they are. The bull's clear volume from the original brief still applies.
4. **Corbels over the opening.** Heavy stepped brackets lean inward from both piers, one course above another, to roughly 1.6-1.7 m from the axis at the top. The gap above them runs right up to the raised slab.
5. **Raised centre.** Not one neat box: it steps up in big plain blocks. About 7.1 m wide at the lower step (just above the side roofs), about 6.4 m at the next, then a long plain top slab about 0.45 m thick. Slightly uneven block ends are right for this building.
6. **Plinth.** The photo shows fewer, larger parts: a thick floor slab, a deep shadowed recess, a tall plain wall of big blocks, and a wide projecting base course. Remove the row of small evenly spaced pilasters.
7. **Ceiling colour.** Measure the blue field in ceiling.jpg against #261d83; it looks brighter and more violet. Bring it to the target.

FILES: as before, plus ONE addition: in `blender/dimensions.json`, inside `nandi_mandapa` only, you may add `pillar_grid_y_offsets` ([-5.4, -2.6, 2.6, 5.4], approximate, source photo_nandi, with a note). Change no other entry. Never build into web/public.

Do not add the free-standing pier and post that stand in front of the plinth in the photo; I will list them as left out.

Your subagent tool cannot pick Hydrogen; that is fine, work alone or with what it offers.

CHECK: same rules as before (under 40,000 triangles, no overlapping parallel faces, simple collision, plinth not climbable). Render again, including one view that matches the photo's camera: camera about 100,0,7 looking at 119,0,4.5. Put it side by side with the photo as `compare.png`, look at it honestly, and do at least two improvement passes. Report under 200 words with the SUPERSET_WORKER_DONE block, listing which of points 1-7 are fixed and which are not.
