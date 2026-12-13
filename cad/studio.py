"""Render the solids from carrier.py with Blender 4.5 Cycles, in painted and exploded views."""

import json
import sys
from pathlib import Path

import bpy as b
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cad" / "cache"
view, width, samples = sys.argv[-3:]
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
# Keep Mk I output away from public Mk II links, including renders/kit.png.
prototype = view in ("carrier", "exploded", "squad", "kit", "lift", "cutaway", "primer")
folder = (ROOT / "prototype" if prototype else ROOT) / "renders"
folder.mkdir(parents=True, exist_ok=True)
s.render.filepath = str(folder / (view + ".png"))
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.world = b.data.worlds.new("Studio")
s.world.color = (0.28, 0.32, 0.38)
heavy = view in ("relay-heavy", "squad-heavy")
resin = heavy or view in (
    "outpost",
    "resin",
    "resin-parts",
    "resin-kit",
    "names",
    "resin-grey",
    "resin-back",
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


def material(name):
    base, metal, rough = palette[name]
    rgb = [(int(base[k : k + 2], 16) / 255) ** 2.2 for k in (0, 2, 4)]
    m = b.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = rough
    if name in ("light", "glass", "red"):
        bs.inputs["Emission Color"].default_value = (*rgb, 1)
        bs.inputs["Emission Strength"].default_value = (
            2.7 if name == "light" else (1.35 if resin else 0.38)
        )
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
    if name in ("iron", "armour", "orange", "steel"):
        ramp.elements.new(0.765).color = (0.31, 0.195, 0.104, 1)
    link(noise((4.6 if resin else 2) if name != "floor" else 0.37), shade.inputs[0])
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
    return m


mats = {k: material(k) for k in palette}
spread = {
    "Port": (0, -22, 0),
    "Starboard": (0, 22, 0),
    "Hatch": (0, 0, 31),
    "Hull": (0, 0, 0),
    "Badge-Port": (0, -40, 0),
    "Badge-Starboard": (0, 40, 0),
    "Prow": (-21, 0, 12),
}
entries = json.loads((CACHE / "colors.json").read_text())
if resin:
    entries = []
    for path in sorted((CACHE / "mk2").glob("*.npz")):
        name, part = path.stem.split("-", 1)
        if view == "hal-cloak" and name != "Hal":
            continue
        if view == "names" and part != "Body":
            continue
        if view == "relay-heavy" and name != "Relay":
            continue
        if part == "Gatling" and not heavy:
            continue
        if view == "resin-parts" and name != "Hal":
            continue
        if heavy and name == "Relay" and part in ("Arm-A", "Arm-B"):
            path = path.with_name("Vault-" + part + ".npz")
        data = np.load(path)
        me = b.data.meshes.new(path.stem)
        me.from_pydata(data["p"].tolist(), [], data["f"].tolist())
        me.update()
        colors, indices = np.unique(data["c"], return_inverse=True)
        for c in colors:
            me.materials.append(mats["primer" if view == "resin-grey" else c])
        me.polygons.foreach_set("material_index", indices.astype("int32"))
        ob = b.data.objects.new(path.stem, me)
        s.collection.objects.link(ob)
        ob.location = {"Vault": (-43, 0, 0), "Relay": (49, 0, 0), "Hal": (-4, -9, 0)}[
            name
        ]
        if view == "relay-heavy":
            ob.location = (0, 0, 0)
        if view == "squad-heavy":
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
            ob.rotation_euler.z = {"Vault": -0.22, "Hal": 0, "Relay": -0.33}[name]
        if view == "resin-parts":
            ob.location = {
                "Body": (0, 0, 0),
                "Arm-A": (-12, 0, 2),
                "Arm-B": (12, 0, 2),
                "Helmet": (0, 0, 12),
                "Pack": (-25, 22, 14),
            }[part]
if view in ("outpost", "deck", "parts", "resin-kit", "rear", "rear-parts", "chin"):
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
if view == "cutaway":
    entries = json.loads((CACHE / "cutaway.json").read_text())
if view in ("squad", "kit", "lift"):
    entries += json.loads((CACHE / "marines.json").read_text())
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
for piece, color, file in entries:
    if piece == "Tray" and view != "lift":
        continue
    marine = piece.startswith("Marine")
    if view == "squad" and not marine:
        continue
    if view == "lift" and not marine and piece != "Tray":
        continue
    b.ops.wm.stl_import(filepath=str(CACHE / file))
    ob = b.context.object
    if view == "outpost":
        ob.location.z = 14
    if view == "cutaway":
        ob.location = {
            "Base": (0, 0, 0),
            "Legs": (0, 0, 6),
            "Body": (0, 0, 13),
            "Left": (-13, 0, 14),
            "Right": (13, 0, 14),
            "Head": (0, 0, 26),
            "Pack": (31, 15, 24),
            "Cape": (-45, 5, 12),
            "Arms": (24, -14, 4),
        }[piece]
    if view == "lift":
        ob.location = Vector((0, 0, 15))
        if piece == "Tray":
            ob.location = Vector((-63, 72, 0))
        if piece == "Marine-Vault":
            ob.location.x = -2
        if piece == "Marine-Relay":
            ob.location.x = 2
    if view == "kit" and marine:
        ob.location = Vector((20, -64, 0))
    if view == "squad" and piece == "Marine-Hal":
        ob.location.y = -9
    ob.data.materials.append(mats["primer" if view == "primer" else color])
    if view in ("exploded", "parts", "rear-parts"):
        ob.location = spread[piece]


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
    size=6000, location=(0, 0, -0.03 if view != "exploded" else -7)
)
b.context.object.data.materials.append(mats["floor"])
target = (49, 0, 20)
if view == "exploded":
    target = (48, 0, 29)
location = Vector(target) + Vector(
    (-139, -207, 110) if view != "exploded" else (-108, -259, 177)
)
if resin:
    target = (0, 0, 20)
    location = Vector((-16, -226, 68))
    if view == "relay-heavy":
        target = (-6, -6, 21)
        location = Vector((-22, -111, 56))
    if view == "squad-heavy":
        sys.path.insert(0, str(ROOT / "cad"))
        from banner import display

        display(b, mats, (-3, -8))
        target = (0, -2, 29)
        location = Vector((-30, -254, 82))
    if view == "names":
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
    target = (67, 0, 29) if view == "rear" else (55, 0, 47)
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
if view == "squad":
    target = (0, 0, 20)
    location = Vector((0, -205, 74))
if view in ("kit", "resin-kit"):
    target = (42, -25, 19)
    location = Vector((-95, -267, 141))
if view == "cutaway":
    target = (-3, 0, 33)
    location = Vector((-42, -161, 96))
if view == "lift":
    target = (0, 0, 23)
    location = Vector((-40, -217, 147))
if view == "outpost":
    target = (37, -23, 30)
    location = Vector((-91, -354, 119))
b.ops.object.camera_add(location=location)
s.camera = b.context.object
aim(s.camera, target)
s.camera.data.lens = 64 if view != "exploded" else 58
if view in ("kit", "resin-kit"):
    s.camera.data.lens = 54
if view == "squad":
    s.camera.data.lens = 57
if view == "cutaway":
    s.camera.data.lens = 46
if view == "lift":
    s.camera.data.lens = 56
if resin and view != "resin-kit":
    s.camera.data.lens = 58
    s.render.resolution_y = round(
        int(width) * (0.73 if view == "resin-parts" else 0.49)
    )
if view == "relay-heavy":
    s.render.resolution_y = int(width)
    s.camera.data.lens = 61
if view in ("squad-heavy", "names"):
    s.render.resolution_y = round(int(width) * (0.55 if heavy else 0.34))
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

    display(b, mats, (23, -78))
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
b.ops.render.render(write_still=True)
if view == "resin-kit":
    # Both URLs are shared externally. Git stores their identical contents once.
    (folder / "kit.png").write_bytes((folder / "resin-kit.png").read_bytes())
