# EAST FRONT: fixes from the trial build
The whole temple was built and walked through in the real viewer. Pictures: /private/tmp/claude-501/s/752084970177/scratchpad/assembly/b/sheet-north-wall.jpg, sheet-hall-compare.jpg, sheet-views.jpg. You may edit porch.py, mahamandapa.py, ardhamandapa.py and, for point 3, base.py.
1. Serious. mahamandapa.py about lines 249, 252, 270 and 274-277: on the NORTH wall the pilasters, niches and window slits land at negative x. They float in the air west of the tower and the north wall is bare. For north, pass wx, not to_u(wx); the cornice calls are correct. Check ardhamandapa.py and porch.py for the same mistake. Then list every visible part's bounds and confirm nothing lies outside its own building.
2. porch.py side stairs: visitors' feet float 0.25-0.40 m above the visible steps. Move the visible steps up to the walking surface (collision stays), so feet are within 0.05 m.
3. base.py near x 15.5, |y| 14.9: a visible 0.4 m notch under both hall side stairs. Close it.
4. Porch roof edge: from the stair it looks like torn paper (sheet-hall-compare.jpg, bottom row). It must look like a thick slab of old stone: at least 0.2 m of visible edge all round, closed underneath, with only gentle unevenness (3-4 cm, spread over about 1 m) and no points or flaps at the corners.
5. Remove the dark linings inside the hall and the door reveal. The doorway reads dark enough in the real light. Keep the outer door frame.
6. The lions on the stair walls look like stacked boxes from close by. Make them simple rounded crouching lions, up to 1,500 triangles each.
Collision exactly the same. Report in under 100 words with EAST3 in the summary line of the SUPERSET_WORKER_DONE block.
