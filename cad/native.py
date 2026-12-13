"""Write SolidCraft 0.61 native feature commands, with no STEP or mesh import."""

import json
import sys
from pathlib import Path
from math import sqrt
from carrier import track, numerals, door, roof, prow, octagon

steps = []


def cmd(command, **args):
    steps.append(dict(command=command, params=args))


def param(name, value):
    cmd("parameters.add", name=name, expression=f"{value} mm")


def plane(origin, x, y):
    return dict(origin=origin, x_dir=x, y_dir=y)


X, Y, Z, NX, NY = [1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0]


def feature(body, label, frame, start, depth, loops, mode="join"):
    name = body + " " + label
    cmd("sketch.create", name=name + " outline", plane=frame, offset=start)
    for loop in loops:
        if isinstance(loop, dict):
            cmd("sketch.circle.center", **loop)
        else:
            cmd("sketch.line", points=loop, closed=True)
    cmd("sketch.finish")
    target = {"body_name": body} if mode == "new" else {"targets": [body]}
    cmd("solid.extrude", name=name, distance=depth, operation=mode, **target)


def outlines(shape):
    bb = shape.BoundingBox()
    faces = [
        f
        for f in shape.Faces()
        if f.BoundingBox().zlen < 1e-5 and abs(f.Center().z - bb.zmin) < 1e-5
    ]
    assert faces
    for w in [wire for face in faces for wire in face.Wires()]:
        edges = w.Edges()
        if len(edges) == 1:
            center = edges[0].arcCenter()
            yield dict(
                center=[round(center.x, 7), round(center.y, 7)],
                radius=round(edges[0].radius(), 7),
            )
        else:
            assert all(e.geomType() == "LINE" for e in edges)
            yield [
                [round(v.Center().x, 7), round(v.Center().y, 7)] for v in w.Vertices()
            ]


def layers(body, data, frame):
    def key(item):
        color, solid = item
        limits = solid.BoundingBox()
        return color, round(limits.zmin, 7), round(limits.zmax, 7)

    # Group matching relief heights to keep the timeline compact.
    groups = {}
    for item in data:
        groups.setdefault(key(item), []).extend(outlines(item[1]))
    for i, ((col, z, h), loops) in enumerate(groups.items()):
        depth = round(h - z, 7)
        tag = col.title()
        if body in ("Port", "Starboard"):
            if i == 1:
                tag = "Tread shoes"
            if z == 9.5 and h == 11.7:
                tag = "Road wheels"
            if col == "bone":
                tag = "XXI"
        if body.startswith("Badge") and col == "bone":
            depth = "EmblemRise + 0.1 mm"
            tag = "Bitcoin"
        if body == "Hatch" and col == "orange" and z == 6.5:
            tag = "Hatch tab"
        feature(
            body,
            f"{i + 1:02d} {tag}",
            frame,
            z,
            depth,
            loops,
            "new" if i == 0 else "join",
        )


def shell(*, rear_vents=True):
    frame = plane([0, 0, 0], X, Z)
    feature(
        "Hull",
        "Floor and slope",
        frame,
        -20,
        40,
        [[(3, 12), (9, 6), (95, 6), (101, 12), (101, 32), (94, 39), (25, 39), (3, 17)]],
        "new",
    )
    feature(
        "Hull",
        "Open well",
        frame,
        "Wall - 20 mm",
        "40 mm - 2*Wall",
        [
            [
                (5, 13),
                (10, 8),
                (94, 8),
                (99, 13),
                (99, 31),
                (92, 38),
                (92, 43),
                (28, 43),
                (28, 38),
                (5, 15),
            ]
        ],
        "cut",
    )
    for label, start, count, y, dy, w, z, h in [
        ("Intake", 2, 10, -15.8, 3.3, 1.9, 12.4, 16.1),
        ("Rear vents", 99.9, 8, -15.1, 4, 2.2, 18, 28),
    ]:
        if label == "Rear vents" and not rear_vents:
            continue
        loops = []
        for j in range(count):
            a = round(y + j * dy, 4)
            loops.append([(a, z), (a + w, z), (a + w, h), (a, h)])
        feature("Hull", label, "YZ", start, 2.1, loops, "cut")


def build():
    param("Wall", 2)
    param("EmblemRise", 0.9)
    shell()
    side = track()
    layers("Port", side + numerals(26.8, 22.2, 14.65), plane([0, -20, 0], X, Z))
    layers(
        "Starboard",
        [(col, s.mirror("YZ", (52, 0, 0))) for col, s in side]
        + numerals(64.9, 22.2, 14.65),
        plane([104, 20, 0], NX, Z),
    )
    layers("Hatch", roof(), plane([0, 0, 39], X, Y))
    layers("Prow", prow(), plane([3.5, 0, 17.5], NY, [sqrt(0.5), 0, sqrt(0.5)]))
    layers("Badge-Port", door(), plane([57.85, -33.5, 27], X, Z))
    layers("Badge-Starboard", door(), plane([57.85, 33.5, 27], NX, Z))
    for body, hexcode in [
        ("Hull", "#353843"),
        ("Port", "#505462"),
        ("Starboard", "#505462"),
        ("Hatch", "#444958"),
        ("Prow", "#444958"),
        ("Badge-Port", "#F87513"),
        ("Badge-Starboard", "#F87513"),
    ]:
        cmd("appearance.assign", bodies=[body], color=hexcode)


def holder():
    param("BaseDiameter", 32)
    param("RadialPlay", 0.4)
    param("Floor", 1.6)
    feature("Tray", "Chamfered base", "XY", 0, 4, [octagon(0, 0, 126, 46, 5)], "new")
    feature(
        "Tray",
        "Three seats",
        "XY",
        "Floor",
        "5 mm - Floor",
        [
            dict(center=[x, 23], radius="BaseDiameter/2 + RadialPlay")
            for x in (21, 63, 105)
        ],
        "cut",
    )
    cmd("appearance.assign", bodies=["Tray"], color="#31343C")


if __name__ == "__main__":
    tray = "--tray" in sys.argv
    holder() if tray else build()
    cmd("browser.visibility", folder="sketches", visible=False)
    for label, angle in [("Front quarter", -0.66), ("Opposite", 2.48)]:
        camera = dict(
            target=[63, 23, 1] if tray else [52, 0, 22],
            yaw=angle,
            pitch=0.99 if tray else 0.42,
            distance=185,
            fov=0.79,
            up="z",
        )
        cmd("view.save", name=label, camera=camera)
        if label == "Front quarter":
            cmd("view.set_home", camera=camera)
    cmd("file.save", path=str(Path(sys.argv[1]).resolve()), cache=True)
    print(json.dumps(dict(commands=steps)))
