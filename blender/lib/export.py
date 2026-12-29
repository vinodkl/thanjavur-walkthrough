"""Turns Parts into Blender objects and writes temple.glb and collision.glb."""
from pathlib import Path

import bpy

from . import surface

TEXTURES = Path(__file__).resolve().parent.parent / "textures"

# name: (sRGB hex, roughness, metallic[, colour texture in blender/textures/, which replaces the hex])
# The hex is the surface's average colour. Scans, joints and weathering are set up in surface.py.
MATERIALS = {
    "linga-stone": ("#1d1c1b", 0.3, 0.0),        # the great linga: dark, oiled stone
    "cloth": ("#cbbd9c", 0.9, 0.0),              # cloth and jasmine on the linga
    "lamp-flame": ("#ffb54d", 0.6, 0.0),         # oil-lamp flames (glow, see EMISSIVE)
    "mural-red": ("#8c6049", 0.9, 0.0),
    "mural-wall-a": ("#ffffff", 0.92, 0.0, "mural-wall-a.jpg"),  # painted passage (tools/passage_textures.py)
    "mural-wall-b": ("#ffffff", 0.92, 0.0, "mural-wall-b.jpg"),
    "mural-chola-dakshinamurti": ("#ffffff", 0.9, 0.0, "mural-chola-dakshinamurti.jpg"),  # CC0 photos, Chola panels (Halama)
    "mural-chola-sundarar": ("#ffffff", 0.9, 0.0, "mural-chola-sundarar.jpg"),
    "mural-chola-nataraja": ("#ffffff", 0.9, 0.0, "mural-chola-nataraja.jpg"),
    "mural-chola-tripurantaka": ("#ffffff", 0.9, 0.0, "mural-chola-tripurantaka.jpg"),
    "granite": ("#8f735f", 0.85, 0.0),           # walls, pillars, floors
    "granite-tier": ("#9a7a5c", 0.9, 0.0),       # carved tower tiers
    "granite-base": ("#a08774", 0.8, 0.0),       # inscribed base courses
    "granite-dark": ("#5c4d42", 0.85, 0.0),      # door frames, sculpture, sanctum
    "pavilion-granite": ("#80644c", 0.85, 0.0),
    "fort-stone": ("#6a4c3d", 0.95, 0.0),        # small dark red-brown blocks
    "nandi-stone": ("#575048", 0.5, 0.0),
    "path-granite": ("#878077", 0.7, 0.0),
    "ceiling": ("#ffffff", 0.8, 0.0, "ceiling.jpg"),
    "stucco": ("#b08a6c", 0.9, 0.0),             # gopuram and shrine upper tiers
    "whitewash": ("#c0a487", 0.9, 0.0),          # cloister plaster: cream to ochre, streaked
    "painted": ("#a4553c", 0.8, 0.0),
    "brick": ("#835f4b", 0.85, 0.0),             # courtyard paving
    "grass": ("#687a3e", 1.0, 0.0),
    "sand": ("#b09470", 1.0, 0.0),
    "water": ("#3f6468", 0.2, 0.0),
    "gilded": ("#8a6a30", 0.45, 0.8),             # tarnished old gold: all the finials
    "mast-bronze": ("#554239", 0.42, 0.7),         # flagpole: roofed cap and finial
    "mast-copper": ("#c27f5c", 0.34, 0.35),        # polished hammered copper (low metal: no reflection map)
    "mast-copper-dark": ("#7d4d38", 0.38, 0.45),   # rings and the mid-shaft sleeve
    "mast-brass": ("#8c7048", 0.42, 0.5),          # columns and trim of the shrine at the foot; old, not bright
    "mast-relief": ("#8a4e37", 0.46, 0.4),         # red-brown copper relief panels
    "court-brick": ("#94705e", 0.88, 0.0),         # flat clay paving of the court
    "walk-granite": ("#958576", 0.72, 0.0),        # granite flag walks, pale warm grey
    "shrine-buff": ("#a8957c", 0.88, 0.0),       # paler buff stone of the later shrines
    "shrine-weathered": ("#6f6355", 0.92, 0.0),  # their weathered upper stone
    "walk-granite-ns": ("#958576", 0.72, 0.0),
    "lawn": ("#647040", 1.0, 0.0),
    "granite-inscribed": ("#97796a", 0.8, 0.0),    # written-over base courses
    "tree": ("#5f7338", 0.82, 0.0, "tree-atlas.png"),  # leaves, bark and coconuts in one sheet (buildings/trees.py)
}
# The gate towers: weathered stucco, its shaded recesses, browner base stone, paler guardians, door wood.
MATERIALS["gate-stucco"] = ("#a17f63", 0.92, 0.0)
MATERIALS["gate-shade"] = ("#705b4b", 0.94, 0.0)
MATERIALS["gate-stone"] = ("#8d6b52", 0.88, 0.0)
MATERIALS["gate-guardian"] = ("#a68a70", 0.85, 0.0)
MATERIALS["gate-wood"] = ("#5a3d2a", 0.8, 0.0)
CUTOUT = {"tree": 0.4}  # see-through where the picture's alpha is below this; drawn from both sides


# Inside the great hall and front hall: grey granite, and the soot-dark stone slabs overhead.
MATERIALS["hall-granite"] = ("#6d5f52", 0.55, 0.0)
MATERIALS["hall-ceiling"] = ("#2b2622", 0.7, 0.0)
MATERIALS["hall-upper"] = ("#4c4138", 0.58, 0.0)        # oily, nearly black up among the brackets
MATERIALS["hall-inscribed"] = ("#6d5f52", 0.55, 0.0)
MATERIALS["hall-flake"] = ("#56504a", 0.9, 0.0)         # pale flakes on the sooty ceiling
MATERIALS["hall-floor"] = ("#584c42", 0.38, 0.0)        # worn, slightly polished slabs
MATERIALS["hall-floor-dark"] = ("#453b34", 0.45, 0.0)
MATERIALS["hall-joint"] = ("#1d1815", 0.9, 0.0)

# Dry-moat retaining walls: the hall's dark tones, but matt, or the sunlit wall looks wet.
for _n in ("floor-dark", "upper", "ceiling", "floor", "flake"):
    MATERIALS[f"moat-granite-{_n}"] = (MATERIALS[f"hall-{_n}"][0], 0.97, 0.0)


# Cloister, fort and town (CLOISTER)
MATERIALS.update({
    "cloister-weathered": ("#958878", 0.92, 0.0), "fort-earth": ("#a0684a", 1.0, 0.0),
    "mural-ground": ("#c9b595", 0.9, 0.0), "mural-faded-red": ("#a97561", 0.9, 0.0),
    "mural-faded-green": ("#8b8d6c", 0.9, 0.0), "mural-faded-ochre": ("#ac8c62", 0.9, 0.0),
    "mural-faded-blue": ("#8c9193", 0.9, 0.0),
    "town-cream": ("#b3a894", 0.95, 0.0), "town-grey": ("#99958c", 0.95, 0.0), "town-ochre": ("#a8917a", 0.95, 0.0),
    "town-blue": ("#8f9a9c", 0.95, 0.0), "town-tile": ("#8d6252", 0.9, 0.0), "town-roof": ("#8b857c", 0.95, 0.0),
    "town-window": ("#514d49", 0.8, 0.0),
})


def _linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _image(mat, filename, data=False):
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(TEXTURES / filename), check_existing=True)
    if data:
        node.image.colorspace_settings.name = "Non-Color"
    return node


def _scan(mat, bsdf, spec, rgb, rough):
    """Base colour x neutral scan, plus the scan's normal and roughness maps."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    stem = f"surface-{spec['set']}"
    mix = nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1
    links.new(_image(mat, f"{stem}-color.jpg").outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (*[min(1, c / surface.MEAN) for c in rgb], 1)
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nodes.new("ShaderNodeNormalMap")
    bump.inputs["Strength"].default_value = spec["normal"]
    links.new(_image(mat, f"{stem}-normal.jpg", True).outputs["Color"], bump.inputs["Color"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    split = nodes.new("ShaderNodeSeparateColor")
    links.new(_image(mat, f"{stem}-arm.jpg", True).outputs["Color"], split.inputs["Color"])
    scale = nodes.new("ShaderNodeMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = min(1, rough / surface.ROUGH)
    links.new(split.outputs["Green"], scale.inputs[0])
    links.new(scale.outputs["Value"], bsdf.inputs["Roughness"])
    links.new(split.outputs["Blue"], bsdf.inputs["Metallic"])  # black; lets the exporter keep the JPG as it is


def _material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    hexcol, rough, metal, *texture = MATERIALS[name]
    rgb = [_linear(int(hexcol[i:i + 2], 16) / 255) for i in (1, 3, 5)]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = name not in CUTOUT
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    mat.diffuse_color = (*rgb, 1)
    if name == "lamp-flame":  # flames light themselves
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
        bsdf.inputs["Emission Strength"].default_value = 3.0
    spec = surface.SURFACES.get(name)
    if texture:
        image = _image(mat, texture[0])
        mat.node_tree.links.new(image.outputs["Color"], bsdf.inputs["Base Color"])
        if name in CUTOUT:  # the node pattern the glTF exporter reads as alphaMode MASK
            below, keep = (mat.node_tree.nodes.new("ShaderNodeMath") for _ in range(2))
            below.operation, keep.operation = "LESS_THAN", "SUBTRACT"
            below.inputs[1].default_value, keep.inputs[0].default_value = CUTOUT[name], 1
            mat.node_tree.links.new(image.outputs["Alpha"], below.inputs[0])
            mat.node_tree.links.new(below.outputs["Value"], keep.inputs[1])
            mat.node_tree.links.new(keep.outputs["Value"], bsdf.inputs["Alpha"])
            mat["cutout"] = True  # for web/src/loaders.ts
            # times the vertex colour "shade" (COLOR_0): darker leaves inside a crown, a tone per tree model
            tone, mix = mat.node_tree.nodes.new("ShaderNodeVertexColor"), mat.node_tree.nodes.new("ShaderNodeMix")
            tone.layer_name, mix.data_type, mix.blend_type = "shade", "RGBA", "MULTIPLY"
            mix.inputs["Factor"].default_value = 1
            mat.node_tree.links.new(image.outputs["Color"], mix.inputs["A"])
            mat.node_tree.links.new(tone.outputs["Color"], mix.inputs["B"])
            mat.node_tree.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    elif spec and "set" in spec:
        _scan(mat, bsdf, spec, rgb, rough)
    if spec:
        mat["surface"] = {k: list(v) if isinstance(v, tuple) else v for k, v in spec.items()
                          if k not in ("set", "tile", "normal", "coping")}
    return mat


def _object(name, mesh, collection, materials=True, ledges=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(mesh.verts, [], mesh.faces)
    if materials:
        mats = [surface.OVERRIDES.get((name, m), m) for m in mesh.mats]
        names = sorted(set(mats))
        for n in names:
            me.materials.append(_material(n))
        me.polygons.foreach_set("material_index", [names.index(n) for n in mats])
        if mesh.uvs or any(n in surface.SURFACES for n in names):
            corners = [surface.corner_data(mesh, i, m, ledges, "pillars" in name) for i, m in enumerate(mats)]
            for layer, uv_name in enumerate(("UVMap", "marks")):
                flat = []
                for poly in me.polygons:  # loops run face by face, corner by corner
                    for u, v in corners[poly.index][layer]:
                        # glTF flips v on the way out; marks must arrive unflipped.
                        flat += (u, v if layer == 0 else 1 - v)
                me.uv_layers.new(name=uv_name).data.foreach_set("uv", flat)
    if materials and mesh.smooth:
        me.polygons.foreach_set("use_smooth", [i in mesh.smooth for i in range(len(mesh.faces))])
    me.update()
    obj = bpy.data.objects.new(name, me)
    collection.objects.link(obj)
    return obj


def _instances(instances, collection):
    """Objects that share one mesh each (trees): the GLB stores the mesh once and a transform per object."""
    meshes, tris = {}, 0
    for i in instances:
        me = meshes.get(i["key"])
        if me is None:
            first = _object(i["key"], i["mesh"], collection, ledges=surface.Ledges([]))
            me = meshes[i["key"]] = first.data
            bpy.data.objects.remove(first)
            shades = getattr(i["mesh"], "shades", None)  # optional, one colour per face
            if shades:
                me.color_attributes.new("shade", "FLOAT_COLOR", "CORNER").data.foreach_set(
                    "color", [v for p in me.polygons for _ in p.vertices for v in (*shades[p.index], 1.0)])
            normals = getattr(i["mesh"], "normals", None)  # optional, one per face corner (round tree crowns)
            if normals:
                me.normals_split_custom_set([n for f in range(len(i["mesh"].faces)) for n in normals[f]])
        obj = bpy.data.objects.new(i["name"], me)
        collection.objects.link(obj)
        obj.location, obj.rotation_euler, obj.scale = i["position"], (0, 0, i["turn"]), i["scale"]
        for key, value in i["props"].items():
            obj[key] = value
        tris += sum(len(f) - 2 for f in i["mesh"].faces)
    for key, me in meshes.items():
        print(f"  {key}: {sum(len(p.vertices) - 2 for p in me.polygons)} triangles")
    print(f"instances: {len(instances)} objects from {len(meshes)} meshes, {tris} triangles drawn")


def export(context, out_dir):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    visible = bpy.data.collections.new("visible")
    collision = bpy.data.collections.new("collision")
    for c in (visible, collision):
        bpy.context.scene.collection.children.link(c)
    ledges = surface.Ledges([p.vis for p in context.parts.values()])
    for p in context.parts.values():
        if p.vis:
            obj = _object(p.name, p.vis, visible, ledges=ledges)
            obj["era"], obj["part"], obj["confidence"] = p.era, p.part, p.confidence
        if p.col:
            _object(p.name + "--col", p.col, collision, materials=False)
        if p.bounds:
            _object(p.name + "--bounds", p.bounds, collision, materials=False)["role"] = "bounds"
    _instances(getattr(context, "instances", []), visible)

    out_dir.mkdir(parents=True, exist_ok=True)
    common = dict(export_format="GLB", export_yup=True, export_apply=False, export_animations=False,
                  export_cameras=False, export_lights=False, use_selection=True)
    for collection, filename, extra in (
        (visible, "temple.glb", dict(export_extras=True, export_normals=True, export_texcoords=True, export_materials="EXPORT",
                                export_image_format="WEBP", export_image_quality=75)),
        (collision, "collision.glb", dict(export_extras=True, export_normals=False, export_texcoords=False, export_materials="NONE")),
    ):
        bpy.ops.object.select_all(action="DESELECT")
        for obj in collection.objects:
            obj.select_set(True)
        path = out_dir / filename
        path.unlink(missing_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(path), **common, **extra)
        if not path.exists() or path.stat().st_size < 1000:
            raise RuntimeError(f"export failed: {path}")
        meshes = [m for p in context.parts.values() for m in ([p.vis] if collection is visible else [p.col, p.bounds])]
        tris = sum(len(f) - 2 for m in meshes for f in m.faces)
        print(f"{filename}: {len(collection.objects)} objects, {tris} triangles, {path.stat().st_size / 1e6:.2f} MB")
