"""Place the unscaled Genesis CAD display on the cross-fold tabletop. Units are mm."""

import bpy as b
from mathutils import Vector

# Rigid transforms of complete figures. Hal faces forward with the same flag assembly.
SQUAD = {
    "blackout": {"Vault": (-59, 6, 0.40), "Hal": (2, -6, 0), "Relay": (50, 6, -0.31)},
    "relay": {"Relay": (-49, -8, 0.23), "Hal": (-3, 1, 0), "Vault": (54, 6, -0.31)},
}


def stage(s, root, view, aim, mats):
    name, shot = view.split("-")
    assert name in ("blackout", "relay") and shot in ("wide", "detail", "squad")
    folder = root / "battlefield"
    wide = shot == "wide"
    ice = name == "relay"
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 96
    s.render.filepath = str(folder / (view + ".jpg"))
    s.render.resolution_y = round(s.render.resolution_x * (0.79 if wide else 0.62))
    s.world.color = (0.43, 0.48, 0.56)
    # The camera sees a physical 4 mm wrapped rim on the front and 508 mm of art on the back.
    floor = next(
        o for o in s.objects if o.type == "MESH" and o.active_material == mats["floor"]
    )
    floor.location.z = -2.53
    surface = b.data.materials.new("Matt laminate")
    surface.use_nodes = True
    nodes = surface.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = b.data.images.load(str(folder / f"{name}.jpg"))
    tex.extension = "EXTEND"
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.69
    surface.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    # Hal stands on node 04 in the two carrier views.
    cx, cy = (22, 117) if ice else (76, 81)
    if shot == "squad":
        # Meet at the Blackout maintenance cover or on the tracks at Frost Relay.
        cx, cy = (140, -83) if ice else (130, 70)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.ops.mesh.primitive_cube_add(
                size=1, location=(cx + sx * 127.08, cy + sy * 127.08, -1.28)
            )
            obj = b.context.object
            obj.dimensions = (253.84, 253.84, 2.5)
            b.ops.object.transform_apply(location=False, rotation=False, scale=True)
            obj.data.materials.append(mats["iron"])
            bevel = obj.modifiers.new("Rolled edge", "BEVEL")
            bevel.width = 0.26
            bevel.segments = 3
            x0, x1 = sorted((sx * 0.24, sx * (253.75 if ice else 250)))
            y0, y1 = sorted((sy * 0.24, sy * (253.75 if ice else 250)))
            pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            me = b.data.meshes.new("Printed quadrant")
            me.from_pydata(
                [(cx + x, cy + y, -0.02) for x, y in pts], [], [(0, 1, 2, 3)]
            )
            uv = me.uv_layers.new()
            for i, (x, y) in enumerate(pts):
                uv.data[i].uv = (0.5 + x / 500, 0.5 + y / 500)
            ink = b.data.objects.new("Art", me)
            s.collection.objects.link(ink)
            me.materials.append(surface)
    for ob in s.objects:
        if ob.type == "LIGHT":
            ob.data.energy *= 0.33 if wide else 0.65
    b.ops.object.light_add(type="AREA", location=(-290, -220, 560))
    lamp = b.context.object
    lamp.data.energy = 2650000 if wide else 1520000
    lamp.data.size = 355
    lamp.data.color = (0.84, 0.93, 1) if ice else (1, 0.93, 0.82)
    aim(lamp, (cx, cy, 0))
    if shot == "squad":
        target = Vector((0, 0, 22) if ice else (-3, -5, 21))
        s.camera.location = Vector((-49, -240, 146) if ice else (32, -240, 137))
        s.camera.data.lens = 56
        aim(s.camera, target)
        # The scene uses one Blender unit per mm, including the focus distance.
        dof = s.camera.data.dof
        dof.use_dof = True
        dof.focus_distance = (s.camera.location - target).length
        dof.aperture_fstop = 0.035
    elif wide:
        s.camera.data.type = "ORTHO"
        s.camera.data.ortho_scale = 757
        s.camera.location = Vector((cx + (210 if ice else -236), cy - 760, 846))
        aim(s.camera, (cx, cy, 0))
    else:
        s.camera.location = Vector((-89, -377, 151) if ice else (-153, -385, 179))
        s.camera.data.lens = 56 if ice else 52
        aim(s.camera, (30 if ice else 22, -30, 23))
