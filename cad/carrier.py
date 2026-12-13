"""Cold Wallet Mk I • parametric solid model, dimensions in mm.
X runs front to rear, Z is up. Subassemblies are built in print coordinates.
"""

from pathlib import Path
from math import hypot, sin, cos, pi
import json
import cadquery as cq
import trimesh as tm
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "stl"
CACHE = ROOT / "cad" / "cache"
for folder in (OUT, CACHE):
    folder.mkdir(exist_ok=True)
assembly = cq.Assembly(name="Cold-Wallet")
render = []
parts = {}
plate = []


def polygon(xy, z, h):
    return (
        cq.Workplane("XY", origin=(0, 0, z)).polyline(xy).close().extrude(h - z).val()
    )


def octagon(x, y, w, d, c):
    return [
        (x + c, y),
        (x + w - c, y),
        (x + w, y + c),
        (x + w, y + d - c),
        (x + w - c, y + d),
        (x + c, y + d),
        (x, y + d - c),
        (x, y + c),
    ]


def panel(x, y, w, d, z, h, c=0):
    if c:
        return polygon(octagon(x, y, w, d, c), z, h)
    return cq.Solid.makeBox(w, d, h - z, (x, y, z))


def disc(x, y, r, z, h, n=0):
    if not n:
        return cq.Solid.makeCylinder(r, h - z, (x, y, z))
    return polygon(
        [(x + r * cos(i * 2 * pi / n), y + r * sin(i * 2 * pi / n)) for i in range(n)],
        z,
        h,
    )


def ring(x, y, r, t, z, h, n=0):
    return disc(x, y, r, z, h, n).cut(disc(x, y, r - t, z - 1, h + 1, n))


def combine(ls):
    return ls[0].fuse(*ls[1:]).clean() if len(ls) > 1 else ls[0]


def project(profile, y0, y1):
    return (
        polygon(profile, 0, y1 - y0)
        .rotate((0, 0, 0), (1, 0, 0), 90)
        .translate((0, y1, 0))
    )


def mesh(s):
    verts, faces = s.tessellate(0.025, 0.14)
    m = tm.Trimesh([v.toTuple() for v in verts], faces)
    m.update_faces(m.nondegenerate_faces(height=1e-6))
    m.remove_unreferenced_vertices()
    return m


def shift(x=0, y=0, z=0, axis=(1, 0, 0), angle=0):
    return cq.Location((x, y, z), axis, angle)


def deliver(name, layers, pose, bed, carrier=True):
    print("Building", name, len(layers), flush=True)
    pieces = [s for color, s in layers]
    obj = combine(pieces)
    assert obj.isValid() and len(obj.Solids()) == 1, (
        name,
        "invalid",
        len(obj.Solids()),
    )
    obj = obj.Solids()[0]
    m = mesh(obj)
    assert (
        m.is_volume
        and m.body_count == 1
        and abs(m.volume - obj.Volume()) < 0.002 * obj.Volume()
    ), (name, m, m.is_volume, m.volume, obj.Volume())
    assert abs(m.bounds[0, 2]) < 1e-4
    m.export(OUT / (name + ".stl"))
    p = m.copy()
    if len(bed) == 3:
        p.apply_transform(tm.transformations.rotation_matrix(pi / 2, [0, 0, 1]))
    p.apply_translation([*bed[:2], 0] - p.bounds[0])
    plate.append(p)
    print(name, "plate bounds", np.round(p.bounds, 2).tolist(), flush=True)
    if carrier:
        parts[name] = obj.moved(pose)
        assembly.add(obj, loc=pose, name=name)
    # The render uses the same constituent solids and final placement, before fusing for STL.
    for col in sorted(set(a for a, b in layers)):
        filename = name + "-" + col + ".stl"
        s = cq.Compound.makeCompound([b for a, b in layers if a == col])
        mesh(s.moved(pose)).export(CACHE / filename)
        render.append((name, col, filename))


def hull(*, rear_vents=True):
    # Glued to inside of tracks at y = +/-20. Front slope rises 22 mm at 45 degrees.
    tub = project(
        [(3, 12), (9, 6), (95, 6), (101, 12), (101, 32), (94, 39), (25, 39), (3, 17)],
        -20,
        20,
    )
    inner = project(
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
        ],
        -18,
        18,
    )
    # Open the back of the cavity to the roof to avoid an internal ledge.
    tub = tub.cut(inner)
    cuts = []
    for j in range(10):
        cuts.append(panel(2, -15.8 + 3.3 * j, 2.1, 1.9, 12.4, 16.1))
    if rear_vents:
        for j in range(8):
            cuts.append(panel(99.9, -15.1 + j * 4, 2.2, 2.2, 18, 28))
    tub = tub.cut(*cuts)
    return [("iron", tub)]


def track():
    data = []

    def add(col, s):
        data.append((col, s))

    # Clipped outline and edge grousers. All pads start at the bed.
    border = [
        (0, 12),
        (12, 0),
        (92, 0),
        (104, 12),
        (104, 30),
        (94, 40),
        (24, 40),
        (0, 16),
    ]
    base = [
        (0.8, 12.35),
        (12.35, 0.8),
        (91.65, 0.8),
        (103.2, 12.35),
        (103.2, 29.65),
        (93.65, 39.2),
        (24.35, 39.2),
        (0.8, 15.65),
    ]
    add("rubber", polygon(base, 0, 9.7))
    for a, b in zip(border, border[1:] + border[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = hypot(dx, dy)
        n = max(1, round(d / 5.25))

        def pt(t, r):
            return (a[0] + (t * dx - r * dy) / d, a[1] + (t * dy + r * dx) / d)

        for k in range(n):
            left, right = k * d / n + 0.38, (k + 1) * d / n - 0.38
            margin = min(0.68, (right - left) * 0.18)
            tread = [pt(left, 0), pt(right, 0), pt(right - margin, 2.95), pt(left + margin, 2.95)]
            add("steel", polygon(tread, 0, 11.7))
    # Raised road wheels with recessed dishes and six-sided hub fasteners
    for i in range(6):
        x, y = 18 + i * 13.55, 10.1
        add("iron", disc(x, y, 6.5, 9.5, 11.7))
        add("steel", ring(x, y, 6.1, 1.1, 11.55, 12.6))
        add("steel", disc(x, y, 3.7, 11.55, 12.4, 10))
        add("brass", disc(x, y, 2.05, 12.32, 13.2, 6))
    for x, y in ((8.1, 15.3), (95.8, 15.3)):
        add("iron", disc(x, y, 4.65, 9.5, 11.75, 12))
        add("steel", ring(x, y, 4.4, 1.1, 11.6, 12.35, 12))
        add("brass", disc(x, y, 2, 11.6, 12.7, 6))
    # The datum face for the orange vault door is 13.5 mm above the track back.
    add(
        "iron",
        polygon(
            [(10, 20), (26, 36), (92, 36), (100, 28), (100, 22), (94, 18), (15, 18)],
            9.45,
            13.5,
        ),
    )
    add(
        "armour",
        polygon(
            [
                (14, 20.2),
                (28.6, 34.8),
                (40, 34.8),
                (42, 32.8),
                (42, 21),
                (40, 19.2),
                (17, 19.2),
            ],
            13.35,
            14.65,
        ),
    )
    add("armour", panel(73, 19.2, 19.7, 15.5, 13.3, 14.65, 2))
    add("shadow", panel(75, 21.3, 15.7, 11.5, 14.55, 14.9, 1))
    for i in range(4):
        add("steel", panel(76, 22.2 + i * 2.6, 13.7, 1.5, 14.8, 15.85, 0.35))
    for x in (43.4, 70.2):
        for y in (20.2, 29.8):
            add("steel", panel(x, y, 2.1, 4.2, 13.35, 15.5, 0.45))
    for x, y in [
        (20, 20.8),
        (29.4, 33),
        (40, 32.6),
        (40, 21.6),
        (74.7, 32.7),
        (91, 21.2),
        (96, 24),
    ]:
        add("brass", disc(x, y, 0.77, 13.4, 15.3, 6))
    return data


def numerals(x, y, z):
    pieces = []
    for j in range(2):
        a = x + j * 5.4
        for i in (0, 1):
            q = [(0, 0), (1.35, 0), (4.8, 5.8), (3.45, 5.8)]
            pieces.append(
                polygon(
                    [(a + u, y + (5.8 - v if i else v)) for u, v in q], z - 0.1, z + 0.6
                )
            )
    pieces.append(panel(x + 10.9, y, 1.4, 5.8, z - 0.1, z + 0.6))
    return [("bone", combine(pieces))]


def door():
    layers = [("orange", panel(-11, -9, 22, 18, 0, 1.55, 2))]
    # Solid, tilted Bitcoin relief with two open counters.
    glyph = polygon(
        [
            (-4, 5.6),
            (1.8, 5.6),
            (3.7, 4.6),
            (4.05, 2.3),
            (3.2, 0.4),
            (4.35, -1),
            (4.35, -3.7),
            (2.7, -5.6),
            (-4, -5.6),
            (-4, -4),
            (-2.75, -4),
            (-2.75, 4),
            (-4, 4),
        ],
        1.45,
        2.45,
    )
    glyph = glyph.cut(
        panel(-0.85, 0.8, 3, 3.05, 1, 3, 0.53), panel(-0.85, -3.9, 3.35, 3.1, 1, 3, 0.6)
    )
    glyph = glyph.fuse(
        *[panel(x, y, 1.12, 1.9, 1.45, 2.45) for x in (-2.3, 0.07) for y in (-7.2, 5.3)]
    ).clean()
    layers.append(("bone", glyph.rotate((0, 0, 0), (0, 0, 1), -12)))
    for x in (-8.7, 8.7):
        for y in (-6.45, 6.45):
            layers.append(("brass", disc(x, y, 0.83, 1.4, 2.2, 6)))
    for x in (-9.6, 8.5):
        layers.append(("steel", panel(x, -3.9, 1.1, 7.8, 1.45, 2.05, 0.3)))
    return layers


def prow():
    layers = [
        ("armour", panel(-19.6, 0, 39.2, 29.5, 0, 1.6, 1.9)),
        ("orange", panel(-3.5, 0.25, 7, 29, 1.5, 2.0, 0.7)),
    ]
    for s in (-1, 1):
        x = 12 * s
        layers.append(("iron", panel(x - 6, 2, 12, 7, 1.48, 3.1, 1.25)))
        layers.append(("shadow", panel(x - 5, 3, 10, 5, 3, 3.45, 1)))
        for offset in (-2.2, 2.2):
            layers.append(("light", disc(x + offset, 5.5, 1.58, 3.38, 4.1, 8)))
        layers.append(("steel", panel(x - 6, 10.3, 12, 10, 1.48, 2.35, 1.45)))
        layers.append(("armour", panel(x - 5.15, 11.15, 10.3, 8.3, 2.2, 2.65, 1.1)))
        for dx in (-3.95, 3.95):
            layers.append(("brass", disc(x + dx, 12.5, 0.65, 2.5, 3.1, 6)))
        layers.append(("iron", panel(x - 6.5, 22, 13, 5, 1.48, 2.95, 0.85)))
        layers.append(("glass", panel(x - 5.5, 23, 11, 2.8, 2.85, 3.3, 0.5)))
    return layers


def roof():
    layers = [
        ("iron", panel(25, -20, 69, 40, 0, 2.2, 1.45)),
        ("armour", panel(26, -18.6, 41, 37.2, 2.1, 3.1, 2.5)),
        ("orange", panel(25.5, -3.5, 6.4, 7, 2.1, 3.6, 0.6)),
        ("steel", disc(47, 0, 14, 2.9, 4.3, 12)),
        ("rubber", disc(47, 0, 12.6, 4.1, 4.65)),
        ("armour", disc(47, 0, 11.85, 4.55, 6.65, 12)),
        ("steel", ring(47, 0, 11.15, 1.15, 6.5, 7.4, 12)),
        ("orange", panel(43, -8, 8, 16, 6.5, 7, 1.6)),
        ("steel", panel(45.5, -6, 3, 12, 6.95, 8, 0.5)),
    ]
    for y in (-7, 3):
        layers.append(("steel", panel(57.5, y, 5, 4, 3.0, 7.15, 0.75)))
    for s in (-1, 1):
        y = s * 9
        layers.append(("steel", panel(68.5, y - 7.8, 22.8, 15.6, 2.1, 3.2, 1.65)))
        layers.append(("shadow", panel(69.6, y - 6.6, 20.6, 13.2, 3.1, 3.45, 1)))
        for i in range(7):
            layers.append(
                ("iron", panel(70.5 + 2.78 * i, y - 5.65, 1.65, 11.3, 3.35, 4.9, 0.38))
            )
        for x in (30, 36, 57, 63):
            layers.append(("brass", disc(x, s * 15.6, 0.95, 2.9, 3.85, 6)))
    return layers


def tray():
    base = panel(0, 0, 126, 46, 0, 4, 5)
    for x in [21, 63, 105]:
        base = base.cut(disc(x, 23, 16.4, 1.6, 5))
    return [("iron", base)]


def build():
    # Plate positions are the minimum XY of the bed-aligned parts.
    body = [(c, s.translate((0, 0, -6))) for c, s in hull()]
    deliver("Hull", body, shift(z=6), (8, 8))
    side = track()
    near = shift(y=-20, angle=90)
    far = shift(x=104, axis=(0, 0, 1), angle=180) * near
    deliver("Port", side + numerals(26.8, 22.2, 14.65), near, (8, 55))
    mirrored = [(c, s.mirror("YZ", (52, 0, 0))) for c, s in side]
    deliver("Starboard", mirrored + numerals(64.9, 22.2, 14.65), far, (8, 102))
    deliver("Hatch", roof(), shift(z=39), (8, 149))
    front = shift(3.5, 0, 17.5, (0, 1, 0), -45) * shift(axis=(0, 0, 1), angle=-90)
    deliver("Prow", prow(), front, (120, 148))
    for i, side in enumerate(("Port", "Starboard")):
        mount = near if i == 0 else far
        deliver(
            "Badge-" + side,
            door(),
            mount * shift(57.85 if not i else 46.15, 27, 13.5),
            (84, 150 + 24 * i),
        )
    deliver("Tray", tray(), shift(y=-95), (120, 8, 90), False)
    (CACHE / "colors.json").write_text(json.dumps(render))
    for n, a in enumerate(plate):
        assert np.all(a.bounds[1, :2] < [245, 205]) and np.all(a.bounds[0, :2] > 4)
        for b in plate[:n]:
            assert (
                np.max(np.maximum(a.bounds[0] - b.bounds[1], b.bounds[0] - a.bounds[1]))
                > 3
            )
    tm.util.concatenate(plate).export(OUT / "Carrier-plate.stl")
    for n, (name, a) in enumerate(parts.items()):
        for label, b in list(parts.items())[:n]:
            box1, box2 = a.BoundingBox(), b.BoundingBox()
            if any(
                getattr(box1, k + "max") <= getattr(box2, k + "min") + 1e-6
                or getattr(box2, k + "max") <= getattr(box1, k + "min") + 1e-6
                for k in "xyz"
            ):
                continue
            v = a.intersect(b).Volume()
            assert v < 1e-5, (name, label, v)
    assembly.export(str(ROOT / "Cold-Wallet.step"))
    check = cq.importers.importStep(str(ROOT / "Cold-Wallet.step")).val()
    dims = check.BoundingBox()
    print("STEP", len(check.Solids()), dims.xlen, dims.ylen, dims.zlen, flush=True)
    assert len(check.Solids()) == 7 and check.isValid()
    assert np.allclose([dims.xlen, dims.ylen, dims.zlen], [104, 71.9, 47], atol=0.01)


if __name__ == "__main__":
    build()
