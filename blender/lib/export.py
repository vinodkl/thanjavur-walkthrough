"""Turns Parts into Blender objects and writes temple.glb and collision.glb."""
import bpy

# name: (sRGB hex, roughness, metallic)
MATERIALS = {
    "granite": ("#a39c92", 0.9, 0.0),
    "granite-dark": ("#6b6660", 0.9, 0.0),
    "stucco": ("#c9a589", 0.85, 0.0),
    "painted": ("#a4553c", 0.8, 0.0),
    "brick": ("#a86e50", 0.95, 0.0),
    "grass": ("#687a3e", 1.0, 0.0),
    "sand": ("#bda27c", 1.0, 0.0),
    "water": ("#3f6468", 0.2, 0.0),
    "gilded": ("#d4a93c", 0.35, 0.35),
    "whitewash": ("#e6dfd0", 0.9, 0.0),
}


def _linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    hexcol, rough, metal = MATERIALS[name]
    rgb = [_linear(int(hexcol[i:i + 2], 16) / 255) for i in (1, 3, 5)]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    mat.diffuse_color = (*rgb, 1)
    return mat


def _object(name, mesh, collection, materials=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(mesh.verts, [], mesh.faces)
    if materials:
        names = sorted(set(mesh.mats))
        for n in names:
            me.materials.append(_material(n))
        me.polygons.foreach_set("material_index", [names.index(n) for n in mesh.mats])
    me.update()
    obj = bpy.data.objects.new(name, me)
    collection.objects.link(obj)
    return obj


def export(context, out_dir):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    visible = bpy.data.collections.new("visible")
    collision = bpy.data.collections.new("collision")
    for c in (visible, collision):
        bpy.context.scene.collection.children.link(c)
    for p in context.parts.values():
        if p.vis:
            obj = _object(p.name, p.vis, visible)
            obj["era"], obj["part"], obj["confidence"] = p.era, p.part, p.confidence
        if p.col:
            _object(p.name + "--col", p.col, collision, materials=False)
        if p.bounds:
            _object(p.name + "--bounds", p.bounds, collision, materials=False)["role"] = "bounds"

    out_dir.mkdir(parents=True, exist_ok=True)
    common = dict(export_format="GLB", export_yup=True, export_apply=False, export_animations=False,
                  export_cameras=False, export_lights=False, export_texcoords=False, use_selection=True)
    for collection, filename, extra in (
        (visible, "temple.glb", dict(export_extras=True, export_normals=True, export_materials="EXPORT")),
        (collision, "collision.glb", dict(export_extras=True, export_normals=False, export_materials="NONE")),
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
