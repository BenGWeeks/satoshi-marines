"""Two flat-backed, clip-off miniature sprues. All coordinates in mm."""

import json
import re
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import manifold3d as md
import numpy as np
import trimesh as tm
from full_plate import (
    DEPTH,
    LAYOUT,
    NAME_HALF_SIZE,
    NAME_TOLERANCE,
    PROJECT,
    ROOT,
    part,
)

OUT = ROOT / "boxed"
CACHE = ROOT / "cad/cache/sprue"
FULL = OUT / "Genesis-33-PLA-MK3S.3mf"
TANK = OUT / "Carrier-16-PLA-MK3S.3mf"
SQUAD = OUT / "Squad-17-PLA-MK3S.3mf"
R = 1.5
# Coordinates at the runner centrelines. The two outside rectangles stay separate.
LEFT, RIGHT = 5.6, 244.4
T0, T1 = 5.5, 141.5
S0, S1 = 147.3, 204.4


def join(solids):
    return md.Manifold.batch_boolean(solids, md.OpType.Add)


def solid(mesh):
    value = md.Manifold(
        md.Mesh64(np.asarray(mesh.vertices), np.asarray(mesh.faces, dtype=np.uint64))
    )
    assert value.status() == md.Error.NoError and not value.is_empty()
    return value


def mesh(obj):
    data = obj.to_mesh64()
    return tm.Trimesh(data.vert_properties[:, :3].copy(), data.tri_verts, process=False)


def rail(a, b):
    # A 3 mm wide sole with short vertical sides, then a half-round top.
    x, y = np.subtract(b, a)
    dx, dy = np.array([-y, x]) / np.hypot(x, y)
    profile = [(-R, 0), (R, 0)] + [
        (R * np.cos(t), 0.5 + R * np.sin(t)) for t in np.linspace(0, np.pi, 13)
    ]
    return md.Manifold.hull_points(
        [(u + dx * w, v + dy * w, z) for u, v in (a, b) for w, z in profile]
    )


def outline(bottom, top):
    corners = [(LEFT, bottom), (RIGHT, bottom), (RIGHT, top), (LEFT, top)]
    return [rail(corners[i - 1], v) for i, v in enumerate(corners)]


class Frame:
    def __init__(self, label, rails):
        self.label = label
        self.rails = join(rails)
        assert len(self.rails.decompose()) == 1
        self.pieces = {}
        self.tabs = []
        self.boxes = {}
        self.gates = {}

    def place(self, name, x, y, gates, turn=0):
        # Gates run along X or Y from a runner to the middle of a low edge.
        shape = part(name)
        if turn:
            shape.apply_transform(
                tm.transformations.rotation_matrix(turn * np.pi / 2, [0, 0, 1])
            )
        shape.apply_translation([x, y, 0] - shape.bounds[0])
        obj = solid(shape)
        assert name not in self.pieces
        assert (obj ^ self.rails).volume() < 1e-7, (name, "touches runner")
        for other, bounds in self.boxes.items():
            gap = np.maximum(
                bounds[0, :2] - shape.bounds[1, :2], shape.bounds[0, :2] - bounds[1, :2]
            ).max()
            assert gap > 2.4, (name, other, gap)
        self.pieces[name] = obj
        self.boxes[name] = shape.bounds
        self.gates[name] = []
        for side, origin, offset in gates:
            axis = 0 if side in "LR" else 1
            cross = 1 - axis
            sign = 1 if side in "LB" else -1
            mid = shape.bounds.mean(axis=0)[cross] + offset
            # Find the first surface within the tab's footprint, even on irregular bases.
            tip = shape.bounds[1 if sign > 0 else 0, axis]
            width = 1.28 if self.label == "Carrier" or name.endswith("/Body") else 1.04

            def tab(distance, height=0.81):
                far = origin + sign * distance
                return md.Manifold.hull_points(
                    [
                        (u, v, z) if axis == 0 else (v, u, z)
                        for u, w in [(origin, 1.95), (far, width)]
                        for v in [mid - w / 2, mid + w / 2]
                        for z in [0, height]
                    ]
                )

            reach = abs(tip - origin) + 1
            probe = obj ^ tab(reach, 0.18)
            assert probe.volume() > 0.025, (name, side, mid, "missed footprint")
            hit = probe.bounding_box()[axis + (0 if sign > 0 else 3)]
            length = sign * (hit - origin) + 0.62
            assert 2.6 < length < 21, (name, length)
            for extra in np.arange(0, 4, 0.25):
                gate = tab(length + extra)
                overlap = (gate ^ obj).volume()
                floor_overlap = (obj ^ tab(length + extra, 0.18)).volume()
                if overlap >= 0.24 and floor_overlap > 0.04:
                    break
            assert (
                overlap > 0.11
                and floor_overlap > 0.025
                and (gate ^ self.rails).volume() > 0.1
            ), (name, side, mid, overlap)
            self.tabs.append(gate)
            self.gates[name].append(gate)
        return self

    def finish(self):
        # No contacts with neighbouring models or accidental extra connections.
        for name, obj in self.pieces.items():
            for g in self.tabs:
                if g not in self.gates[name]:
                    assert (obj ^ g).volume() < 1e-7, (name, "unwanted tab")
        frame = join([self.rails, *self.tabs])
        assert len(frame.decompose()) == 1
        value = join([frame, *self.pieces.values()]).simplify(0.0001)
        assert value.status() == md.Error.NoError
        assert len(value.decompose()) == 1, self.label
        m = mesh(value)
        assert m.is_volume and m.body_count == 1
        print(
            self.label,
            len(self.pieces),
            "pieces",
            len(self.tabs),
            "tabs",
            m.bounds,
            flush=True,
        )
        print(
            "runner volume",
            round(value.volume() - sum(s.volume() for s in self.pieces.values()), 2),
            flush=True,
        )
        m.export(OUT / (self.label + "-sprue.stl"))
        reloaded = tm.load(OUT / (self.label + "-sprue.stl"))
        assert reloaded.is_volume and reloaded.body_count == 1, (
            self.label,
            reloaded.is_watertight,
            reloaded.body_count,
        )
        self.model = m
        self.frame = mesh(frame)
        self.frame.export(CACHE / (self.label + "-runners.stl"))
        (CACHE / (self.label + ".json")).write_text(
            json.dumps({k: b.tolist() for k, b in self.boxes.items()})
        )


def carrier():
    rails = outline(T0, T1) + [
        rail((LEFT, 53.7), (RIGHT, 53.7)),
        rail((LEFT, 93), (RIGHT, 93)),
        rail((118, T0), (118, 53.7)),
        rail((112, 53.7), (112, 93)),
        rail((82.6, 93), (82.6, T1)),
        rail((127, 93), (127, T1)),
        rail((182, 93), (182, T1)),
    ]
    f = Frame("Carrier", rails)
    for name, x in [("Port", 10.5), ("Starboard", 121.5)]:
        f.place(
            name,
            x,
            10.5,
            [("B", T0, -31), ("B", T0, 31), ("T", 53.7, -31), ("T", 53.7, 31)],
        )
    for name, x in [("Hull-Near", 10.5), ("Hull-Far", 115.5)]:
        f.place(
            name,
            x,
            57,
            [("B", 53.7, -26), ("B", 53.7, 26), ("T", 93, -26), ("T", 93, 26)],
        )
    f.place(
        "Deck",
        10.5,
        96.5,
        [("B", 93, -19), ("B", 93, 19), ("T", T1, -19), ("T", T1, 19)],
    )
    f.place("Prow", 85.5, 96.5, [("L", 82.6, 0), ("R", 127, 0), ("B", 93, 0)])
    f.place("Doors", 130.5, 96.5, [("B", 93, -11), ("B", 93, 11)])
    f.place("Badge-Port", 130.5, 120, [("T", T1, -5), ("T", T1, 5)])
    f.place("Badge-Starboard", 157, 120, [("T", T1, -5), ("T", T1, 5)])
    f.place("Crown-A", 186, 96.5, [("L", 182, -4), ("L", 182, 4)])
    f.place("Crown-B", 205, 96.5, [("B", 93, 0)])
    f.place("Front-skid", 184.5, 129, [("T", T1, -10), ("T", T1, 10)])
    f.place("Rear-skid", 231, 11, [("R", RIGHT, -10), ("R", RIGHT, 10)], 1)
    f.place("Date", 228, 100, [("R", RIGHT, -9), ("R", RIGHT, 9)], 1)
    f.place("Dish", 219, 57, [("B", 53.7, 0), ("R", RIGHT, 0)])
    f.place("Stand", 222, 78.8, [("T", 93, 0)])
    return f


def squad():
    f = Frame(
        "Squad",
        outline(S0, S1)
        + [
            rail((126.5, S0), (126.5, S1)),
            rail((LEFT, 187), (126.5, 187)),
            rail((126.5, 175.2), (RIGHT, 175.2)),
            rail((47, S0), (47, 187)),
            rail((87, S0), (87, 187)),
        ],
    )
    for name, x in [("Relay", 11), ("Hal", 51), ("Vault", 91)]:
        f.place(name + "/Body", x, 151.6, [("B", S0, 0), ("T", 187, 0)])
        f.place(name + "/Helmet", x + 11.8, 191, [("T", S1, 0)])
    for i, (name, offset) in enumerate(
        [
            ("Relay/Arm-A", 2.6),
            ("Relay/Arm-B", -2.7),
            ("Hal/Arm-A", 0.3),
            ("Hal/Arm-B", 1.5),
            ("Vault/Arm-A", 2.6),
            ("Vault/Arm-B", -2.7),
        ]
    ):
        f.place(name, 130 + 16 * i, 152, [("B", S0, offset)])
    f.place("Relay/Gatling", 227, 152, [("B", S0, 0), ("T", 175.2, 0)])
    f.place("Hal/Pack", 131, 181, [("T", S1, 1.5), ("T", S1, 13.9)])
    f.place("Relay/Pack", 170, 185, [("T", S1, 0)])
    f.place("Vault/Pack", 194, 185, [("T", S1, 0)])
    f.place("Vault/Coffer", 220, 185, [("T", S1, -6), ("T", S1, 6)])
    return f


def project(frames, path):
    # Use standard 3MF build transforms so a single sprue also prints centred.
    with ZipFile(PROJECT) as base, ZipFile(path, "w", ZIP_DEFLATED) as z:
        for entry in (
            "[Content_Types].xml",
            "_rels/.rels",
            "Metadata/Prusa_Slicer_wipe_tower_information.xml",
        ):
            z.writestr(entry, base.read(entry))
        has_figures = any(f.label == "Squad" for f in frames)
        raw = base.read("Metadata/Slic3r_PE.config").decode()
        for key, val in {
            "support_material": int(has_figures),
            "support_material_threshold": 35,
            "support_tree_angle": 12,
            "support_tree_angle_slow": 10,
            "brim_width": 0,
            "print_settings_id": "Genesis sprues 0.15mm PLA",
            "notes": "MK3S+ 0.4 mm. Flat runners. Organic supports for miniatures only.",
        }.items():
            raw, n = re.subn(rf"(?m)^; {key} = .*$", f"; {key} = {val}", raw)
            assert n == 1
        z.writestr("Metadata/Slic3r_PE.config", raw)
        config = ET.Element("config")
        header = base.read("3D/3dmodel.model").split(b"<resources>")[0]
        items = []
        with z.open("3D/3dmodel.model", "w") as model:
            model.write(header + b"<resources>")
            for i, f in enumerate(frames, 1):
                m = f.model
                label = f.label + " sprue"
                obj = ET.SubElement(config, "object", id=str(i), instances_count="1")
                ET.SubElement(obj, "metadata", type="object", key="name", value=label)
                ET.SubElement(
                    obj,
                    "metadata",
                    type="object",
                    key="support_material",
                    value=str(int(f.label == "Squad")),
                )
                vol = ET.SubElement(
                    obj, "volume", firstid="0", lastid=str(len(m.faces) - 1)
                )
                ET.SubElement(vol, "metadata", type="volume", key="name", value=label)
                ET.SubElement(
                    vol, "metadata", type="volume", key="volume_type", value="ModelPart"
                )
                delta = 105 - m.bounds.mean(axis=0)[1] if len(frames) == 1 else 0
                items.append(
                    f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 0 {delta} 0" printable="1"/>'
                )
                model.write(f'<object id="{i}" type="model"><mesh><vertices>'.encode())
                model.write(
                    "".join(
                        f'<vertex x="{x:.12g}" y="{y:.12g}" z="{z:.12g}"/>\n'
                        for x, y, z in m.vertices
                    ).encode()
                )
                model.write(b"</vertices><triangles>")
                block = np.zeros(len(m.faces), bool)
                for name, bounds in f.boxes.items():
                    if name.endswith("/Body"):
                        xy = m.triangles[:, :, :2] - bounds.mean(axis=0)[:2]
                        heights = m.triangles[:, :, 2]
                        faces = (
                            (np.abs(xy) < NAME_HALF_SIZE).all(axis=(1, 2))
                            & (heights <= DEPTH + NAME_TOLERANCE).all(axis=1)
                            & (abs(heights - DEPTH) < NAME_TOLERANCE).any(axis=1)
                        )
                        assert faces.any()
                        block |= faces
                attr = ' slic3rpe:custom_supports="8"'
                model.write(
                    "".join(
                        f'<triangle v1="{a}" v2="{b}" v3="{c}"{attr if marked else ""}/>\n'
                        for (a, b, c), marked in zip(m.faces, block, strict=True)
                    ).encode()
                )
                model.write(b"</triangles></mesh></object>")
            model.write(
                ("</resources><build>" + "".join(items) + "</build></model>").encode()
            )
        ET.indent(config)
        z.writestr(
            "Metadata/Slic3r_PE_model.config",
            ET.tostring(config, encoding="utf-8", xml_declaration=True),
        )


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    tank, figures = carrier(), squad()
    assert set(tank.pieces) | set(figures.pieces) == {name for name, _, _ in LAYOUT}
    assert len(tank.pieces) == 16 and len(figures.pieces) == 17
    for f in (tank, figures):
        f.finish()
    assert figures.model.bounds[0, 1] - tank.model.bounds[1, 1] > 2.5
    project([tank, figures], FULL)
    project([tank], TANK)
    project([figures], SQUAD)
