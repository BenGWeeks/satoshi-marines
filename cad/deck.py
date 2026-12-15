"""Cold Wallet II. Split the existing hull. All roof decoration is solid and fixed."""

import json
import subprocess
from itertools import combinations
from math import cos, pi, sin
from zipfile import ZIP_DEFLATED, ZipFile

import cadquery as cq
import native as sc
import numpy as np
import trimesh as tm
from carrier import (
    CACHE,
    ROOT,
    combine,
    disc,
    door,
    hull,
    mesh,
    numerals,
    octagon,
    panel,
    polygon,
    project,
    ring,
    roof,
    shift,
    track,
)

out = ROOT / "carrier-ii"
out.mkdir(exist_ok=True)
renders = []
assembly = cq.Assembly(name="Cold Wallet II")
solids = {}
bed = []


def put(name, layers, pose, rotate_at, xy):
    obj = combine([m for c, m in layers])
    assert obj.isValid() and len(obj.Solids()) == 1, name
    solids[name] = obj.moved(pose)
    for c in sorted(set(c for c, m in layers)):
        file = "II-" + name + "-" + c + ".stl"
        mesh(
            cq.Compound.makeCompound([m for k, m in layers if k == c]).moved(pose)
        ).export(CACHE / file)
        renders.append((name, c, file))
    p = mesh(obj.moved(rotate_at))
    p.apply_translation([0, 0, 0] - p.bounds[0])
    assert p.is_volume and p.body_count == 1
    p.export(out / (name + ".stl"))
    put_mesh(name, p, xy)


def put_mesh(name, p, xy):
    p.apply_translation([*xy, 0] - p.bounds[0])
    print(name, p.bounds, flush=True)
    assert np.all(p.bounds[1, :2] < [245, 205])
    for b in bed:
        assert (
            np.max(np.maximum(p.bounds[0] - b.bounds[1], b.bounds[0] - p.bounds[1])) > 3
        )
    bed.append(p)


def date_panel():
    # One plate bridges the centre seam on the 45 degree rear bevel.
    at = cq.Plane((97.5, 0, 35.5), (0, 1, 0), (1, 0, 1)).location
    data = [
        ("rubber", panel(-17.6, -4.45, 35.2, 8.9, 0, 0.85, 1.42)),
        ("armour", panel(-17.05, -3.9, 34.1, 7.8, 0.72, 1.21, 1.04)),
    ]
    digits = [disc(x, 0, 0.63, 0, 0.68, 10) for x in (-9.83, 0.17)]
    for x, char in zip(
        (-16.3, -12.2, -7.42, -3.3, 3.52, 7.77, 12.02, 16.27), "03012009"
    ):
        if char == "0":
            mark = panel(-1.59, -2.52, 3.18, 5.04, 0, 0.68, 0.54).cut(
                panel(-0.79, -1.72, 1.58, 3.44, -1, 2, 0.2)
            )
        elif char == "1":
            mark = polygon(
                [
                    (-1.23, 1.5),
                    (-0.2, 2.52),
                    (0.46, 2.52),
                    (0.46, -1.72),
                    (1.31, -1.72),
                    (1.31, -2.52),
                    (-1.3, -2.52),
                    (-1.3, -1.72),
                    (-0.38, -1.72),
                    (-0.38, 1.25),
                    (-1.23, 0.61),
                ],
                0,
                0.68,
            )
        elif char == "9":
            mark = polygon(
                [
                    (-1.58, 2.02),
                    (-1.08, 2.52),
                    (1.08, 2.52),
                    (1.58, 2.02),
                    (1.58, -2.02),
                    (1.08, -2.52),
                    (-1.35, -2.52),
                    (-1.35, -1.72),
                    (0.78, -1.72),
                    (0.78, -0.51),
                    (-1.08, -0.51),
                    (-1.58, -0.01),
                ],
                0,
                0.68,
            ).cut(panel(-0.78, 0.29, 1.56, 1.43, -1, 2))
        else:
            left = char == "2"
            mark = polygon(
                [
                    (-1.54, 2.52),
                    (1.12, 2.52),
                    (1.54, 2.1),
                    (1.54, -0.4 if left else -2.05),
                ]
                + (
                    [
                        (-0.73, -0.4),
                        (-0.73, -1.72),
                        (1.54, -1.72),
                        (1.54, -2.52),
                        (-1.54, -2.52),
                        (-1.54, 0.4),
                    ]
                    if left
                    else [
                        (1.07, -2.52),
                        (-1.54, -2.52),
                        (-1.54, -1.72),
                        (0.73, -1.72),
                        (0.73, -0.4),
                        (-1.11, -0.4),
                        (-1.11, 0.4),
                    ]
                )
                + [(0.73, 0.4), (0.73, 1.72), (-1.54, 1.72)],
                0,
                0.68,
            )
        digits.append(mark.translate((x, 0, 0)))
    for d in digits:
        data.append(("iron", d.scale(0.6).translate((0, 0, 1.17))))
    for x in (-14.4, 14.4):
        data.append(("steel", disc(x, 0, 0.81, 1.1, 1.58, 8)))
    put("Date", data, at, shift(), (194, 172))


def skids():
    # Seat on the two uninterrupted sloping faces beneath the hull.
    for s, name, x, y in [(-1, "Front-skid", 6, 161), (1, "Rear-skid", 98, 177)]:
        at = cq.Plane((x, 0, 9), (0, s, 0), (s, 0, -1)).location
        layers = [
            ("armour", panel(-19.6, -3.86, 39.2, 7.72, 0, 1.08, 0.83)),
            ("steel", panel(-18.9, 1.98, 37.8, 1.38, 1, 1.63, 0.36)),
            ("iron", panel(-18.9, -3.2, 37.8, 1.38, 1, 1.59, 0.36)),
            ("orange", panel(-3.2, -1.56, 6.4, 3.12, 1, 1.45, 0.27)),
        ]
        for u in (-16.8, -8.35, 8.35, 16.8):
            layers.append(("brass", disc(u, 0, 0.9, 1, 1.64, 6)))
        put(name, layers, at, shift(), (120, y))


def door_leaves(s):
    # Both sculpted door leaves share the same flat backing, including the lamps.
    data = []

    def strip(label, c, p, lo=0.48, hi=19.6):
        y0, y1 = sorted([lo * s, hi * s])
        data.append((c, project(p, y0, y1)))

    def end(label, c, p, x0, x1):
        p = [(u * s, v) for u, v in p]
        solid = (
            cq.Workplane("YZ", origin=(x0, 0, 0))
            .polyline(p)
            .close()
            .extrude(x1 - x0)
            .val()
        )
        data.append((c, solid))

    strip(
        "Lamp block",
        "steel",
        [
            (101.24, 12.2),
            (102.3, 12.2),
            (102.61, 12.5),
            (102.61, 16.98),
            (102.13, 17.44),
            (101.24, 17.44),
        ],
        13.84,
    )

    def pad(label, paint, u, z, w, h, chamfer, start, finish):
        end(label, paint, octagon(u, z, w, h, chamfer), start, finish)

    pad("Lamp surround", "shadow", 14.12, 12.72, 5.63, 4.07, 0.41, 102.49, 102.93)
    pad("Tail light", "red", 14.57, 14.6, 4.74, 1.73, 0.39, 102.77, 103.21)
    pad("Side marker", "orange", 14.57, 13.13, 2.42, 0.96, 0.2, 102.77, 103.14)
    pad("Door reveal", "rubber", 0.18, 12.01, 13.58, 19.97, 0.55, 101.24, 101.57)
    pad("Boarding door", "armour", 0.54, 12.48, 12.61, 19.19, 0.69, 101.26, 101.92)
    pad("Centre stile", "steel", 0.54, 12.96, 1.0, 18.17, 0.22, 101.73, 102.25)
    pad("Sill", "steel", 1.69, 12.57, 11.31, 1.33, 0.3, 101.78, 102.33)
    # Eight little louvres across the two doors preserve the original vent motif.
    pad("Kick panel", "iron", 2.05, 14.43, 10.32, 5.25, 0.72, 101.76, 102.17)
    for j in range(4):
        u = 3.02 + 2.24 * j
        end(
            "Louvre " + str(j + 1),
            "steel",
            [(u, 15.29), (u + 1.15, 15.29), (u + 1.89, 18.78), (u + 0.74, 18.78)],
            102.01,
            102.52,
        )
    pad("Vision frame", "steel", 2.28, 25.3, 9.88, 4.97, 0.84, 101.78, 102.35)
    pad("Vision recess", "shadow", 2.82, 25.87, 8.8, 3.81, 0.57, 102.21, 102.68)
    pad("Vision slit", "glass", 3.44, 26.76, 7.56, 2.0, 0.38, 102.49, 103.01)
    pad("Latch recess", "rubber", 2.06, 20.08, 3.42, 4.73, 0.39, 101.82, 102.21)
    pad("Grip", "steel", 3.18, 20.46, 1.04, 3.97, 0.24, 102.08, 102.89)
    for j, z in enumerate([20.43, 23.48]):
        pad("Grip end " + str(j + 1), "brass", 2.76, z, 1.88, 0.96, 0.23, 102.1, 102.96)
    for j, z in enumerate([17.98, 26.66]):
        pad(
            "Hinge strap " + str(j + 1),
            "steel",
            11.24,
            z,
            6.06,
            2.63,
            0.46,
            101.24,
            102.44,
        )
        pad(
            "Hinge knuckle " + str(j + 1),
            "iron",
            13.04,
            z - 0.63,
            2.28,
            3.89,
            0.4,
            101.24,
            103.2,
        )
        pad(
            "Hinge band " + str(j + 1),
            "steel",
            12.94,
            z + 0.88,
            2.5,
            0.9,
            0.16,
            102.71,
            103.41,
        )
    for j in range(3):
        u = 6.37 + j * 1.82
        end(
            "Safety flash " + str(j + 1),
            "orange",
            [(u, 20.94), (u + 0.92, 20.94), (u + 1.95, 23.99), (u + 1.03, 23.99)],
            101.76,
            102.21,
        )
    return data


def doors():
    backing = panel(-19.8, 12.04, 39.6, 19.94, 0, 0.72, 0.63)
    at = cq.Plane((101, 0, 0), (0, 1, 0), (1, 0, 0)).location
    data = [("rubber", backing.moved(at))]
    for side in [-1, 1]:
        for colour, item in door_leaves(side):
            data.append((colour, item.translate((0.34, 0, 0))))
    put("Doors", data, shift(), at.inverse, (194, 143))


def halves():
    tub = hull(rear_vents=False)[0][1]
    sc.param("Wall", 2)
    for s, label, y in [(-1, "Near", 102), (1, "Far", 143)]:
        part = "Hull-" + label
        half = tub.intersect(panel(0, min(0, 20 * s), 105, 20, 0, 43))
        assert abs(tub.Volume() / 2 - half.Volume()) < 1e-5
        begin = len(sc.steps)
        sc.shell(rear_vents=False)
        sc.feature(
            "Hull",
            "Centre cut",
            "XY",
            0,
            44,
            [[(-5, 0), (108, 0), (108, -23 * s), (-5, -23 * s)]],
            "cut",
        )
        sc.steps[begin:] = json.loads(
            json.dumps(sc.steps[begin:]).replace("Hull", part)
        )
        put(
            part,
            [("iron", half)],
            shift(),
            shift(angle=-90 * s),
            (8, y),
        )
    sc.cmd("browser.visibility", folder="sketches", visible=False)
    sc.cmd("file.save", path=str(out / "Split-hull.sc"), cache=True)
    (CACHE / "split.json").write_text(json.dumps(dict(commands=sc.steps)))


def crown_layers():
    # The twin motif is a single casting with flat painted end caps.
    data = [
        ("armour", panel(34, -13, 26, 26, 0, 11.5, 3.75)),
        ("iron", panel(33, -13.3, 25, 26.6, 1.25, 2.4, 3.1)),
        ("steel", panel(35, -11.6, 24, 23.2, 11.35, 12.15, 2.85)),
        ("armour", panel(36, -10.9, 22, 21.8, 11.9, 12.9, 2.32)),
        ("orange", panel(35.9, -2.3, 22, 4.6, 12.7, 13.22, 0.48)),
        ("iron", disc(48, 0, 7.49, 12.8, 13.66, 12)),
        ("orange", disc(48, 0, 6.46, 13.52, 14.11, 12)),
        (
            "bone",
            door()[1][1]
            .translate((0, 0, -1.45))
            .scale(0.76)
            .rotate((0, 0, 0), (0, 0, 1), 90)
            .translate((48, 0, 14.0)),
        ),
    ]
    for s in [-1, 1]:
        data.append(("steel", panel(30.6, s * 5.75 - 5, 6, 10, 1.31, 9.76, 1.16)))
        for x in (38, 55):
            data.append(("brass", disc(x, s * 8.24, 0.86, 12.77, 13.52, 6)))
        for x in range(3):
            data.append(
                ("steel", panel(40 + 3 * x, s * 13.0 - 0.68, 1.56, 1.36, 4.6, 9.6, 0.3))
            )
        for color, start, end, r in [
            ("iron", 8.8, 31.84, 3.61),
            ("steel", 26, 31, 4.41),
            ("steel", 22, 24, 4.07),
            ("steel", 18.2, 20.1, 4.07),
            ("armour", 8.3, 15.1, 4.44),
            ("orange", 10.63, 12.32, 4.58),
            ("shadow", 8.02, 8.76, 3.11),
            ("black", 7.86, 8.22, 1.96),
        ]:
            data.append(
                (
                    color,
                    disc(0, 0, r, start, end, 12)
                    .rotate((0, 0, 0), (0, 1, 0), 90)
                    .translate((0, s * 5.75, 5.97)),
                )
            )
    return data


def fixtures():
    original_roof = roof()
    data = original_roof[:5]
    for c, m in original_roof[5:]:
        p = m.Center()
        if (p.x > 68 and p.y < 0) or p.x < 65:
            data.append((c, m))
    data.extend(
        [
            ("steel", disc(79, 9, 7.3, 2.05, 3.9, 12)),
            ("iron", disc(79, 9, 6.65, 3.77, 4.9, 12)),
        ]
    )
    put("Deck", data, shift(z=39), shift(), (120, 8))
    data = crown_layers()
    crown_pose = shift(47, 0, 43.65, (0, 0, 1), 12) * shift(-47, 0, 0)
    put("Crown", data, crown_pose, shift(axis=(0, 1, 0), angle=90), (120, 56))
    # Angled pedestal. The separate dish prints with a flat back.
    face = shift(79, 9, 14, (1, -1, 0), 43)
    post = disc(79, 9, 4.45, 4.91, 21, 12).cut(
        panel(-20, -20, 40, 40, 0, 23).moved(face)
    )
    put(
        "Stand",
        [
            ("steel", disc(79, 9, 6.02, 4.9, 6.72, 12)),
            ("armour", post),
            ("orange", disc(79, 9, 4.69, 7.26, 8.46, 12)),
        ],
        shift(z=39),
        shift(),
        (147, 56),
    )
    shell = (
        cq.Workplane("XZ")
        .moveTo(0, 0)
        .lineTo(6.2, 0)
        .lineTo(9.5, 3.58)
        .lineTo(9.5, 4.52)
        .lineTo(8.68, 4.52)
        .threePointArc((4.4, 2.12), (0, 1.58))
        .close()
        .revolve(360)
        .val()
    )
    data = [
        ("steel", shell),
        ("orange", ring(0, 0, 9.64, 1.08, 4.21, 4.98)),
        ("iron", disc(0, 0, 1.24, 1.3, 6.8)),
        ("brass", disc(0, 0, 1.86, 6.25, 8.23, 8)),
    ]
    for j in range(21):
        a = 2 * pi * j / 21
        data.append(("brass", disc(9.04 * cos(a), 9.04 * sin(a), 0.48, 4.87, 5.42, 6)))
    put("Dish", data, shift(z=39) * face, shift(), (167, 56))


def sides():
    # Extend the mounting field beyond the height of the plaque, then recess its seat.
    skin = track()
    panel_id = next(
        i
        for i, (c, m) in enumerate(skin)
        if m.BoundingBox().xlen > 89 and abs(m.BoundingBox().zmax - 13.5) < 0.001
    )
    old = skin[panel_id][1]
    rim = panel(45.8, 16.84, 24.10, 20.32, 9.56, 13.5, 2.71)
    pocket = panel(46.6, 17.75, 22.5, 18.5, 12.9, 15, 2.15)
    skin[panel_id] = ("iron", old.fuse(rim).cut(pocket).clean())
    near = shift(y=-20, angle=90)
    far = shift(x=104, axis=(0, 0, 1), angle=180) * near
    for k, pose, xy, mark, cx in [
        ("Port", near, (8, 8), 26.8, 57.85),
        ("Starboard", far, (8, 55), 64.9, 46.15),
    ]:
        side = (
            skin if k == "Port" else [(c, m.mirror("YZ", (52, 0, 0))) for c, m in skin]
        )
        put(k, side + numerals(mark, 22.2, 14.65), pose, shift(), xy)
        put(
            "Badge-" + k,
            door(),
            pose * shift(cx, 27, 12.9),
            shift(),
            (120 if k == "Port" else 149, 134),
        )


# Low triple light clusters on the sloped front panel.
def front_panel():
    from carrier import prow

    layers = prow()[:2]

    for x in (-12, 12):
        # Place the fascia at 45° to compensate for the rake of the panel.
        # Piecewise solid bed support with an angled front and sloped cap.
        mount = (
            cq.Workplane("YZ", origin=(x - 6.45, 0, 0))
            .polyline([(2.1, 1.46), (10.8, 1.46), (7.6, 7.1), (2.1, 1.6)])
            .close()
            .extrude(12.9)
            .val()
        )
        layers.append(("iron", mount))

        def face(q):
            return q.rotate((0, 0, 0), (1, 0, 0), 45).translate((x, 4.85, 4.35))

        layers += [
            ("steel", face(panel(-6.1, -2.65, 12.2, 5.3, -0.28, 0.36, 0.72))),
            ("shadow", face(panel(-5.8, -2.32, 11.6, 4.64, 0.24, 0.60, 0.58))),
        ]
        for off in [-3.65, 0, 3.65]:
            layers += [
                ("steel", face(disc(off, 0, 1.74, 0.47, 0.91, 16))),
                ("light", face(disc(off, 0, 1.36, 0.83, 1.25, 16))),
            ]
        layers += [
            ("steel", panel(x - 6, 11.65, 12, 16.7, 1.47, 2.32, 1.45)),
            ("armour", panel(x - 5.15, 12.5, 10.3, 15, 2.18, 2.63, 1.12)),
            ("iron", panel(x - 4.65, 22.95, 9.3, 3.75, 2.54, 2.97, 0.55)),
            ("glass", panel(x - 4.05, 23.6, 8.1, 2.45, 2.88, 3.3, 0.5)),
        ]
        for dx in (-3.95, 3.95):
            layers.append(("brass", disc(x + dx, 13.8, 0.65, 2.54, 3.08, 6)))
        for j in range(3):
            layers.append(
                ("iron", panel(x - 3.4, 16.15 + j * 1.76, 6.8, 0.99, 2.55, 3, 0.35))
            )
    return layers


def build():
    halves()
    doors()
    skids()
    date_panel()
    fixtures()
    sides()
    pose = shift(3.5, 0, 17.5, (0, 1, 0), -45) * shift(axis=(0, 0, 1), angle=-90)
    front = front_panel()
    lights = [q.moved(pose) for c, q in front if c == "light"]
    assert len(lights) == 6
    for lamp in lights:
        assert min(lamp.Faces(), key=lambda f: f.Center().x).normalAt().x < -0.99999
    put("Prow", front, pose, shift(), (120, 92))
    combine([m for _, m in front]).exportStep(str(out / "Prow.step"))
    tray = tm.load(out / "Tray.stl")
    tray.apply_transform(tm.transformations.rotation_matrix(pi / 2, [0, 0, 1]))
    put_mesh("Tray", tray, (194, 8))
    for k, m in solids.items():
        assembly.add(m, name=k)
    for (n, a), (k, b) in combinations(solids.items(), 2):
        x, y = a.BoundingBox(), b.BoundingBox()
        if any(
            getattr(x, c + "max") <= getattr(y, c + "min") + 1e-5
            or getattr(y, c + "max") <= getattr(x, c + "min") + 1e-5
            for c in "xyz"
        ):
            continue
        v = a.intersect(b).Volume()
        assert v < 1e-5, (n, k, v)
    path = out / "Cold-Wallet-II.step"
    assembly.export(str(path))
    check = cq.importers.importStep(str(path)).val()
    print("Assembly", len(check.Solids()), check.BoundingBox().zlen)
    assert check.isValid() and len(check.Solids()) == 15
    (CACHE / "deck.json").write_text(json.dumps(renders))
    plate = CACHE / "tank.stl"
    tm.util.concatenate(bed).export(plate)
    loaded = tm.load(plate)
    assert loaded.body_count == 16 and loaded.is_volume
    temp = CACHE / "tank.3mf"
    subprocess.run(
        [
            "prusa-slicer",
            "--center",
            "125,100",
            "--export-3mf",
            "--output",
            str(temp),
            str(plate),
        ],
        check=True,
    )
    with (
        ZipFile(temp) as source,
        ZipFile(out / "Cold-Wallet-II-MK3S.3mf", "w", ZIP_DEFLATED) as dest,
    ):
        for f in source.namelist():
            dest.writestr(f, source.read(f))
        dest.writestr(
            "Metadata/Slic3r_PE.config", (ROOT / "cad/mk3s-pla.ini").read_bytes()
        )


if __name__ == "__main__":
    build()
