"""Background-only, factory-startup product study. Takes one unused basename."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

if not bpy.app.background or "--" not in sys.argv:
    raise RuntimeError("Use a new background session and pass -- proof")
name = sys.argv[sys.argv.index("--") + 1]
if not name.isidentifier():
    raise ValueError("Use a simple basename")
base = Path.cwd() / name
if any(base.with_suffix(ext).exists() for ext in (".blend", ".png")):
    raise FileExistsError(base)
scene = bpy.context.scene
for obj in list(scene.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
scene.render.engine = "CYCLES"
scene.cycles.samples = 8
scene.render.resolution_percentage = 100
scene.render.resolution_x = scene.render.resolution_y = 480
scene.render.image_settings.file_format = "PNG"
bpy.ops.mesh.primitive_plane_add(size=100)
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 1))
box = bpy.context.object
bevel = box.modifiers.new("Soft edges", "BEVEL")
bevel.width, bevel.segments = 0.19, 8
mat = bpy.data.materials.new("Ceramic")
mat.diffuse_color = (0.15, 0.27, 0.4, 1.0)
box.data.materials.append(mat)


def aim(obj):
    obj.rotation_euler = (
        (Vector((0, 0, 1)) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


for position, watts in [((-4, -4, 6), 780), ((3, 2, 5), 510), ((5, -3, 4), 180)]:
    bpy.ops.object.light_add(type="AREA", location=position)
    light = bpy.context.object
    light.data.energy = watts
    light.data.size = 4
    aim(light)
bpy.ops.object.camera_add(location=(4, -6, 4))
scene.camera = bpy.context.object
aim(scene.camera)
scene.render.filepath = "//" + name + ".png"
bpy.ops.wm.save_as_mainfile(
    filepath=str(base.with_suffix(".blend")), relative_remap=False
)
bpy.ops.render.render(write_still=True)
