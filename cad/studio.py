"""Render the current CAD parts with Blender 4.5 Cycles, in painted and exploded views."""

import json
import sys
from pathlib import Path

import army_painter
import bpy as b
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cad" / "cache"
view, width, samples = sys.argv[-3:]
paint_reference = view == "bitcoin-orange"
archive = view == "citadel"
if archive:
    import citadel as paint
else:
    paint = army_painter
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = int(samples)
s.cycles.use_denoising = True
s.cycles.max_bounces = 4
s.render.threads_mode = "FIXED"
s.render.threads = 9
s.render.resolution_x = int(width)
s.render.resolution_y = round(int(width) * 0.685)
s.render.resolution_percentage = 100
battlefield = view.removeprefix("board-") if view.startswith("board-") else None
if battlefield and battlefield.endswith("-squad"):
    from board_scene import SQUAD

    poses = SQUAD[battlefield.split("-")[0]]
    view = "squad-heavy"
else:
    poses = None
    if view == "kit" or archive or battlefield or paint_reference:
        view = "resin-kit"
folder = ROOT / "renders"
folder.mkdir(parents=True, exist_ok=True)
output_name = "bitcoin-orange" if paint_reference else view
if archive:
    output_name = "citadel"
s.render.filepath = str(folder / (output_name + ".png"))
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
if not (archive or paint_reference):
    s.view_settings.view_transform = "Khronos PBR Neutral"
    s.view_settings.look = "None"
    s.view_settings.exposure = -0.7
s.world = b.data.worlds.new("Studio")
s.world.color = (0.28, 0.32, 0.38)
resin = view in (
    "relay-heavy",
    "squad-heavy",
    "resin",
    "resin-kit",
    "resin-back",
    "outpost",
    "exploded-squad",
    "resin-parts",
    "names",
    "resin-grey",
    "hal-cloak",
)
palette = {
    "red": ("DA1921", 0.24, 0.19),
    "ash": ("646068", 0.09, 0.74),
    "dust": ("484044", 0.06, 0.78),
    "earth": ("806454", 0.12, 0.71),
    "leather": ("57372B", 0.18, 0.55),
    "armour": ("303846", 0.4, 0.40),
    "iron": ("252931", 0.57, 0.42),
    "rubber": ("141519", 0.08, 0.61),
    "steel": ("62636A", 0.78, 0.37),
    "brass": ("B48759", 0.7, 0.38),
    "orange": ("FF6608", 0.18, 0.36),
    "bone": ("FFE5BB", 0.16, 0.37),
    "light": ("FFF1D1", 0.22, 0.22),
    "glass": ("428CAF", 0.48, 0.19),
    "black": ("030406", 0.03, 0.94),
    "shadow": ("101117", 0.0, 0.65),
    "floor": ("353940", 0.05, 0.69),
    "primer": ("989995", 0.01, 0.52),
}


if resin:
    palette.update(
        armour=("353D4D", 0.62, 0.34),
        brass=("D8A25E", 0.77, 0.36),
        orange=("EF5609", 0.31, 0.37),
        glass=("41CFFF", 0.35, 0.23),
        steel=("7D8088", 0.78, 0.36),
    )

if paint_reference:
    # Use the logo's sRGB colour as the nominal pigment in the paint study.
    palette["orange"] = ("F7931A", 0.0, 0.46)
else:
    palette.update(paint.palette())


def material(name):
    base, metal, rough = palette[name]
    rgb = [(int(base[k : k + 2], 16) / 255) ** 2.2 for k in (0, 2, 4)]
    painted = not paint_reference and (name in paint.FINISHES or name in paint.MIXES)
    if painted or (paint_reference and name == "orange"):
        rgb = [
            c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
            for c in (v / 255 for v in bytes.fromhex(base))
        ]
    m = b.data.materials.new(f"{paint.label(name)} / {name}" if painted else name)
    if painted:
        m["paint"] = paint.label(name)
        m["sRGB"] = "#" + base
        if not archive and name in paint.FINISHES:
            m["code"] = next(
                code for code, (label, _) in paint.PAINTS.items() if label == m["paint"]
            )
            m["reference_sRGB"] = "#" + paint.PAINTS[m["code"]][1]
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = rough
    if not painted and name in ("light", "glass", "red"):
        bs.inputs["Emission Color"].default_value = (*rgb, 1)
        bs.inputs["Emission Strength"].default_value = (
            2.7 if name == "light" else (1.35 if resin else 0.38)
        )
    if painted and not archive and name in ("orange", "red"):
        # A matte finish keeps the shoulders orange under the overhead softbox.
        bs.inputs["Specular IOR Level"].default_value = 0.12
    if name == "black":
        bs.inputs["Specular IOR Level"].default_value = 0.06
    coord = nodes.new("ShaderNodeTexCoord")

    def noise(k):
        n = nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = k
        n.inputs["Detail"].default_value = 3
        link(coord.outputs["Object"], n.inputs["Vector"])
        return n.outputs[0]

    shade = nodes.new("ShaderNodeValToRGB")
    ramp = shade.color_ramp
    ramp.elements[0].position = 0.20
    ramp.elements[0].color = (*[v * 0.52 for v in rgb], 1)
    ramp.elements[1].position = 0.72
    ramp.elements[1].color = (*[v * 1.24 for v in rgb], 1)
    if not painted and name in ("iron", "armour", "orange", "steel"):
        ramp.elements.new(0.765).color = (0.31, 0.195, 0.104, 1)
    link(noise((4.6 if resin else 2) if name != "floor" else 0.37), shade.inputs[0])
    if painted:
        # Preserve subtle paint texture and expose the colour as one editable input.
        ramp.elements[0].color = (0.72, 0.72, 0.72, 1)
        ramp.elements[1].color = (1.16, 1.16, 1.16, 1)
        tint = nodes.new("ShaderNodeRGB")
        tint.label = m["paint"]
        tint.outputs[0].default_value = (*rgb, 1)
        pigment = nodes.new("ShaderNodeMixRGB")
        pigment.blend_type = "MULTIPLY"
        pigment.inputs[0].default_value = 1.0
        link(tint.outputs[0], pigment.inputs[1])
        link(shade.outputs[0], pigment.inputs[2])
        link(pigment.outputs[0], bs.inputs["Base Color"])
        tint.location, shade.location = (-670, 360), (-680, 60)
        coord.location, pigment.location = (-1200, 100), (-300, 330)
    else:
        link(shade.outputs[0], bs.inputs["Base Color"])
    bevel = nodes.new("ShaderNodeBevel")
    bevel.samples = 3
    bevel.inputs["Radius"].default_value = 0.15
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.3
    bump.inputs["Distance"].default_value = 0.042 if name != "floor" else 0.17
    link(noise(7), bump.inputs["Height"])
    link(bevel.outputs[0], bump.inputs["Normal"])
    link(bump.outputs[0], bs.inputs["Normal"])
    if painted:
        bevel.location, bump.location = (-650, -420), (-300, -230)
        for i, node in enumerate(n for n in nodes if n.type == "TEX_NOISE"):
            node.location = (-960, 100 - i * 420)
    return m


mats = {k: material(k) for k in palette}
spread = {"Prow": (-21, 0, 12)}
entries = []
if resin:
    for path in sorted((CACHE / "mk2").glob("*.npz")):
        name, part = path.stem.split("-", 1)
        if view == "hal-cloak" and name != "Hal":
            continue
        if view == "names" and part != "Body":
            continue
        if view == "relay-heavy" and name != "Relay":
            continue
        if view == "resin-parts" and name != "Hal":
            continue
        data = np.load(path)
        me = b.data.meshes.new(path.stem)
        me.from_pydata(data["p"].tolist(), [], data["f"].tolist())
        me.update()
        colors, indices = np.unique(data["c"], return_inverse=True)
        for c in colors:
            if part == "Gatling" and c == "glass":
                c = "black"
            me.materials.append(mats["primer" if view == "resin-grey" else c])
        me.polygons.foreach_set("material_index", indices.astype("int32"))
        ob = b.data.objects.new(path.stem, me)
        s.collection.objects.link(ob)
        ob.location = {"Vault": (-43, 0, 0), "Relay": (49, 0, 0), "Hal": (-4, -9, 0)}[
            name
        ]
        if view == "relay-heavy":
            ob.location = (0, 0, 0)
        if view in ("squad-heavy", "resin"):
            ob.location = {
                "Relay": (-43, 3, 0),
                "Hal": (-3, -8, 0),
                "Vault": (48, 0, 0),
            }[name]
            if name == "Relay":
                ob.rotation_euler.z = 0.26
        if view == "names":
            ob.location = ({"Vault": -37, "Hal": 0, "Relay": 37}[name], 0, 36)
            ob.rotation_euler.x = 3.14159265
        if view == "outpost":
            ob.location = {
                "Vault": (-26, -62, 0),
                "Hal": (22, -79, 0),
                "Relay": (81, -66, 0),
            }[name]
            ob.rotation_euler.z = {"Vault": -0.18, "Hal": -0.33, "Relay": -0.55}[name]
        if view == "resin-kit":
            ob.location = {
                "Vault": (-28, -38, 0),
                "Hal": (23, -78, 0),
                "Relay": (83, -76, 0),
            }[name]
            ob.rotation_euler.z = {"Vault": -0.22, "Hal": 0, "Relay": -0.52}[name]
        if poses:
            x, y, yaw = poses[name]
            ob.location = (x, y, 0)
            ob.rotation_euler.z = yaw
        elif battlefield and battlefield.startswith("relay-"):
            ob.location = {
                "Hal": (-31, -42, 0),
                "Vault": (27, -79, 0),
                "Relay": (92, -65, 0),
            }[name]
        if view == "exploded-squad":
            # Each model keeps the same assembly origin. Move only whole prints.
            x = {"Relay": -90, "Hal": 0, "Vault": 90}[name]
            delta = {
                "Body": (0, 0, 0),
                "Helmet": (0, 0, 13),
                "Arm-A": (-13, 0, 1),
                "Arm-B": (13, 0, 1),
                "Pack": (-28, 23, 21) if name == "Hal" else (-25, 20, 9),
                "Coffer": (2, -44, -13),
                "Gatling": (7, -36, -10),
            }[part]
            ob.location = Vector((x, 0, 0)) + Vector(delta)
        if view == "resin-parts":
            ob.location = {
                "Body": (0, 0, 0),
                "Arm-A": (-12, 0, 2),
                "Arm-B": (12, 0, 2),
                "Helmet": (0, 0, 12),
                "Pack": (-25, 22, 14),
            }[part]
if view in (
    "outpost",
    "deck",
    "parts",
    "resin-kit",
    "rear",
    "rear-parts",
    "chin",
    "exploded-carrier",
):
    entries = json.loads((CACHE / "deck.json").read_text())
    spread.update(
        {
            "Hull-Near": (0, -8, 0),
            "Hull-Far": (0, 8, 0),
            "Deck": (0, 0, 20),
            "Crown": (-4, 0, 37),
            "Stand": (0, 0, 28),
            "Dish": (0, 0, 38),
            "Port": (0, -30, 0),
            "Starboard": (0, 30, 0),
            "Badge-Port": (0, -48, 0),
            "Badge-Starboard": (0, 48, 0),
        }
    )
spread.update(
    {
        "Front-skid": (-35, 0, 0),
        "Rear-skid": (35, 0, 0),
        "Doors": (30, 0, 10),
        "Date": (20, 0, 33),
    }
)
if view == "rear-parts":
    spread.update(
        {
            "Hull-Near": (0, -12, 0),
            "Hull-Far": (0, 12, 0),
            "Deck": (0, 0, 26),
            "Crown": (-4, 0, 44),
            "Stand": (0, 14, 36),
            "Dish": (0, 28, 43),
            "Port": (0, -33, 0),
            "Starboard": (0, 33, 0),
            "Badge-Port": (0, -53, 0),
            "Badge-Starboard": (0, 53, 0),
        }
    )
    spread.update({"Doors": (49, 0, 20), "Date": (50, 0, 47), "Rear-skid": (61, 0, 4)})
if view == "exploded-carrier":
    spread.update(
        {
            "Hull-Near": (0, -11, 0),
            "Hull-Far": (0, 11, 0),
            "Deck": (0, 0, 45),
            "Crown": (8, 0, 84),
            "Stand": (21, 0, 45),
            "Dish": (31, 0, 68),
            "Port": (0, -75, 0),
            "Starboard": (-59, 94, 0),
            "Badge-Port": (0, -163, 0),
            "Badge-Starboard": (-59, 122, 23),
            "Prow": (-49, 0, 14),
            "Front-skid": (-56, 0, 0),
            "Doors": (49, 0, 16),
            "Date": (43, 0, 42),
            "Rear-skid": (57, 0, 0),
        }
    )
    assert {part for part, _, _ in entries} == set(spread)
for piece, color, file in entries:
    b.ops.wm.stl_import(filepath=str(CACHE / file))
    ob = b.context.object
    if view == "outpost":
        ob.location.z = 14
    ob.data.materials.append(mats[color])
    if view in ("exploded-carrier", "parts", "rear-parts"):
        ob.location = spread[piece]
    if view in ("exploded-carrier", "rear-parts"):
        # Rotate each detached panel around its own centre to reveal the relief.
        from mathutils import Matrix

        turns = {
            "Rear-skid": ((98, 0, 9), -0.83, -1.55),
            "Front-skid": ((6, 0, 9), 0.94, 1.15),
            "Doors": ((101, 0, 22), 0, -1.55),
            "Date": ((97.5, 0, 35.5), 0, -1.55),
            "Badge-Starboard": ((57.85, 34, 27), 0, 3.14159265),
        }
        if piece in turns and (view == "exploded-carrier" or piece == "Rear-skid"):
            centre, pitch, yaw = turns[piece]
            if view == "rear-parts":
                yaw = 0
            m = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(pitch, 3, "Y")
            ob.location += Vector(centre) - m @ Vector(centre)
            ob.rotation_euler = m.to_euler()


def aim(obj, target):
    obj.rotation_euler = (
        (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


def light(p, energy, size, color, y=None):
    b.ops.object.light_add(type="AREA", location=p)
    lamp = b.context.object
    lamp.data.energy = energy
    lamp.data.shape = "RECTANGLE"
    lamp.data.size = size
    lamp.data.size_y = y or size
    lamp.data.color = color
    aim(lamp, (52, 0, 13))


light((-45, -80, 155), 395000, 118, (1, 0.89, 0.78))
light((145, 35, 115), 515000, 100, (0.68, 0.82, 1), 43)
light((72, -155, 53), 130000, 105, (1, 0.79, 0.62), 30)
light((-75, 50, 68), 169000, 95, (0.75, 0.87, 1))
b.ops.mesh.primitive_plane_add(
    size=6000, location=(0, 0, -5 if view == "exploded-carrier" else -0.03)
)
b.context.object.data.materials.append(mats["floor"])
target = (49, 0, 20)
location = Vector(target) + Vector((-139, -207, 110))
if resin:
    target = (0, 0, 20)
    location = Vector((-16, -226, 68))
    if view == "relay-heavy":
        target = (-6, -6, 21)
        location = Vector((-22, -111, 56))
    if view in ("squad-heavy", "resin"):
        sys.path.insert(0, str(ROOT / "cad"))
        from banner import display

        display(b, mats, poses["Hal"][:2] if poses else (-3, -8))
        target = (0, -2, 29)
        location = Vector((-30, -254, 82))
    if view == "names":
        # Lift the dark base faces for the small engraved-name panel in print.
        s.view_settings.exposure = 1.65
        target = (0, 0, 36)
        location = Vector((0, -0.001, 222))
        light((-70, -85, 65), 230000, 40, (1, 0.88, 0.73))
    if view == "resin-back":
        location = Vector((33, 220, 83))
    if view == "resin-parts":
        target = (1, 0, 27)
        location = Vector((35, -149, 85))
if view in ("rear", "rear-parts"):
    light((178, -45, 58), 180000, 79, (1, 0.84, 0.7))
    target = (67, 0, 29) if view == "rear" else (55, 0, 36)
    location = Vector((275, -46, 80) if view == "rear" else (433, -96, 195))
if view == "chin":
    target = (32, 0, 28)
    location = Vector((-162, -48, 52))
if view == "deck":
    target = (49, 0, 28)
    location = Vector((-113, -210, 134))
if view == "parts":
    target = (48, 0, 40)
    location = Vector((-131, -311, 265))
if view == "outpost":
    target = (37, -23, 30)
    location = Vector((-91, -354, 119))
b.ops.object.camera_add(location=location)
s.camera = b.context.object
aim(s.camera, target)
s.camera.data.lens = 64
if resin and view != "resin-kit":
    s.camera.data.lens = 58
    s.render.resolution_y = round(
        int(width) * (0.73 if view == "resin-parts" else 0.49)
    )
if view == "relay-heavy":
    s.render.resolution_y = int(width)
    s.camera.data.lens = 61
if view in ("squad-heavy", "resin", "names"):
    s.render.resolution_y = round(int(width) * (0.34 if view == "names" else 0.55))
s.camera.data.clip_end = 5100
if view == "hal-cloak":
    sys.path.insert(0, str(ROOT / "cad"))
    from banner import display

    display(b, mats, (-4, -9))
    s.camera.location = Vector((-60, 105, 86))
    aim(s.camera, (-13, -9, 30))
    s.render.resolution_y = round(int(width) * 1.10)
if view == "resin-kit":
    sys.path.insert(0, str(ROOT / "cad"))
    from banner import display

    display(
        b,
        mats,
        (-31, -42) if battlefield and battlefield.startswith("relay-") else (23, -78),
    )
    s.camera.location = Vector((-122, -360, 137))
    aim(s.camera, (31, -28, 30))
    s.camera.data.lens = 60
    s.render.resolution_y = round(int(width) * 0.68)
if view == "outpost":
    import sys

    sys.path.insert(0, str(ROOT / "cad"))
    from outpost import decorate

    s.camera.data.lens = 61
    decorate(s, mats, light)
if view == "rear-parts":
    s.camera.data.type = "ORTHO"
    s.camera.data.ortho_scale = 228
if view in ("exploded-squad", "exploded-carrier"):
    s.camera.data.type = "ORTHO"
    point, eye, extent, ratio = {
        "exploded-squad": ((0, 0, 20), (-20, -405, 195), 292, 0.384),
        "exploded-carrier": ((52, 0, 19), (-74, -435, 321), 315, 0.813),
    }[view]
    s.camera.location = eye
    aim(s.camera, point)
    s.camera.data.ortho_scale = extent
    s.render.resolution_y = round(int(width) * ratio)
    if view == "exploded-carrier":
        light((180, -90, 120), 290000, 92, (1, 0.9, 0.8))
    if view == "exploded-squad":
        from banner import display

        display(b, mats, (56, 0))
        assert len([obj for obj in s.objects if obj.type == "MESH"]) == 20
if battlefield:
    from board_scene import stage

    stage(s, ROOT, battlefield, aim, mats)
if "--save-scene" in sys.argv:
    assert output_name in ("resin-kit", "citadel") and not battlefield
    scheme = "Citadel" if archive else "Army-Painter"
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 0.001
    s.unit_settings.length_unit = "MILLIMETERS"
    for image in b.data.images:
        if image.source == "FILE" and image.filepath:
            image.pack()
            image.filepath_raw = "//" + Path(image.filepath).name
    for area in b.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.region_3d.view_perspective = "CAMERA"
            space.overlay.show_overlays = False
            space.shading.color_type = "MATERIAL"
    filepath = s.render.filepath
    s.render.filepath = f"//{scheme}.png"
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(
        filepath=str(ROOT / "cad" / f"Genesis-{scheme}.blend"),
        compress=True,
        relative_remap=False,
    )
    s.render.filepath = filepath
b.ops.render.render(write_still=True)
if view == "resin":
    (folder / "squad-heavy.png").write_bytes((folder / "resin.png").read_bytes())
if view == "resin-kit" and not battlefield and not paint_reference and not archive:
    # Both URLs are shared externally. Git stores their identical contents once.
    (folder / "kit.png").write_bytes((folder / "resin-kit.png").read_bytes())
