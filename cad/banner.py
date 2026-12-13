"""Printable squad standard and its matching Blender preview. Units are mm."""

from pathlib import Path
from subprocess import run
from math import sin, cos, pi

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cad" / "cache"
POLE_XY = (-10.82, -8.38)
POLE_FLOOR = 1.22
POLE_LENGTH = 60
POLE_RADIUS = 0.75
SOCKET_RADIUS = 0.95


def face(reverse=False, dark=False):
    ground, edge = ("#202633", "#ff842c") if dark else ("#f26512", "#232631")
    flip = "translate(20 0) scale(-1 1)" if reverse else ""
    cx = 9 if reverse else 11
    return f'''<rect width="20" height="17" fill="{ground}"/>
    <g transform="{flip}" fill="{edge}">
    <path d="M0 0H6L0 7ZM0 17H6L0 10ZM0 6L2.7 8.5L0 11Z"/>
    <path stroke="{edge}" fill="none" stroke-width=".48" d="M.8 .9H19V16.1H.8L4 8.5Z"/>
    <path d="M17 2h1v13h-1z"/>
    </g>
    <g transform="translate({cx} 7.7) rotate(12)" fill="#fff2cd">
    <path fill-rule="evenodd" d="M-3.95-4H.4C4-4 4.7-1.3 2.6-.1C5.2 .9 4 4 .4 4H-3.95V2.8H-2.8V-2.8H-3.95ZM-.8-2.6V-.7H.3C2-.7 2-2.6 .3-2.6ZM-.8 .65V2.6H.4C2.5 2.6 2.5 .65 .4 .65Z"/>
    <path d="M-1.95-5.45h.78v1.8h-.78zM-.25-5.45h.78v1.8h-.78zM-1.95 3.8h.78v1.65h-.78zM-.25 3.8h.78v1.65h-.78z"/>
    </g>
    <text font-family="Lato" font-weight="900" font-size="2.2" x="{cx}" y="15.25" text-anchor="middle" fill="#fff2cd">XXI</text>'''


def strip(x, y, dark=False):
    # Wrap around the rod, with room for the paper thickness and a small slip fit.
    sleeve = round(2 * pi * POLE_RADIUS + 0.7, 1)
    return f"""<g transform="translate({x} {y})">{face(False, dark)}
    <rect x="20" width="{sleeve}" height="17" fill="#b48348"/>
    <g transform="translate({20 + sleeve} 0)">{face(True, dark)}</g></g>"""


def texture(back=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    data = f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="680" viewBox="0 0 20 17">{face(back)}</svg>'
    run(
        ["rsvg-convert", "-o", CACHE / ("reverse.png" if back else "standard.png")],
        input=data.encode(),
        check=True,
    )


def display(b, mats, origin):
    texture()
    texture(True)
    x, y = [a + c for a, c in zip(origin, POLE_XY)]
    top = POLE_FLOOR + POLE_LENGTH
    b.ops.mesh.primitive_cylinder_add(
        vertices=48,
        radius=POLE_RADIUS,
        depth=POLE_LENGTH,
        location=(x, y, top - POLE_LENGTH / 2),
    )
    b.context.object.data.materials.append(mats["brass"])
    points = []
    faces = []
    n = 96
    # Integrate the tangent to keep both edges 20 mm, as cut from the flag sheet.
    a, b0, c = x - 0.74, y - 0.18, top - 18
    for i in range(n + 1):
        if i:
            t = (i - 0.5) / n
            yaw = (0.66 + 0.47 * t) * sin(2.58 * pi * t + 0.65)
            pitch = -0.18 * sin(2.58 * pi * t + 0.32) + 0.14 * t
            a -= 20 / n * cos(yaw) * cos(pitch)
            b0 += 20 / n * sin(yaw) * cos(pitch)
            c += 20 / n * sin(pitch)
        for dz in (0, 17):
            points.append((a, b0, c + dz))
        if i:
            j = 2 * i
            faces.append((j, j - 2, j - 1, j + 1))
    mesh = b.data.meshes.new("Printed paper")
    mesh.from_pydata(points, [], faces)
    mesh.update()
    layer = mesh.uv_layers.new()
    for loop in mesh.loops:
        i, dz = divmod(loop.vertex_index, 2)
        layer.data[loop.index].uv = (1 - i / n, dz)
    ob = b.data.objects.new("Removable standard", mesh)
    b.context.scene.collection.objects.link(ob)
    mat = b.data.materials.new("Genesis orange")
    mat.use_nodes = True
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = b.data.images.load(str(CACHE / "standard.png"))
    tree.links.new(
        tex.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"]
    )
    mesh.materials.append(mat)
    for f in mesh.polygons:
        f.use_smooth = True
    back = mat.copy()
    back.name = "Genesis reverse"
    graph = back.node_tree
    pic = next(node for node in graph.nodes if node.type == "TEX_IMAGE")
    pic.image = b.data.images.load(str(CACHE / "reverse.png"))
    mapping = graph.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (-1, 1, 1)
    mapping.inputs["Location"].default_value = (1, 0, 0)
    coords = graph.nodes.new("ShaderNodeTexCoord")
    graph.links.new(coords.outputs["UV"], mapping.inputs["Vector"])
    graph.links.new(mapping.outputs["Vector"], pic.inputs["Vector"])
    mesh.materials.append(back)
    thickness = ob.modifiers.new("Printed paper thickness", "SOLIDIFY")
    thickness.thickness = 0.14
    thickness.material_offset = 1
    print(
        "Flag projected width, depth",
        x - 0.74 - a,
        max(q[1] for q in points) - min(q[1] for q in points),
    )
