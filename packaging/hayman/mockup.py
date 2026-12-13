"""Blender Cycles mock-up of the Size 5 wraps. Run pack.py first.
All input measurements are in mm. One scene unit represents 100 mm.
"""

import sys
from math import pi, radians
from pathlib import Path

import bpy as b
from mathutils import Vector

OUT = Path(__file__).resolve().parent
CACHE = OUT.parents[1] / "cad/cache/hayman"
mode = sys.argv[1]
width = int(sys.argv[2])
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 8 if width >= 1500 else 4
s.cycles.max_bounces = 5
s.cycles.use_denoising = True
s.render.resolution_x = width
s.render.resolution_y = int(width * (0.635 if mode == "open" else 0.8))
s.render.resolution_percentage = 100
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.world = b.data.worlds.new("Studio")
s.world.color = (0.32, 0.34, 0.4)
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 96


def material(name, rgb, rough, file=None):
    m = b.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Specular IOR Level"].default_value = 0.22
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    if file:
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = b.data.images.load(str(CACHE / file))
        if min(tex.image.size) <= 0:
            raise ValueError(f"Could not read texture {file}")
        link(tex.outputs["Color"], shader.inputs["Base Color"])
    uv = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 560 if file else 210
    noise.inputs["Detail"].default_value = 2
    link(uv.outputs["Object"], noise.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.17 if file else 0.32
    bump.inputs["Distance"].default_value = 0.00042 if file else 0.0012
    link(noise.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], shader.inputs["Normal"])
    return m


liner = material("Greyboard", (0.25, 0.221, 0.186), 0.87)
fold = material("Ink on returns", (0.005, 0.006, 0.01), 0.48)
paper = material("Paper edge", (0.7, 0.66, 0.59), 0.73)
floor = material("Slate", (0.058, 0.071, 0.093), 0.74)


def solid(name, verts, polygons, maps, materials, indices, bevel):
    mesh = b.data.meshes.new(name)
    mesh.from_pydata([Vector(v) / 100 for v in verts], [], polygons)
    mesh.update()
    for m in materials:
        mesh.materials.append(m)
    uv = mesh.uv_layers.new()
    for p, group, mi in zip(mesh.polygons, maps, indices, strict=True):
        p.material_index = mi
        for loop, pos in zip(p.loop_indices, group, strict=True):
            uv.data[loop].uv = pos
    obj = b.data.objects.new(name, mesh)
    s.collection.objects.link(obj)
    edge = obj.modifiers.new("Wrapped paper radius", "BEVEL")
    edge.width, edge.segments, edge.harden_normals = bevel / 100, 5, True
    edge.angle_limit = 0.42
    obj.modifiers.new("Planar reflections", "WEIGHTED_NORMAL")
    return obj


def shell(part, x, y, angle, upright):
    lid = part == "Lid"
    w, h, t = (266.3, 48.8, 1.8) if lid else (261.2, 50.7, 1.7)
    r = w / 2
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    verts = [
        (u * a, v * a, z)
        for a, z in [(r, h), (r, 0), (r - t, 0), (r - t, 20), (r - t, h - t)]
        for u, v in corners
    ]
    faces = [(0, 1, 2, 3), (19, 18, 17, 16)]
    uv = [[(0.5 + u * r / 455, 0.5 + v * r / 455) for u, v in corners], [(0, 0)] * 4]
    mats = [0, 1]
    for i, (dx, dy) in enumerate([(0, -1), (1, 0), (0, 1), (-1, 0)]):
        j = (i + 1) % 4
        for row in range(4):
            a, c = i + 4 * row, j + 4 * row
            faces.append((a, a + 4, c + 4, c))
            mats.append([0, 2, 2, 1][row])
            uv.append(
                [
                    (
                        0.5 + (corners[k][0] * r + dx * d) / 455,
                        0.5 + (corners[k][1] * r + dy * d) / 455,
                    )
                    for k, d in [(i, 0), (i, h), (j, h), (j, 0)]
                ]
            )
    wrap = material(part, (0, 0, 0), 0.49, part + "-texture.png")
    obj = solid(part, verts, faces, uv, [wrap, liner, fold], mats, 0.52)
    obj.rotation_euler = (pi if upright else 0, 0, radians(angle))
    z = h if upright else (3.7 if lid and mode == "closed" else 0)
    obj.location = (x / 100, y / 100, z / 100)


def guide(x, y, angle):
    top = material("A5 cover", (1, 1, 1), 0.62, "Guide.png")
    v = [
        (u * 74, v * 105, z)
        for z in (0, 1.35)
        for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    faces = [
        (4, 5, 6, 7),
        (3, 2, 1, 0),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]
    obj = solid(
        "Construction guide",
        v,
        faces,
        [[(0, 0), (1, 0), (1, 1), (0, 1)]] * 6,
        [top, paper],
        [0, 1, 1, 1, 1, 1],
        0.32,
    )
    obj.location = (x / 100, y / 100, 0.0171)
    obj.rotation_euler.z = radians(angle)


def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def softbox(x, y, z, power, size, aspect, colour):
    b.ops.object.light_add(type="AREA", location=(x, y, z))
    l = b.context.object
    l.data.energy, l.data.shape, l.data.color = power, "RECTANGLE", colour
    l.data.size, l.data.size_y = size, size * aspect
    aim(l, (0, 0, 0.1))


b.ops.mesh.primitive_plane_add(size=200)
b.context.object.data.materials.append(floor)
softbox(-3.2, -3.4, 5.8, 575, 4.3, 0.9, (1, 0.91, 0.8))
softbox(4, -1.2, 3.2, 245, 2.7, 1.6, (0.71, 0.84, 1))
softbox(-3, 3, 2.7, 275, 2.5, 0.55, (1, 0.7, 0.43))
if mode == "open":
    shell("Lid", -151, 10, 6, False)
    shell("Base", 151, -5, -4, True)
    guide(153, -5, -9)
elif mode == "closed":
    shell("Lid", 0, 0, 30, False)
    shell("Base", 0, 0, 30, True)
elif mode == "back":
    shell("Base", 0, 0, 13, False)
else:
    raise ValueError(mode)
b.ops.object.camera_add()
cam = s.camera = b.context.object
cam.data.lens = 68
cam.location = {
    "closed": (0, -6.55, 5.91),
    "open": (0, -7.9, 11.7),
    "back": (0, -4.4, 7.55),
}[mode]
aim(cam, (0, 0, 0.11))
s.render.filepath = str((OUT if width >= 1500 else CACHE) / ("box-" + mode + ".jpg"))
b.ops.render.render(write_still=True)
