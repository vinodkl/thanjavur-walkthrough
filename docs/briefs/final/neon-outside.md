# NEON OUTSIDE (port 5272; scratch .../scratchpad/final/neon-outside/)
Read docs/briefs/final/neon-common.md first. You own blender/buildings/enclosure.py, fort.py, ground.py, trees.py. Earlier brief and review: docs/briefs/final/cloister.md. Photos: reference/downloads/step4/cloister/, sources.txt there.
Round 2 edits are in and build, but NOBODY HAS LOOKED AT THEM. So look first:
1. Real-viewer pictures: outside the outer gate looking west; between the two gates each way; the walkway from the court on the south, north-west corner, inside the walk; courtyard wall from outside; from the hall stair over the walls. Put each beside the matching photo (ye001, ye004, ye007, ye012, rh19, col-long, col-lingams, wall, moat).
2. Fix what is wrong: ground must read as red-brown earth and patchy lawn, not sand; no blocky toy trees or houses in view; walls weathered grey-buff with black streaks; lingams polished and dark; murals faded.
3. Known: `tree-statue-park-017` floats about 3 m (ground is at -6 m there); ditch shrubs must stand on `ground.floor_z(x, y)`; check that is true now for all trees. Total length of the enclosure is 0.20 m over the sourced 240.79: make it exact or explain.
4. Two story dots, four-hundred-dancers and master-carpenter, are hidden behind enclosure-wall--col from the cloister stop: move the dots in blender/highlight_positions.json to where the visitor sees them.
5. Walk the whole cloister and the approach in the collision model; nothing may snag.
Limit: 230,000 static triangles, far trees drawn from shared meshes on top of that.
