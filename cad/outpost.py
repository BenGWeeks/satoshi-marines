"""Cycles diorama. Only the setting is new, the models use the print geometry."""

import bpy as b
import bmesh
from mathutils import Vector
from math import radians
import random


def decorate(scene, materials, light):
    rng = random.Random(210000)
    rnd = rng.uniform

    def glow(name, color, power):
        m = b.data.materials.new(name)
        m.use_nodes = True
        nodes = m.node_tree.nodes
        bs = nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = power
        return m

    fire = glow("Signal", (1, 0.132, 0.006), 5)
    dusk = glow("Smoke", (0.114, 0.117, 0.146), 0.36)
    # Low mottled backdrop behind the basalt spires.
    m = glow("Cloudbank", (0.22, 0.24, 0.31), 0.9)
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    tex = n.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 4.7
    tex.inputs["Detail"].default_value = 7
    tex.inputs["Roughness"].default_value = 0.61
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.26
    ramp.color_ramp.elements[0].color = (0.015, 0.019, 0.037, 1)
    ramp.color_ramp.elements[1].position = 0.73
    ramp.color_ramp.elements[1].color = (0.58, 0.63, 0.73, 1)
    link(tex.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], n.get("Principled BSDF").inputs["Emission Color"])
    b.ops.mesh.primitive_plane_add(
        size=720, location=(111, 240, 80), rotation=(radians(90), 0, 0)
    )
    b.context.object.data.materials.append(m)
    proto = b.data.meshes.new("Shard")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    for vert in bm.verts:
        vert.co *= rnd(0.76, 1.14)
    bm.to_mesh(proto)
    bm.free()
    proto.materials.append(materials["ash"])

    def rock(loc, size, material):
        ob = b.data.objects.new("Stone", proto)
        scene.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (rnd(-0.55, 0.55), rnd(-0.44, 0.44), rnd(0, 6.28))
        ob.scale = size
        ob.material_slots[0].link = "OBJECT"
        ob.material_slots[0].material = material

    def pillar(p, r, h, mat, number=7):
        b.ops.mesh.primitive_cone_add(
            vertices=number, radius1=r, radius2=r * 0.94, depth=h, location=p
        )
        b.context.object.data.materials.append(mat)

    for j in range(54):
        x = rnd(-140, 410)
        y = rnd(90, 200)
        h = rnd(15, 111)
        radius = rnd(6, 22)
        mat = dusk if y > 148 else materials["iron"]
        pillar((x, y, h / 2 - 1), radius, h, mat)
        if j % 3 == 0:
            pillar((x, y, h + 3), radius * 0.75, 8, materials["iron"])
            pillar((x, y, h + 7), radius * 0.57, 2, fire)
            pillar((x, y, h + 14), radius * 0.61, 12, materials["iron"])
            pillar((x, y, h + 26), 0.81, 14, mat)
    # A level piece of slate lifts the rear model clear of the three helmets.
    b.ops.mesh.primitive_cube_add(size=2, location=(51, 0, 7))
    ob = b.context.object
    ob.scale = (55, 37, 7)
    b.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(materials["dust"])
    bevel = ob.modifiers.new("Worn corners", "BEVEL")
    bevel.width = 2.6
    for j in range(460):
        x, y = rnd(-76, 150), rnd(-117, 107)
        if any(
            (x - p[0]) ** 2 + (y - p[1]) ** 2 < 21**2
            for p in [(-26, -62), (22, -79), (81, -66)]
        ):
            continue
        r = rnd(0.3, 2.3) if y < -51 else rnd(2, 13)
        if -6 < x < 108 and -37 < y < 40:
            continue
        rock(
            (x, y, 0.45 * r),
            (r * 1.36, r * 0.94, 0.67 * r),
            materials[rng.choice(["dust", "ash", "earth", "iron"])],
        )
    for j in range(120):
        x = rnd(-7, 110)
        y = rnd(-41, -36)
        r = rnd(1.1, 6.3)
        rock(
            (x, y, rnd(1, 11)),
            (1.7 * r, r, r),
            materials[rng.choice(["ash", "dust", "iron"])],
        )
    for j in range(137):
        r = rnd(0.08, 0.33)
        rock((rnd(-76, 164), rnd(46, 162), rnd(5, 96)), (r, r, rnd(0.2, 1.38)), fire)
    for j in range(110):
        rock((rnd(-70, 119), rnd(-119, -97), 0.1), (rnd(0.23, 1.87), 0.28, 0.12), fire)
    for j in range(1050):
        x, y = rnd(-68, 139), rnd(-105, -42)
        if any(
            (x - p[0]) ** 2 + (y - p[1]) ** 2 < 17.3**2
            for p in [(-26, -62), (22, -79), (81, -66)]
        ):
            continue
        r = rnd(0.14, 0.91)
        rock(
            (x, y, 0.19 * r),
            (r * 1.51, r * 0.78, r * 0.64),
            materials[rng.choice(["ash", "dust", "iron"])],
        )
    light((46, 51, 78), 610000, 101, (1, 0.23, 0.049), 14)
    light((-26, -35, 87), 93000, 42, (0.59, 0.72, 1), 14)
    scene.world.color = (0.102, 0.107, 0.14)
    scene.camera.data.dof.use_dof = True
    scene.camera.data.dof.focus_distance = (
        scene.camera.location - Vector((34, -36, 37))
    ).length
    scene.camera.data.dof.aperture_fstop = 0.031
    scene.render.resolution_y = round(0.592 * scene.render.resolution_x)
    scene.view_settings.look = "AgX - High Contrast"
    scene.view_settings.exposure = -0.27
