"""Render the full project and its actual organic support paths on a 10 mm grid."""

import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from plate_mesh import read_parts

ROOT = Path(__file__).resolve().parents[1]
boxed = "--boxed" in sys.argv
project = "boxed/Genesis-33-PLA-MK3S.3mf" if boxed else "Genesis-MK3S.3mf"
parts = list(read_parts(ROOT / project))
assert len(parts) == (2 if boxed else 33)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("Soft fill")
scene.world.color = (0.24, 0.31, 0.42)
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.render.threads_mode = "FIXED"
scene.render.threads = 8
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x = 1500
scene.render.resolution_y = 1215
scene.render.resolution_percentage = 100
scene.render.filepath = str(
    ROOT / ("boxed/plate.png" if boxed else "renders/mk3s-pla.png")
)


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

orange = finish("Genesis orange", (0.87, 0.149, 0.016))
accent = finish("Crown halves", (0.98, 0.59, 0.06))
for name, vertices, faces in parts:
    assert abs(vertices[:, 2].min()) < 0.001
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata((vertices - [125, 105, 0]).tolist(), [], faces.tolist())
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    mesh.materials.append(accent if name in ("Crown-A", "Crown-B") else orange)


def support_mesh():
    # Draw each positive support extrusion as a narrow rectangular bead.
    cache = ROOT / ("cad/cache/sprue" if boxed else "cad/cache/loose")
    path = np.load(cache / "support-paths.npy")
    a = path[:, :2] - [125, 105]
    b = path[:, 2:4] - [125, 105]
    z = path[:, 4]
    along = b - a
    along /= np.linalg.norm(along, axis=1)[:, None]
    side = np.stack((-along[:, 1], along[:, 0]), axis=1) * path[:, 5:6] * 0.5
    points = np.empty((len(path), 8, 3), np.float32)
    for j, corner in enumerate([a - side, b - side, b + side, a + side]):
        points[:, j, :2] = points[:, j + 4, :2] = corner
    points[:, :4, 2] = (z - path[:, 6])[:, None]
    points[:, 4:, 2] = z[:, None]
    indices = np.array(
        [
            [3, 2, 1, 0],
            [4, 5, 6, 7],
            [0, 1, 5, 4],
            [1, 2, 6, 5],
            [2, 3, 7, 6],
            [3, 0, 4, 7],
        ],
        np.int32,
    )
    quads = (np.arange(len(path), dtype=np.int32)[:, None, None] * 8 + indices).reshape(
        -1, 4
    )
    support = bpy.data.meshes.new("PrusaSlicer support material")
    support.vertices.add(len(path) * 8)
    support.vertices.foreach_set("co", points.ravel())
    support.loops.add(quads.size)
    support.loops.foreach_set("vertex_index", quads.ravel())
    support.polygons.add(len(quads))
    support.polygons.foreach_set(
        "loop_start", np.arange(0, quads.size, 4, dtype=np.int32)
    )
    support.update()
    ob = bpy.data.objects.new("Organic supports", support)
    scene.collection.objects.link(ob)
    support.materials.append(finish("Support preview", (0.035, 0.42, 0.58)))


if "--clean" not in sys.argv:
    support_mesh()
else:
    scene.render.filepath = str(ROOT / "boxed/sprues.png")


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
bpy.ops.object.camera_add(location=(0, -210, 720))
scene.camera = bpy.context.object
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = 284
aim(scene.camera)
bpy.ops.render.render(write_still=True)

if boxed:
    sys.exit(0)

# A low view of all three 32 mm bases and the support branches.
scene.render.filepath = str(ROOT / "renders/mk3s-squad.png")
scene.render.resolution_x = 1500
scene.render.resolution_y = 615
scene.camera.location = (0, -235, 139)
scene.camera.rotation_euler = (
    (Vector((-56, 81, 15)) - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
)
scene.camera.data.ortho_scale = 132
bpy.ops.render.render(write_still=True)
