"""Lay out Operation Genesis on one 250 × 210 mm bed. All coordinates are mm."""

import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import trimesh as tm
from base_names import DEPTH

ROOT = Path(__file__).resolve().parents[1]
CARRIER = ROOT / "carrier-ii/Cold-Wallet-II-MK3S.3mf"
PROJECT = ROOT / "Genesis-MK3S.3mf"
NAME_HALF_SIZE = np.array([13.5, 3.4])
NAME_TOLERANCE = 0.008  # Meshed recess roofs can sit 0.002 mm above nominal.


def name_recess(mesh):
    """Select the roofs and walls of the lettering under a centred 32 mm base."""
    triangles = mesh.triangles
    xy = triangles[:, :, :2] - mesh.bounds.mean(axis=0)[:2]
    z = triangles[:, :, 2]
    return (
        (np.abs(xy) < NAME_HALF_SIZE).all(axis=(1, 2))
        & (z <= DEPTH + NAME_TOLERANCE).all(axis=1)
        & (np.abs(z - DEPTH) < NAME_TOLERANCE).any(axis=1)
    )


# Lower-left bounds on the bed. Keep the carrier parts in their print orientations.
LAYOUT = [
    ("Port", 7, 7),
    ("Starboard", 7, 51),
    ("Hull-Near", 7, 95),
    ("Hull-Far", 7, 132),
    ("Deck", 116, 7),
    ("Prow", 116, 51),
    ("Crown-A", 159.5, 52),
    ("Crown-B", 179, 52),
    ("Dish", 158.4, 85),
    ("Stand", 181.5, 85),
    ("Doors", 115, 85),
    ("Badge-Port", 116, 109),
    ("Badge-Starboard", 142, 109),
    ("Front-skid", 116, 131),
    ("Rear-skid", 116, 143),
    ("Date", 116, 155),
    ("Relay/Body", 18, 169),
    ("Hal/Body", 54, 169),
    ("Vault/Body", 90, 169),
    ("Relay/Pack", 170, 109),
    ("Vault/Pack", 170, 122),
    ("Hal/Pack", 126, 170),
    ("Relay/Helmet", 128, 192),
    ("Hal/Helmet", 144, 192),
    ("Vault/Helmet", 160, 192),
    ("Relay/Arm-A", 165, 141),
    ("Relay/Arm-B", 182, 141),
    ("Hal/Arm-A", 199, 141),
    ("Hal/Arm-B", 216, 141),
    ("Vault/Arm-A", 165, 167),
    ("Vault/Arm-B", 182, 167),
    ("Vault/Coffer", 202, 174),
    ("Relay/Gatling", 223, 175),
]


def part(name):
    folder = "resin" if "/" in name else "carrier-ii"
    if name in ("Crown-A", "Crown-B"):
        folder = "boxed"
    m = tm.load(ROOT / folder / (name + ".stl"))
    assert m.is_volume and m.body_count == 1
    if name == "Hal/Pack":
        # Rest the two flat pack caps on the bed, away from the fine cloak edge.
        m.apply_transform(tm.transformations.rotation_matrix(np.pi, (1, 0, 0)))
    elif name == "Hal/Arm-B":
        # Pointing finger up, shoulder peg on the bed.
        m.apply_transform(tm.geometry.align_vectors([-1, 0, 0], [0, 0, -1]))
    elif name == "Relay/Gatling":
        # Use the flattest end of the existing solid miniature accessory.
        normals = m.face_normals
        idx = np.flatnonzero((normals @ np.array([-0.823, -0.555, -0.122])) > 0.99999)
        assert len(idx)
        face = idx[np.argmax(m.area_faces[idx])]
        m.apply_transform(tm.geometry.align_vectors(normals[face], [0, 0, -1]))
    return m


def settings(raw):
    changes = {
        "support_material": 1,
        "support_material_auto": 1,
        "support_material_style": "organic",
        "support_material_buildplate_only": 0,
        "support_material_threshold": 30,
        "support_material_xy_spacing": 0.35,
        "brim_width": 1.8,
        "raft_first_layer_expansion": 0,
        "support_tree_angle": 15,
        "support_tree_angle_slow": 10,
        "support_tree_branch_diameter_angle": 2,
        "support_tree_top_rate": "18%",
        "support_tree_branch_diameter": 2,
        "print_settings_id": "Genesis 0.15mm Organic MK3S+",
        "notes": "Genesis full kit. PLA, MK3S+, 0.4 mm. Organic supports.",
    }
    for key, value in changes.items():
        raw, n = re.subn(rf"(?m)^; {key} = .*$", f"; {key} = {value}", raw)
        assert n == 1, key
    return raw


def build(layout=LAYOUT, project=PROJECT, *, with_squad=True):
    bounds = {}
    meshes = []
    items = []
    config = ET.Element("config")
    # Let the small parts share branches, while each body has independent support.
    n = next(i for i, entry in enumerate(layout) if "/" in entry[0])
    groups = [("Carrier", layout[:n])]
    if with_squad:
        groups.extend(
            [
                ("Relay", layout[n : n + 1]),
                ("Hal", layout[n + 1 : n + 2]),
                ("Vault", layout[n + 2 : n + 3]),
                ("Squad parts", layout[n + 3 :]),
            ]
        )
    for idx, (title, group) in enumerate(groups, 1):
        obj = ET.SubElement(config, "object", id=str(idx), instances_count="1")
        ET.SubElement(obj, "metadata", type="object", key="name", value=title)
        if idx == 1:
            ET.SubElement(
                obj, "metadata", type="object", key="support_material", value="0"
            )
        elif idx in (2, 3, 4):
            # Figures on integral bases need different branching from the loose pieces.
            for key, value in {
                "support_material_threshold": "38",
                "support_tree_angle": "12",
                "support_tree_angle_slow": "10",
            }.items():
                ET.SubElement(obj, "metadata", type="object", key=key, value=value)
        first = 0
        vertex = 0
        vertices = []
        faces = []
        for name, x, y in group:
            m = part(name)
            m.apply_translation([x, y, 0] - m.bounds[0])
            assert np.all(m.bounds[0] >= [6, 6, -0.001]) and np.all(
                m.bounds[1] <= [244, 204, 210]
            ), (name, m.bounds)
            for other, b in bounds.items():
                gap = np.maximum(
                    b[0, :2] - m.bounds[1, :2], m.bounds[0, :2] - b[1, :2]
                ).max()
                assert gap >= 3.7, (name, other, gap)
            bounds[name] = m.bounds
            print(name, m.bounds.round(2).flatten(), flush=True)
            vertices.extend(
                '<vertex x="%.10g" y="%.10g" z="%.10g"/>' % tuple(v) for v in m.vertices
            )
            blocked = np.zeros(len(m.faces), dtype=bool)
            if name.endswith("/Body"):
                blocked = name_recess(m)
                assert blocked.any(), f"No engraved faces found on {name}"
            # PrusaSlicer encodes a painted support blocker as 8.
            blocker = ' slic3rpe:custom_supports="8"'
            faces.extend(
                '<triangle v1="%d" v2="%d" v3="%d"%s/>' % (*f, blocker if block else "")
                for f, block in zip(m.faces + vertex, blocked, strict=True)
            )
            vertex += len(m.vertices)
            label = name.replace("/", " - ")
            volume = ET.SubElement(
                obj, "volume", firstid=str(first), lastid=str(first + len(m.faces) - 1)
            )
            first += len(m.faces)
            ET.SubElement(volume, "metadata", type="volume", key="name", value=label)
            ET.SubElement(
                volume, "metadata", type="volume", key="volume_type", value="ModelPart"
            )
        meshes.append(
            f'<object id="{idx}" type="model"><mesh><vertices>\n'
            + "\n".join(vertices)
            + "</vertices><triangles>\n"
            + "\n".join(faces)
            + "</triangles></mesh></object>"
        )
        items.append(
            f'<item objectid="{idx}" transform="1 0 0 0 1 0 0 0 1 0 0 0" printable="1"/>'
        )
    assert len(bounds) == (len(layout) if with_squad else n)
    ET.indent(config)
    with (
        ZipFile(ROOT / "cad/cache/tank.3mf") as base,
        ZipFile(project, "w", ZIP_DEFLATED) as out,
    ):
        for f in (
            "[Content_Types].xml",
            "_rels/.rels",
            "Metadata/Prusa_Slicer_wipe_tower_information.xml",
        ):
            out.writestr(f, base.read(f))
        header = (
            base.read("3D/3dmodel.model")
            .decode()
            .split("<resources>")[0]
            .replace(">tank<", ">Operation Genesis<")
        )
        out.writestr(
            "3D/3dmodel.model",
            header
            + "<resources>\n"
            + "\n".join(meshes)
            + "</resources>\n<build>\n"
            + "\n".join(items)
            + "</build></model>",
        )
        out.writestr(
            "Metadata/Slic3r_PE_model.config",
            ET.tostring(config, encoding="utf-8", xml_declaration=True),
        )
        profile = settings((ROOT / "cad/mk3s-pla.ini").read_text())
        if not with_squad:
            profile = profile.replace(
                "; support_material = 1", "; support_material = 0"
            )
            profile = (
                profile.replace("Genesis full kit.", "Carrier.")
                .replace("Organic supports.", "Supports disabled.")
                .replace("Genesis 0.15mm Organic MK3S+", "Carrier 0.15mm MK3S+")
            )
        out.writestr("Metadata/Slic3r_PE.config", profile)


def loose_projects():
    build()
    build(project=CARRIER, with_squad=False)


if __name__ == "__main__":
    loose_projects()
