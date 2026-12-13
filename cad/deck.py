"""Cold Wallet II. Split the existing hull. All roof decoration is solid and fixed."""

import json
from math import cos, sin, pi
import cadquery as cq
import numpy as np
import trimesh as tm
from carrier import (
    ROOT,
    CACHE,
    track,
    numerals,
    hull,
    roof,
    disc,
    ring,
    polygon,
    project,
    panel,
    door,
    combine,
    mesh,
    shift,
)
import native as sc
from zipfile import ZipFile, ZIP_DEFLATED
import subprocess
from itertools import combinations

out = ROOT / "carrier-ii"
out.mkdir(exist_ok=True)
renders = [
    item
    for item in json.loads((CACHE / "colors.json").read_text())
    if item[0] == "Prow"
]
original = cq.importers.importStep(str(ROOT / "Cold-Wallet.step")).val().Solids()
assert len(original) == 7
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


def stamp(s, name):
    # Small cast date in the rear bevel. Numerals share the same sketch on each half.
    frame = sc.plane([97.5, 0, 35.5], sc.Y, [-(0.5**0.5), 0, 0.5**0.5])
    at = cq.Plane((97.5, 0, 35.5), (0, 1, 0), (1, 0, 1)).location
    digits = []
    for x, char in zip(
        ([-17.42, -13.25, -7.4, -3.27] if s < 0 else [3.43, 7.79, 12.15, 16.51]),
        ("0301" if s < 0 else "2009"),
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
    if s < 0:
        digits.append(disc(-10.32, 0, 0.59, 0, 0.68, 8))
    sc.feature(
        name,
        "Genesis date",
        frame,
        -0.13,
        0.68,
        [loop for d in digits for loop in sc.outlines(d)],
    )
    return [("steel", d.translate((0, 0, -0.13)).moved(at)) for d in digits]


def trim(s, name):
    """The runners start on the hidden track side, the first layer on the MK3S+."""
    data = []

    def strip(label, c, p, lo=0.48, hi=20):
        y0, y1 = sorted([lo * s, hi * s])
        data.append((c, project(p, y0, y1)))
        sc.feature(name, label, sc.plane([0, 0, 0], sc.X, sc.Z), -y1, y1 - y0, [p])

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
        sc.feature(name, label, "YZ", x0, x1 - x0, [p])

    plate = [
        (1.63, 12.01),
        (1.63, 10.92),
        (6.51, 6.04),
        (9.46, 6.04),
        (3.26, 12.24),
        (1.86, 12.24),
    ]
    ridge = [(3.09, 9.71), (2.59, 9.22), (5.19, 6.62), (5.67, 7.13)]
    for rear in [False, True]:
        label = "Rear" if rear else "Front"

        def flip(p):
            return [(104 - x if rear else x, z) for x, z in p]

        strip(label + " skirt", "armour", flip(plate))
        strip(label + " runner", "steel", flip(ridge))
        strip(
            label + " lip",
            "steel",
            flip(
                [
                    (1.79, 12.14),
                    (1.16, 12.04),
                    (1.16, 10.87),
                    (2.28, 10.07),
                    (2.41, 11.46),
                ]
            ),
        )
        strip(
            label + " stripe",
            "orange",
            flip([(1.38, 11.94), (0.91, 11.94), (0.91, 10.96), (1.38, 10.96)]),
            0.5,
            4.39,
        )
        for u in (7.23, 16.63):
            bolt = [
                (u + 0.71 * cos(j * pi / 3), 11.48 + 0.71 * sin(j * pi / 3))
                for j in range(6)
            ]
            end(
                label + " bolt " + str(u),
                "brass",
                bolt,
                *((102.66, 103.28) if rear else (0.72, 1.34)),
            )
    strip(
        "Bumper",
        "steel",
        [
            (100.68, 12),
            (102.24, 12),
            (102.61, 12.59),
            (102.61, 16.93),
            (102.1, 17.44),
            (100.68, 17.44),
        ],
    )
    strip(
        "Upper edge",
        "iron",
        [(102.42, 16.5), (103.07, 16.5), (103.07, 17.07), (102.42, 17.07)],
    )
    strip(
        "Lower edge",
        "iron",
        [(102.39, 12.53), (103.07, 12.53), (103.07, 13.14), (102.39, 13.14)],
    )
    end(
        "Lamp surround",
        "shadow",
        sc.octagon(9.72, 13.11, 9.73, 3.42, 0.42),
        102.4,
        102.93,
    )
    end("Tail light", "red", sc.octagon(12.91, 13.49, 5.94, 2.56, 0.45), 102.88, 103.17)
    end(
        "Side marker",
        "orange",
        sc.octagon(10.27, 13.49, 1.98, 2.56, 0.33),
        102.88,
        103.17,
    )
    for j in range(3):
        u = 1.23 + 2.57 * j
        end(
            "Reflector " + str(j),
            "orange",
            [(u, 13.41), (u + 1.21, 13.41), (u + 2.48, 16.19), (u + 1.28, 16.19)],
            102.49,
            102.97,
        )
    return data


def halves():
    tub = hull()[0][1]
    sc.param("Wall", 2)
    for s, label, y in [(-1, "Near", 102), (1, "Far", 143)]:
        part = "Hull-" + label
        half = tub.intersect(panel(0, min(0, 20 * s), 105, 20, 0, 43))
        assert abs(tub.Volume() / 2 - half.Volume()) < 1e-5
        begin = len(sc.steps)
        sc.shell()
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
            [("iron", half)] + trim(s, part) + stamp(s, part),
            shift(),
            shift(angle=-90 * s),
            (8, y),
        )
    sc.cmd("browser.visibility", folder="sketches", visible=False)
    sc.cmd("file.save", path=str(out / "Split-hull.sc"), cache=True)
    (CACHE / "split.json").write_text(json.dumps(dict(commands=sc.steps)))


def fixtures():
    original_roof = roof()
    data = original_roof[:5]
    for c, m in original_roof[11:]:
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
            ("glass", 7.86, 8.22, 1.96),
        ]:
            data.append(
                (
                    color,
                    disc(0, 0, r, start, end, 12)
                    .rotate((0, 0, 0), (0, 1, 0), 90)
                    .translate((0, s * 5.75, 5.97)),
                )
            )
    put("Crown", data, shift(z=43.65), shift(axis=(0, 1, 0), angle=90), (120, 56))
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


def build():
    halves()
    fixtures()
    sides()
    for k, xy in [("Prow", (120, 92)), ("Tray", (194, 8))]:
        a = tm.load(ROOT / "stl" / (k + ".stl"))
        if k == "Tray":
            a.apply_transform(tm.transformations.rotation_matrix(pi / 2, [0, 0, 1]))
        put_mesh(k, a, xy)
    solids["Prow"] = original[4]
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
    assert check.isValid() and len(check.Solids()) == 11
    (CACHE / "deck.json").write_text(json.dumps(renders))
    plate = CACHE / "tank.stl"
    tm.util.concatenate(bed).export(plate)
    loaded = tm.load(plate)
    assert loaded.body_count == 12 and loaded.is_volume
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
        ZipFile(ROOT / "Genesis-MK3S.3mf") as ref,
        ZipFile(temp) as source,
        ZipFile(out / "Cold-Wallet-II-MK3S.3mf", "w", ZIP_DEFLATED) as dest,
    ):
        for f in source.namelist():
            dest.writestr(f, source.read(f))
        f = "Metadata/Slic3r_PE.config"
        dest.writestr(
            f, ref.read(f).replace(b"; brim_width = 0\n", b"; brim_width = 3\n")
        )


if __name__ == "__main__":
    build()
