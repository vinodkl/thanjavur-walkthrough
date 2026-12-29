"""Review renders of the exported temple.glb (imported back, so orientation errors show).
  Blender -b --factory-startup --python blender/render.py -- [view,view]
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "blender" / "renders"

# name: (camera position, target, ortho scale or None, vertical lens mm, clip start)
VIEWS = {
    "aerial": ((330, -250, 200), (80, 0, 0), None, 45, 1),
    "aerial-west": ((-150, -110, 100), (0, 0, 22), None, 45, 1),
    "plan": ((80, 0, 600), (80, 0, 0), 420, None, 1),
    "plan-temple": ((28, 0, 300), (28, 0, 0), 130, None, 289),       # cut at z = 11
    "plan-upper": ((8, 0, 300), (8, 0, 0), 40, None, 285),           # cut at z = 15
    "section-ew": ((28, -400, 30), (28, 0, 30), 125, None, 400),     # cut at y = 0
    "section-stair": ((14, -400, 12), (14, 0, 12), 36, None, 394.6), # cut at y = -5.4
    "section-stair2": ((13.1, 0, 11), (0, 0, 11), 26, None, 0.02),   # looking west at the stair flights
    "hall-notch": ((3, 27, 9), (19, 9.5, 3.5), None, 40, 1),        # base beside the north side stair
    "hall-notch-side": ((16, 45, 4.98), (16, 0, 4.98), 16, None, 1),
    "elevation-east": ((600, 0, 32), (0, 0, 32), 90, None, 1),
    "elevation-south": ((28, -400, 30), (28, 0, 30), 125, None, 1),
}


def section_materials():
    """Flat shading in which the inside of a cut solid shows dark red, so sections read correctly."""
    for mat in bpy.data.materials:
        colour = tuple(mat.diffuse_color)
        mat.use_nodes = True
        mat.use_backface_culling = False
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        geo = nodes.new("ShaderNodeNewGeometry")
        dot = nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = (0.35, -0.8, 0.5)
        links.new(geo.outputs["True Normal"], dot.inputs[0])
        shade = nodes.new("ShaderNodeMapRange")
        shade.inputs["From Min"].default_value, shade.inputs["From Max"].default_value = -1, 1
        shade.inputs["To Min"].default_value, shade.inputs["To Max"].default_value = 0.25, 1.15
        links.new(dot.outputs["Value"], shade.inputs["Value"])
        lit, cut, mix, out = (nodes.new(t) for t in ("ShaderNodeEmission", "ShaderNodeEmission",
                                                     "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
        lit.inputs["Color"].default_value = colour
        links.new(shade.outputs["Result"], lit.inputs["Strength"])
        cut.inputs["Color"].default_value = (0.12, 0.012, 0.01, 1)
        links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
        links.new(lit.outputs[0], mix.inputs[1])
        links.new(cut.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], out.inputs["Surface"])


def main():
    wanted = sys.argv[sys.argv.index("--") + 1].split(",") if "--" in sys.argv else list(VIEWS)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / "web/public/models/temple.glb"))
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.show_shadows = False
    shading.show_cavity = True
    shading.cavity_type = "BOTH"
    shading.show_backface_culling = False
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1200
    cam = bpy.data.cameras.new("cam")
    cam_obj = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    OUT.mkdir(exist_ok=True)
    # sections last: they swap the materials
    wanted.sort(key=lambda n: n.startswith(("section", "plan-")))
    cutting = False
    for name in wanted:
        if name.startswith(("section", "plan-")) and not cutting:
            cutting = True
            section_materials()
            # coincident hidden faces tie in these views; sinking the base lets the cut walls win
            bpy.data.objects["main-base"].location.z -= 0.01
            scene.render.engine = "BLENDER_EEVEE"
            world = scene.world or bpy.data.worlds.new("w")
            scene.world = world
            world.use_nodes = True
            bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
            bg.inputs["Color"].default_value = (0.45, 0.55, 0.65, 1)
        pos, target, ortho, lens, clip = VIEWS[name]
        cam.type = "ORTHO" if ortho else "PERSP"
        if ortho:
            cam.ortho_scale = ortho
        else:
            cam.lens = lens
        cam.clip_start, cam.clip_end = clip, 3000
        cam_obj.location = pos
        cam_obj.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(OUT / f"{name}.png")
        bpy.ops.render.render(write_still=True)


main()
