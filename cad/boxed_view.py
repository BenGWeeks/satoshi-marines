"""Colour-coded view of both loose miniatures-kit pieces from their supplied STLs."""

from math import pi
from pathlib import Path

import bpy as b
from mathutils import Vector

out = Path(__file__).resolve().parents[1] / "boxed"
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = "CYCLES"
s.render.threads_mode = "FIXED"
s.render.threads = 6
s.cycles.samples = 6
s.cycles.use_denoising = True
s.cycles.max_bounces = 3
s.render.resolution_x, s.render.resolution_y = 1320, 662
s.render.resolution_percentage = 100
s.world = b.data.worlds.new("Studio")
s.world.color = (0.33, 0.35, 0.42)
s.view_settings.look = "AgX - Medium High Contrast"


def colour(rgb):
    m = b.data.materials.new("Study")
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rgb, 1)
    bs.inputs["Roughness"].default_value = 0.58
    bevel = m.node_tree.nodes.new("ShaderNodeBevel")
    bevel.inputs["Radius"].default_value = 0.11
    m.node_tree.links.new(bevel.outputs["Normal"], bs.inputs["Normal"])
    b.context.object.data.materials.append(m)


for suffix, start, y, z, col in [
    ("A", 60, -13.68, 0, (0.24, 0.36, 0.49)),
    ("B", 34.6, -11.80, 0, (0.92, 0.19, 0.032)),
]:
    b.ops.wm.stl_import(filepath=str(out / f"Crown-{suffix}.stl"))
    obj = b.context.object
    obj.rotation_euler.y = -pi / 2
    obj.location = (start - 34.6 + (6 if suffix == "A" else -6), y, z)
    colour(col)

b.ops.mesh.primitive_plane_add(size=1300, location=(0, 0, -0.06))
colour((0.036, 0.055, 0.085))
for pos, power, size in [
    ((-40, -60, 75), 98000, 68),
    ((42, 40, 67), 125000, 64),
    ((-70, 30, 25), 57000, 46),
]:
    b.ops.object.light_add(type="AREA", location=pos)
    obj = b.context.object
    obj.data.energy, obj.data.size = power, size
    obj.rotation_euler = (-obj.location).to_track_quat("-Z", "Y").to_euler()
b.ops.object.camera_add(location=(-58, -168, 87))
s.camera = b.context.object
s.camera.data.type = "ORTHO"
s.camera.data.ortho_scale = 83
s.camera.rotation_euler = (
    (Vector((0, 0, 7.5)) - s.camera.location).to_track_quat("-Z", "Y").to_euler()
)
s.render.filepath = str(out / "pair.png")
b.ops.render.render(write_still=True)
