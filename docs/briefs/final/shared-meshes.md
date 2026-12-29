# Shared (repeated) meshes, and what VIEWER needs for the trees

## Blender (CLOISTER and others)
`export.py` places one mesh many times. In your `build(ctx)`:

```python
ctx.instances = getattr(ctx, "instances", [])  # trees.py appends too if it finds the list
ctx.instances.append(dict(
    name="cloister-pillar-001",   # unique object name
    key="cloister-pillar",        # one mesh per key; the mesh of the first entry is used
    mesh=pillar,                  # lib.geom.Mesh built round (0, 0, 0)
    position=(x, y, z), turn=radians, scale=(1, 1, 1),
    props=dict(era="chola", part="cloister", confidence="approximate", shared=1)))
```
- `shared=1` makes the viewer draw all copies of a key in one call. Without it each copy is its own draw call.
- `trees.py` runs last in BUILDINGS and keeps an existing list, so the order of modules does not matter.
- Instances have no collision: add it to a Part's `col` yourself.
- Surface materials work. UVs are box-projected in the mesh's own coordinates; instances get no ledge stains
  (but `coping` materials still streak from the mesh's own top edges).
- `blender/check.py` asserts that no node has a transform; it must skip nodes with `shared` (owner: ASSEMBLY/coordinator).

## Planting more trees (CLOISTER's distant tree line)
Reuse the tree models; do not build new meshes. In your `build(ctx)`:

```python
from buildings.trees import instance, prototypes

models = prototypes()   # deterministic, so your copies and trees.py's are the same mesh
ctx.instances = getattr(ctx, "instances", [])
ctx.instances.append(instance("skyline-001", "tiny-a", models, x, y, z, height, crown, turn_radians))
```
- Skyline (beyond about 100 m): `tiny-a`, `tiny-b`, `tiny-c` (84 triangles; three shapes and greens). Mix them.
- Nearer: `far-a` to `far-d` (about 200 triangles).
- `z` is the ground height under the trunk. Names must be unique (the helper prefixes `tree-`).
- Vary height and crown widely (about 0.7x to 1.3x) and turn at random, or the repeats show.
- The part defaults to `trees`; keep it, so overlap checks and the viewer treat them alike.

## VIEWER
- Tree nodes are `tree-<id>` (mesh `tree-<model>`), extras `part: "trees"`, `shared: 1`; one material `tree`
  (glTF MASK, double-sided, extras `cutout`).
- Compression must keep node extras, material extras, alpha mode, the custom (rounded) normals and shared meshes.
  Do not simplify or weld the tree meshes, and do not turn the leaf PNG into JPG. If the tool itself writes
  EXT_mesh_gpu_instancing, the `tree` material is then not dressed (`shareMeshes` skips InstancedMesh): keep
  instancing off in the tool.
- `loaders.ts` `shareMeshes` turns them into InstancedMesh (trees: 15 models, 461 copies, about 107k triangles).
  Each model is culled as one block; that is cheap enough.
- Trunk collision posts are in part `trees` (`tree-trunks--col`): tour paths must go round them.
- **Wind** is already in the leaf shader. Each frame, in main.ts: `import { treeWind } from './loaders.ts';`
  then `treeWind.value = elapsedSeconds;` (skip when `settings.reducedMotion`). Sway is at most 11 cm, none below 2 m,
  phased by tree position. Shadows stay still, so no shadow redraw is needed.
