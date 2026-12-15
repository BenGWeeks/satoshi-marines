"""Write SolidCraft 0.61 native feature commands, with no STEP or mesh import."""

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
