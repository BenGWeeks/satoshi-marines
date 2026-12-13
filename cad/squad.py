"""Three compact, single-piece figures. Build carrier.py first."""

import json
from base_names import DEPTH, contours
import cadquery as cq
from carrier import (
    ROOT,
    CACHE,
    octagon,
    project,
    disc,
    door,
    mesh,
    shift,
    render,
    panel,
)
from native import steps, cmd, feature, plane, outlines, X, Z


def make(name, variant):
    steps.clear()
    details = []
    zones = []
    zone = "Base"

    def add(col, obj):
        details.append((col, obj))
        zones.append(zone)

    def status(label, mode="join"):
        return dict(
            name=label,
            operation=mode,
            **({"body_name": name} if mode == "new" else {"targets": [name]}),
        )

    def band(label, col, *levels):
        # Bands join octagons along straight sides. Each adjacent pair is a ruled loft.
        wires = []
        last = None
        for i, (z, x, y, w, d, k) in enumerate(levels):
            pts = [
                (round(a, 5), round(b, 5))
                for a, b in octagon(x - w / 2, y - d / 2, w, d, k)
            ]
            wire = cq.Workplane("XY", origin=(0, 0, z)).polyline(pts).close().val()
            sk = f"{label} section {i + 1}"
            cmd("sketch.create", name=sk, plane="XY", offset=z)
            cmd("sketch.line", points=pts, closed=True)
            cmd("sketch.finish")
            if i:
                cmd(
                    "solid.loft",
                    sections=[{"sketch": last}, {"sketch": sk}],
                    **status(f"{label} {i}"),
                )
            last = sk
            wires.append(wire)
        add(col, cq.Solid.makeLoft(wires, ruled=True))

    def relief(label, col, p, y, thickness):
        add(col, project(p, y - thickness, y))
        feature(name, label, plane([0, 0, 0], X, Z), -y, thickness, [p])

    def block(label, col, x, y, width, depth, z, h, k):
        add(col, panel(x - width / 2, y - depth / 2, width, depth, z, h, k))
        feature(
            name,
            label,
            "XY",
            z,
            h - z,
            [octagon(x - width / 2, y - depth / 2, width, depth, k)],
        )

    def coin(label, col, x, y, r, z, top):
        add(col, disc(x, y, r, z, top))
        cmd(
            "solid.cylinder",
            base=[x, y, z],
            radius=r,
            axis="Z",
            height=top - z,
            **status(label, "new" if z == 0 else "join"),
        )

    coin("Round base", "rubber", 0, 0, 16, 0, 2.2)
    coin("Ground", "iron", 0, 0, 15.4, 2.1, 3)
    zone = "Cape"
    if variant == 1:
        band(
            "Mantle",
            "orange",
            (2.85, 0, 6.6, 20, 6, 2.6),
            (11, 0, 7, 18, 4, 1.75),
            (24, 0, 5, 14, 4, 1.55),
            (32, 0, 4.1, 13, 4.1, 1.48),
        )
    for s, side in ((-1, "Left"), (1, "Right")):
        zone = "Legs"
        y = s * [-1.3, 2.2, -2][variant]
        x = s * [5.5, 6.4, 6.2][variant]
        step = 1.65 if variant == 1 and s == -1 else 0
        if step:
            block("Step", "steel", x, y, 10, 12, 2.86, 4.7, 2.1)
        block(
            side + " sole",
            "rubber",
            x,
            y - 0.65,
            8.4,
            10.2,
            2.9 + step,
            4.32 + step,
            1.65,
        )
        band(
            side + " boot",
            "armour",
            (4.25 + step, x, y - 0.65, 8.28, 10.1, 1.65),
            (5.9 + step, x, y - 0.5, 8, 9.5, 1.75),
            (7.28 + step, x, y + 0.4, 6.5, 6.2, 1.7),
        )
        band(
            side + " greave",
            "iron",
            (6.7 + step, x, y + 0.55, 6.4, 6.45, 1.65),
            (9.2 + step, x, y + 0.48, 7.85, 7.44, 1.73),
            (13.75 + step, x * 0.92, y, 6.22, 6.22, 1.7),
        )
        band(
            side + " shin",
            "armour",
            (7.2 + step, x, y - 1.85, 4.22, 2, 0.87),
            (9.5 + step, x, y - 2.70, 5.93, 2.7, 1.01),
            (13 + step, x * 0.94, y - 2.7, 5.4, 2.4, 0.95),
        )
        band(
            side + " thigh",
            "steel",
            (12.3 + step, x * 0.95, y, 5.4, 5.35, 1.75),
            (15.3 + step, x * 0.86, y * 0.77, 6.89, 6.75, 1.8),
            (20.35, s * 3.92, y * 0.27, 6.87, 7.56, 1.86),
        )
        band(
            side + " knee",
            "orange" if s == 1 else "armour",
            (12 + step, x * 0.94, y - 2.65, 4.5, 2.4, 0.8),
            (14.12 + step, x * 0.92, y - 3.08, 6.86, 3.3, 1.19),
            (16.3 + step, x * 0.9, y - 2.35, 5.42, 2.69, 0.8),
        )
    zone = "Body"
    band(
        "Pelvis",
        "rubber",
        (17.4, 0, 0, 11.8, 6.4, 2.1),
        (20.5, 0, 0, 14.8, 9.1, 2.5),
        (25, 0, 0, 13.8, 9.1, 2.45),
    )
    block("Belt", "steel", 0, 0, 16, 10.2, 20.15, 22.36, 2.6)
    block("Buckle", "brass", 0, -4.91, 4.5, 1.4, 20.39, 22.31, 0.36)
    band(
        "Breastplate",
        "armour",
        (22, 0, 0, 13.4, 9.8, 2),
        (27.5, 0, 0, 18, 12.4, 3),
        (31.6, 0, 0.1, 17, 11.8, 3),
        (33, 0, 0.2, 13, 9.6, 3.15),
    )
    zone = "Pack"
    band(
        "Pack",
        "iron",
        (21, 0, 3.8, 10, 2, 0.67),
        (25, 0, 5.7, 13.4, 6.4, 1.33),
        (34.4, 0, 5.7, 13.4, 6.4, 1.33),
    )
    for s, side in ((-1, "Left"), (1, "Right")):
        zone = "Pack"
        block(side + " cooling stack", "steel", s * 5, 6.1, 4.55, 5.36, 26, 36.55, 0.87)
        block(
            side + " exhaust recess", "shadow", s * 5, 6.1, 2.65, 3.5, 36.44, 36.8, 0.43
        )
        zone = side
        band(
            side + " elbow",
            "iron",
            (20.6, 6.28 * s, 0, 3.25, 4, 1.15),
            (25.55, 9.82 * s, -0.4, 6.34, 6.6, 1.75),
            (31, s * 9.68, 0.3, 5.8, 6.32, 1.6),
        )
        band(
            side + " pauldron rim",
            "steel",
            (25, 9.64 * s, -0.4, 5.8, 5.6, 1.7),
            (27.95, 10.72 * s, -0.45, 9.6, 10.8, 2.05),
            (28.9, 10.72 * s, -0.45, 9.6, 10.8, 2.05),
        )
        band(
            side + " pauldron",
            "orange",
            (28.73, 10.7 * s, -0.45, 9.2, 10.4, 1.72),
            (33.2, 10.7 * s, -0.45, 9.2, 10.4, 1.72),
            (35.4, 10.32 * s, -0.24, 6.33, 7.46, 2.08),
            (35.95, 10 * s, 0, 4.3, 5, 1.9),
        )
        # Broad glyph on the forward-facing flat of each shoulder.
        glyph = door()[1][1].translate((0, 0, -1.45)).scale(0.406)
        glyph = glyph.rotate((0, 0, 0), (1, 0, 0), 90).translate(
            (s * 10.7, -5.6, 31.45)
        )
        # Preserve the small straight strokes on a stock nozzle.
        add("bone", glyph)
        feature(
            name,
            side + " Bitcoin",
            plane([s * 10.7, -5.6, 31.45], X, Z),
            0,
            0.406,
            list(outlines(door()[1][1].scale(0.406))),
        )
    zone = "Head"
    coin("Collar", "steel", 0, 0, 5.25, 31.5, 33.75)
    block("Neck", "rubber", 0, -0.3, 8.3, 8.85, 32.9, 34.4, 2.46)
    cap = ["armour", "bone", "orange"][variant]
    band(
        "Helm",
        cap,
        (33.55, 0, -0.42, 6.86, 7.62, 1.8),
        (35, 0, -0.91, 8.61, 8.98, 2.3),
        (38.45, 0, -0.84, 8.67, 8.94, 2.5),
        (40.28, 0, -0.57, 6.56, 6.87, 2.12),
        (41, 0, -0.48, 3.75, 4.44, 1.35),
    )
    relief(
        "Visor",
        "shadow",
        [
            (-3.14, 38.25),
            (0, 37.53),
            (3.14, 38.25),
            (2.86, 36.65),
            (0, 36.09),
            (-2.86, 36.65),
        ],
        -4.02,
        1.69,
    )
    for s, side in ((-1, "Left"), (1, "Right")):
        relief(
            side + " lens",
            "glass",
            [(s * 0.42, 36.69), (s * 2.68, 37.17), (s * 2.81, 37.8), (s * 0.42, 37.21)],
            -5.58,
            0.38,
        )
    band(
        "Faceplate",
        "iron",
        (33.7, 0, -4, 3.44, 2.3, 0.66),
        (35.08, 0, -5, 4.4, 2.7, 0.78),
        (36.48, 0, -5.02, 2.14, 2.3, 0.59),
    )
    for i in [-1, 0, 1]:
        block(
            "Mask " + str(i), "steel", i * 0.84, -6.06, 0.48, 0.87, 34.64, 35.81, 0.13
        )
    # Integral chest relief in the sculpt. No separate accessories.
    zone = "Arms"
    band(
        "Gauntlets",
        "iron",
        (21.8, 0, -2.6, 12, 4, 1.46),
        (25, 0, -5, 17.89, 5, 1.87),
        (27.7, 0, -5.44, 17.27, 4.72, 1.48),
    )
    dx = [-1.15, 0, 1.15][variant]
    band(
        "Chest relief",
        "steel",
        (24.1, dx, -5.9, 13.8, 2.35, 0.76),
        (26.65, dx, -7.18, 17.4, 4.55, 1.06),
        (29.25, dx, -7.18, 17.4, 4.55, 1.06),
        (30.36, dx, -7.02, 14.6, 3.55, 0.88),
    )
    block("Marking", "orange", dx - 1, -7.38, 2.6, 4.74, 26.52, 30.44, 0.53)
    block("Inset", "shadow", dx + 3.61, -9.23, 4.51, 0.92, 27.18, 29.14, 0.28)
    block("Status", "glass", dx + 3.61, -9.63, 2.77, 0.59, 27.84, 28.49, 0.2)
    for s, side in ((-1, "Left"), (1, "Right")):
        band(
            side + " fist",
            "armour",
            (22.7, s * 6.28, -3.07, 3.6, 3.8, 1.4),
            (26.24, s * 5.84, -6.20, 5.63, 4.26, 1.13),
            (27.31, s * 5.74, -6.22, 5.79, 4.56, 1.23),
        )
    # Finishing relief on the armour, with broad strokes for the 0.4 mm nozzle.
    # Close microscopic air pockets at the overlap of the faceted gauntlets.
    for i in ([-1], [-1, 1], [1])[variant]:
        cmd(
            "solid.box",
            corner=[i * 7.266 - 0.06, -4.95, 27.635],
            length=0.12,
            width=0.12,
            height=0.18,
            **status("Joint " + str(i)),
        )
    if variant == 2:
        cmd(
            "solid.box",
            corner=[9.27, -5.689, 29.38],
            length=0.071,
            width=0.085,
            height=0.09,
            **status("Shoulder seam"),
        )
    for s, side in ((-1, "Left"), (1, "Right")):
        zone = "Arms"
        xx = s * 6.25
        band(
            side + " glove",
            "armour",
            (23.65, xx, -5.01, 3.65, 2.05, 0.65),
            (27.35, xx, -8.03, 4.38, 4.57, 0.85),
            (28.05, xx, -8.13, 3.8, 4.17, 0.71),
        )
        for j in [-1, 0, 1]:
            block(
                side + " knuckle " + str(j),
                "steel",
                xx + j * 1.14,
                -9.89,
                0.92,
                1.58,
                26.92,
                28.60,
                0.20,
            )
        zone = "Legs"
        x = s * [5.5, 6.4, 6.2][variant]
        y = s * [-1.3, 2.2, -2][variant]
        step = 1.65 if variant == 1 and s == -1 else 0
        block(
            side + " toe band",
            "steel",
            x,
            y - 5.09,
            4.98,
            1.61,
            4.69 + step,
            5.66 + step,
            0.38,
        )
        block(
            side + " shin trim",
            "brass",
            x * 0.972,
            y - 3.62,
            4.6,
            1.41,
            10.26 + step,
            11.18 + step,
            0.33,
        )
        zone = side
        block(
            side + " rim trim", "brass", s * 10.7, -5.49, 6.11, 1.38, 28.09, 28.87, 0.37
        )
    zone = "Body"
    block("Clasp", "orange", 0, -5.61, 2.2, 0.85, 20.7, 22.03, 0.22)
    if variant == 1:
        zone = "Head"
        block("Crest", "orange", 0, -0.54, 1.47, 4.8, 40.44, 41.28, 0.33)
    if variant == 2:
        zone = "Pack"
        block("Relay pack", "brass", 5.04, 6.1, 2.29, 2.43, 36.52, 39.48, 0.35)
    feature(
        name,
        "Underside name",
        "XY",
        -0.1,
        DEPTH + 0.1,
        [loop for letter in contours(name) for loop in letter],
        "cut",
    )
    cmd("browser.visibility", folder="sketches", visible=False)
    cmd(
        "view.set_home",
        camera=dict(
            target=[0, 0, 21], yaw=-0.32, pitch=0.27, distance=72, fov=0.79, up="z"
        ),
    )
    cmd("file.save", path=str(ROOT / (name + ".sc")), cache=True)
    (CACHE / (name + ".json")).write_text(json.dumps({"commands": steps}))
    return details, zones


if __name__ == "__main__":
    for i, name in enumerate(["Vault", "Hal", "Relay"]):
        details, zones = make(name, i)
        for col in sorted(set(c for c, s in details)):
            filename = "Marine-" + name + "-" + col + ".stl"
            art = cq.Compound.makeCompound([s for c, s in details if c == col])
            mesh(art.moved(shift((i - 1) * 40, 0, 0))).export(CACHE / filename)
            render.append(("Marine-" + name, col, filename))
        if i == 1:
            separate = []
            for zone in sorted(set(zones)):
                group = [p for p, z in zip(details, zones) if z == zone]
                for col in sorted(set(c for c, s in group)):
                    filename = "cutaway-" + zone + "-" + col + ".stl"
                    mesh(
                        cq.Compound.makeCompound([s for c, s in group if c == col])
                    ).export(CACHE / filename)
                    separate.append((zone, col, filename))
            (CACHE / "cutaway.json").write_text(json.dumps(separate))
    (CACHE / "marines.json").write_text(json.dumps(render))
