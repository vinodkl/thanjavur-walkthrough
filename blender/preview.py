"""Quick lit render of any exported GLB, for checking shapes and textures.
  Blender -b --factory-startup --python blender/preview.py -- file.glb out.png camx,camy,camz tx,ty,tz [lens mm]
Coordinates are the build's own (+X east, +Y north, +Z up).
"""
import sys

import bpy
from mathutils import Vector

glb, out, cam, target, *lens = sys.argv[sys.argv.index("--") + 1:]
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj)
bpy.ops.import_scene.gltf(filepath=glb)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1400, 1000
scene.render.filepath = out
world = scene.world or bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
background.inputs["Color"].default_value = (0.75, 0.8, 0.9, 1)
background.inputs["Strength"].default_value = 0.9
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3
sun.data.angle = 0.05
pos, aim = (Vector([float(v) for v in t.split(",")]) for t in (cam, target))
# Light comes from over the viewer's left shoulder, so any view is readable.
view = (aim - pos).normalized()
sun.rotation_euler = (view + Vector((view.y, -view.x, 0)) * 0.7 + Vector((0, 0, -0.6))).to_track_quat("-Z", "Y").to_euler()
camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
camera.data.lens = float(lens[0]) if lens else 35
camera.location = pos
camera.rotation_euler = view.to_track_quat("-Z", "Y").to_euler()
for o in (sun, camera):
    scene.collection.objects.link(o)
scene.camera = camera
bpy.ops.render.render(write_still=True)
