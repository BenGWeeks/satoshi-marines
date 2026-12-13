"""Render the actual Mk II build from the Prusa project on a 10 mm grid."""

from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
with ZipFile(ROOT / "carrier-ii/Cold-Wallet-II-MK3S.3mf") as project:
    model = ElementTree.fromstring(project.read("3D/3dmodel.model"))
assert model.get("unit") == "millimeter"
(item,) = model.findall("{*}build/{*}item")
(obj,) = model.findall("{*}resources/{*}object")
assert obj.get("id") == item.get("objectid")
vertices = np.array(
    [[float(v.get(k)) for k in "xyz"] for v in obj.iterfind(".//{*}vertex")]
)
faces = [
    tuple(int(f.get(k)) for k in ("v1", "v2", "v3"))
    for f in obj.iterfind(".//{*}triangle")
]
matrix = np.fromstring(item.get("transform"), sep=" ").reshape(4, 3)
vertices = vertices @ matrix[:3] + matrix[3]
assert (vertices.min(axis=0) >= -0.001).all()
assert (vertices.max(axis=0) <= [250, 210, 210]).all()
print("3MF bounds in mm", vertices.min(axis=0), vertices.max(axis=0), flush=True)
vertices -= (125, 105, 0)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("Soft fill")
scene.world.color = (0.24, 0.31, 0.42)
scene.render.engine = "CYCLES"
scene.cycles.samples = 10
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x = 1500
scene.render.resolution_y = 1215
scene.render.resolution_percentage = 100
scene.render.filepath = str(ROOT / "renders/mk3s-plate.png")


def finish(name, colour):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*colour, 1)
    node.inputs["Roughness"].default_value = 0.58
    return mat


def block(location, dims, mat, radius=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    ob = bpy.context.object
    ob.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(mat)
    if radius:
        edge = ob.modifiers.new("Plate edges", "BEVEL")
        edge.width, edge.segments = radius, 6


plate = finish("Spring steel", (0.035, 0.063, 0.11))
grid = finish("10 mm grid", (0.095, 0.15, 0.21))
block((0, 0, -6), (600, 600, 2), finish("Table", (0.012, 0.022, 0.052)))
block((0, 0, -2.5), (250, 210, 5), plate, 2)
for x in range(-120, 121, 10):
    block((x, 0, 0), (0.21, 202, 0.03), grid)
for y in range(-100, 101, 10):
    block((0, y, 0), (242, 0.21, 0.03), grid)

mesh = bpy.data.meshes.new("Mk II plate")
mesh.from_pydata(vertices.tolist(), [], faces)
mesh.update()
kit = bpy.data.objects.new("One PLA print", mesh)
scene.collection.objects.link(kit)
kit.data.materials.append(finish("Genesis orange", (0.87, 0.149, 0.016)))
bpy.ops.object.select_all(action="DESELECT")
kit.select_set(True)
bpy.context.view_layer.objects.active = kit
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.separate(type="LOOSE")
bpy.ops.object.mode_set(mode="OBJECT")
parts = bpy.context.selected_objects
assert len(parts) == 12
assert all(abs(min(v.co.z for v in p.data.vertices)) < 0.001 for p in parts)
bpy.ops.object.shade_smooth_by_angle(angle=0.55)


def aim(ob):
    ob.rotation_euler = (
        (Vector((0, 0, 5)) - ob.location).to_track_quat("-Z", "Y").to_euler()
    )


for location, power, size, rgb in [
    ((-125, -140, 300), 1550000, 220, (1, 0.85, 0.78)),
    ((120, 180, 210), 940000, 190, (0.68, 0.8, 1)),
]:
    bpy.ops.object.light_add(type="AREA", location=location)
    lamp = bpy.context.object
    lamp.data.energy, lamp.data.size, lamp.data.color = power, size, rgb
    aim(lamp)
bpy.ops.object.camera_add(location=(0, -220, 720))
scene.camera = bpy.context.object
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = 276
aim(scene.camera)
bpy.ops.render.render(write_still=True)
