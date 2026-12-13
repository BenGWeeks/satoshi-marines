"""Render the solids from carrier.py with Blender 4.5 Cycles, in painted and exploded views."""

import bpy as b
from mathutils import Vector
from pathlib import Path
import sys, json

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
s.render.filepath = str(ROOT / "renders" / (view + ".png"))
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.world = b.data.worlds.new("Studio")
s.world.color = (0.28, 0.32, 0.38)
palette = {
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


def material(name):
    base, metal, rough = palette[name]
    rgb = [(int(base[k : k + 2], 16) / 255) ** 2.2 for k in (0, 2, 4)]
    m = b.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = rough
    if name in ("light", "glass"):
        bs.inputs["Emission Color"].default_value = (*rgb, 1)
        bs.inputs["Emission Strength"].default_value = 2.7 if name == "light" else 0.38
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
    link(noise(2 if name != "floor" else 0.37), shade.inputs[0])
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
if view == "cutaway":
    entries = json.loads((CACHE / "cutaway.json").read_text())
if view in ("squad", "kit", "lift"):
    entries += json.loads((CACHE / "marines.json").read_text())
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
    if view == "exploded":
        ob.location = spread[piece]


def aim(obj, target):
    obj.rotation_euler = (
        (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


def light(p, energy, size, color, y=None):
    b.ops.object.light_add(type="AREA", location=p)
    l = b.context.object
    l.data.energy = energy
    l.data.shape = "RECTANGLE"
    l.data.size = size
    l.data.size_y = y or size
    l.data.color = color
    aim(l, (52, 0, 13))


light((-45, -80, 155), 395000, 118, (1, 0.89, 0.78))
light((145, 35, 115), 515000, 100, (0.68, 0.82, 1), 43)
light((72, -155, 53), 130000, 105, (1, 0.79, 0.62), 30)
light((-75, 50, 68), 169000, 95, (0.75, 0.87, 1))
b.ops.mesh.primitive_plane_add(
    size=3000, location=(0, 0, -0.03 if view != "exploded" else -7)
)
b.context.object.data.materials.append(mats["floor"])
target = (49, 0, 20)
if view == "exploded":
    target = (48, 0, 29)
location = Vector(target) + Vector(
    (-139, -207, 110) if view != "exploded" else (-108, -259, 177)
)
if view == "squad":
    target = (0, 0, 20)
    location = Vector((0, -205, 74))
if view == "kit":
    target = (42, -25, 19)
    location = Vector((-95, -267, 141))
if view == "cutaway":
    target = (-3, 0, 33)
    location = Vector((-42, -161, 96))
if view == "lift":
    target = (0, 0, 23)
    location = Vector((-40, -217, 147))
b.ops.object.camera_add(location=location)
s.camera = b.context.object
aim(s.camera, target)
s.camera.data.lens = 64 if view != "exploded" else 58
if view == "kit":
    s.camera.data.lens = 54
if view == "squad":
    s.camera.data.lens = 57
if view == "cutaway":
    s.camera.data.lens = 46
if view == "lift":
    s.camera.data.lens = 56
s.camera.data.clip_end = 3000
b.ops.render.render(write_still=True)
