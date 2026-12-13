"""Operation Genesis II. Multipart display miniatures in millimetres, +Z up, -Y front."""

from banner import POLE_XY, POLE_FLOOR, POLE_RADIUS, SOCKET_RADIUS, POLE_LENGTH
from base_names import DEPTH, NAMES, contours
import itertools
import sys
from pathlib import Path
from math import sin, cos, pi, radians
import manifold3d as md
from manifold3d import Manifold as M
import numpy as np
import trimesh as tm

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cad" / "cache" / "mk2"
OUT = ROOT / "resin"
PAINT = {}
V = np.asarray
D = (0, 0, 1)
F = (0, -1, 0)
X = (1, 0, 0)
SIDE = 7.35
BACK = 5.15
NECK = 33.35
SLACK = 0.18


def pole_path(start, stop, radius=SOCKET_RADIUS):
    return pin((*POLE_XY, start), (*POLE_XY, stop), radius, n=48)


def join(items):
    return M.batch_boolean(list(items), md.OpType.Add)


def unit(v):
    return V(v) / np.linalg.norm(v)


def place(shape, p, z=D, front=F):
    z = unit(z)
    x = unit(np.cross(z, front))
    return shape.transform(np.column_stack([x, np.cross(z, x), z, p]))


def col(c, m):
    m = m.as_original()
    assert m.volume() > 0, (c, m.status(), m.bounding_box())
    PAINT[m.original_id()] = c
    return m


def ball(p, r, n=24):
    return M.sphere(1, n).scale((r,) * 3 if np.isscalar(r) else r).translate(p)


def block(p, size, b=0.15):
    if b:
        b = min(min(size) * 0.49, b)
        return M.cube(V(size) - 2 * b, True).minkowski_sum(M.sphere(b, 12)).translate(p)
    return M.cube(size, True).translate(p)


def pin(a, b, r, R=None, n=32):
    d = V(b) - a
    return place(
        M.cylinder(np.linalg.norm(d), r, r if R is None else R, n),
        a,
        d,
        X if abs(unit(d)[1]) > 0.95 else F,
    )


def line(points, r):
    return join(
        [pin(a, b, r, n=12) for a, b in zip(points, points[1:])]
        + [ball(a, r, 12) for a in points]
    )


def section(pts):
    p = V(pts)
    if (p[:, 0] @ np.roll(p[:, 1], -1)) < (p[:, 1] @ np.roll(p[:, 0], -1)):
        p = p[::-1]
    return md.CrossSection(p.copy())


def plate(p, pts, t):
    return M.extrude(section(pts), t).rotate((90, 0, 0)).translate(p)


def turn(profiles, sy=1, n=48):
    return M.revolve(
        section(
            [(0, profiles[0][0])]
            + [(r, z) for z, r in profiles]
            + [(0, profiles[-1][0])]
        ),
        n,
    ).scale((1, sy, 1))


def stud(p, r=0.24):
    return col("brass", ball(p, r, 12))


def emblem(size):
    g = plate(
        (0, 0.65, 0),
        [
            (-4, 5.55),
            (1.5, 5.55),
            (3.1, 5),
            (3.97, 3.7),
            (3.97, 1.8),
            (2.94, 0.34),
            (4.32, -1.0),
            (4.32, -3.55),
            (3.1, -5),
            (1.4, -5.55),
            (-4, -5.55),
            (-4, -4),
            (-2.75, -4),
            (-2.75, 4),
            (-4, 4),
        ],
        1.5,
    )
    for i in [-1, 1]:
        g -= block((0.52, 0, 2.31 * i), (3.12 if i == 1 else 3.48, 4, 2.95), 0.61)
        for x in [-1.77, 0.49]:
            g += block((x, -0.1, 6.15 * i), (1.19, 1.5, 2.18), 0)
    return g.scale((size / 14.48, 1, size / 14.48)).rotate((0, 11, 0))


def numerals(p, h):
    d = 0.09 * h
    marks = [line([(h * 0.91, -0.3, -h * 0.5), (h * 0.91, -0.3, h * 0.5)], d)]
    for x in [-0.69, 0.18]:
        for sign in [-1, 1]:
            marks.append(
                line(
                    [
                        ((x - sign * 0.29) * h, -0.3, -h * 0.5),
                        ((x + sign * 0.29) * h, -0.3, h * 0.5),
                    ],
                    d,
                )
            )
    return (
        join(marks).warp(lambda v: (v[0], v[1] + 0.105 * v[0] ** 2, v[2])).translate(p)
    )


def terrain(i):
    m = tm.load(CACHE / "base.stl")
    base = M(md.Mesh64(m.vertices.copy(), m.faces.astype("uint64")))
    for outer, *holes in contours(NAMES[i]):
        glyph = section(outer)
        for hole in holes:
            glyph -= section(hole)
        base -= M.extrude(glyph, DEPTH + 0.1).translate((0, 0, -0.1))
    pieces = [
        col("rubber", base),
        col("dust", pin((0, 0, 2.7), (0, 0, 3.14), 15.02, n=100)),
    ]
    rng = np.random.default_rng(217 + i)
    for j in range(174):
        a = rng.uniform(0, 2 * pi)
        r = 14.1 * rng.uniform() ** 0.5
        size = rng.uniform(0.23, 0.85) if j > 12 else rng.uniform(0.85, 1.51)
        if size > 0.85:
            r *= 0.92
        cloud = rng.normal(size=(15, 3))
        cloud = cloud / np.linalg.norm(cloud, axis=1)[:, None]
        rock = (
            M.hull_points(cloud * [size * 1.4, size, size * 0.78])
            .rotate((0, 0, j * 101))
            .translate((cos(a) * r, sin(a) * r, 3.08))
        )
        pieces.append(col(["ash", "dust", "earth"][j % 3], rock))
    if i == 1:
        for j in range(3):
            pieces.append(
                col(
                    "ash" if j != 1 else "dust",
                    block(
                        (6.45, -2, 3.96 + j * 1.04),
                        (11.6 - j, 10 - j * 0.48, 1.94),
                        0.34,
                    ).rotate((0, 0, j * 8 - 10)),
                )
            )
        pieces.append(col("iron", pole_path(2.52, 4.55, 1.97)))
        pieces.append(col("brass", pole_path(4.38, 4.95, 1.73)))
    return pieces


def leg(s, i):
    lift = 3.67 if (i == 1 and s == 1) else 0
    x = s * [6.78, 7.19, 6.45][i]
    y = s * [1.6, -2.55, 2.31][i]
    yaw = [13, 18, 17][i] * s
    foot = V((x, y, 3.0 + lift))
    knee = V((x * 0.845, y - 1.26 - (lift * 0.32), 13.5 + lift * 0.8))
    hip = V((s * 3.4, 0, 20.2))
    ankle = foot + V((0, 0.2, 2.1))
    out = []

    def shoe(c, m):
        out.append(col(c, m.rotate((0, 0, yaw)).translate(foot)))

    shoe("rubber", block((0, -0.81, 0.53), (6.55, 9.13, 1.3), 0.53))
    shoe("armour", block((0, -1.1, 1.44), (6.53, 8.57, 2.63), 1.02))
    shoe("iron", ball((0, -2.58, 1.34), (3.31, 3.02, 1.65)))
    for k in range(-2, 3):
        shoe("steel", block((k * 1.15, -5.18, 0.69), (0.87, 0.62, 0.75), 0.08))
    for z in [2.23, 2.7, 3.17]:
        shoe("steel", block((0, -3.9 + 0.64 * (z - 2.23), z), (4.84, 0.63, 0.57), 0.21))
    shin = knee - ankle
    h = np.linalg.norm(shin)
    f = (sin(radians(yaw)), -cos(radians(yaw)), 0)

    def lower(c, m):
        out.append(col(c, place(m, ankle, shin, f)))

    lower("iron", turn([(-0.85, 2.68), (0.2, 3.4), (h, 2.78)]))
    lower(
        "armour",
        turn(
            [
                (0.19, 3.54),
                (0.52, 3.98),
                (1.48, 3.95),
                (h - 2, 3.18),
                (h - 0.9, 3.12),
                (h - 0.56, 2.85),
            ],
            1.04,
        ),
    )
    lower("steel", turn([(0.19, 3.6), (0.42, 4.07), (0.88, 4.08), (1.01, 3.96)], 1.04))
    lower("brass", turn([(h - 1.24, 3.26), (h - 0.91, 3.23)], 1.04))
    for k in [-1, 1]:
        lower("steel", pin((k * 3.55, 0, 2.18), (k * 4.07, 0, 2.18), 0.84, n=20))
        lower("brass", pin((k * 3.8, 0, 2.18), (k * 4.2, 0, 2.18), 0.46, n=8))
    circuit = [
        (-1.22, -3.87, 1.1),
        (-1.22, -3.69, 2.37),
        (0.27, -3.72, 3.82),
        (0.27, -3.46, 5.66),
    ]
    lower("orange", line(circuit, 0.165) + ball(circuit[-1], 0.33))
    lower("iron", ball((0, 0, h), 2.91))
    for j in range(3):
        lower(
            "steel", pin((0, 0, h - 0.4 + 0.48 * j), (0, 0, h - 0.12 + 0.48 * j), 2.88)
        )
    lower("iron", ball((0, -2.4, h + 0.16), (3.37, 2.19, 3.23)))
    lower(
        "armour" if s < 0 or i == 1 else "orange",
        ball((0, -2.72, h + 0.19), (3.18, 2.13, 2.9)),
    )
    lower("steel", block((0, -3.53, h + 2.12), (4.68, 1.32, 0.59), 0.24))
    if s < 0:
        lower("bone", numerals((0, -4.49, h + 0.05), 1.56))
    for k in [-1, 1]:
        lower("brass", ball((k * 2.33, -4.05, h + 0.26), 0.25))
    d = hip - knee
    length = np.linalg.norm(d)
    out.extend(
        [col("rubber", pin(knee, hip, 2.33, 2.75)), col("iron", ball(hip, 3.12))]
    )

    def upper(c, m):
        out.append(col(c, place(m, knee, d, f)))

    upper(
        "armour",
        turn(
            [(1.53, 2.67), (1.87, 3.14), (length - 1.46, 3.54), (length - 0.63, 3.12)]
        ),
    )
    upper("steel", turn([(1.87, 3.19), (2.42, 3.32)]))
    upper("iron", block((s * 2.25, -1.92, length * 0.61), (2.07, 1.74, 3.68), 0.31))
    upper("brass", block((s * 2.53, -2.74, length * 0.58), (0.77, 0.43, 1.14)))
    return out


def torso(i):
    t = []

    def add(c, m):
        t.append(col(c, m))

    add("iron", ball((0, 0, 20.42), (6.21, 4.5, 3.81)))
    add("rubber", turn([(20, 5.05), (26, 5.0)], 0.85))
    for j in range(4):
        add(
            "steel" if j == 0 else "iron",
            turn([(21.1 + j * 0.93, 5.67), (21.8 + j * 0.93, 5.82)], 0.86),
        )
    add("iron", turn([(20.1, 6.7), (22.66, 6.72)], 0.83))
    for a in range(0, 360, 22):
        add(
            "steel",
            block((0, -5.54, 21.36), (1.83, 0.53, 2.29))
            .rotate((0, 0, a))
            .scale((1.17, 1, 1)),
        )
    add("brass", block((0, -5.69, 21.37), (3.95, 0.87, 3.2), 0.28))
    add("iron", block((0, -6.08, 21.37), (3.15, 0.58, 2.65), 0.25))
    add("brass", emblem(2.47).translate((0, -6.0, 21.37)))
    for s in [-1, 1]:
        for j in range(2):
            a = s * (39 + 25 * j)

            def pouch(p, sz):
                return block(p, sz, 0.19).rotate((0, 0, a)).scale((1.09, 1, 1))

            add("leather", pouch((0, -5.73, 20.62), (2.65, 1.98, 3.69)))
            add("iron", pouch((0, -6.59, 21.39), (2.67, 0.61, 1.71)))
            add("brass", pouch((0, -6.91, 21.11), (0.65, 0.32, 0.72)))
    if i:
        bib = [
            (-1.83, 20.66),
            (1.85, 20.66),
            (2.08, 14.05),
            (0.27, 12.61),
            (-1.8, 13.51),
        ]
        add("leather", plate((0, -3.71, 0), bib, 1.29))
        add("armour", plate((0, -4.93, 0), bib, 0.37))
        for s in [-1, 1]:
            p = [
                (s * 0.71, -5.31, 20.01),
                (s * 0.71, -5.31, 17.61),
                (s * 1.31, -5.31, 17.01),
                (s * 1.31, -5.31, 14.41),
            ]
            add("orange", line(p, 0.16) + ball(p[-1], 0.29))
    add(
        "armour",
        turn(
            [
                (23.76, 5.54),
                (24.31, 6.52),
                (26.07, 7.48),
                (28.65, 8.46),
                (30.41, 8.16),
                (32.82, 5.9),
            ],
            0.763,
        ),
    )
    add("steel", turn([(23.61, 5.65), (24.19, 6.57), (24.54, 6.71)], 0.79))
    add("iron", turn([(30.93, 5.52), (32.68, 5.76), (33.18, 5.46)], 0.95))
    # Raised gorget around the flat neck seat.
    for c, z, top, r in [("armour", 32.02, 34.15, 6.07), ("brass", 33.68, 34.23, 6.17)]:
        rim = turn([(z, r - 0.19), (z + 0.24, r), (top, r)], 0.995) - pin(
            (0, 0, 31), (0, 0, 35), 5.49, n=48
        )
        add(c, rim.rotate((5, 0, 0)).translate((0, 2.42, 0.05)))
    for k in range(-2, 3):
        a = radians(k * 21)
        add("brass", ball((5.98 * sin(a), -0.49 - 5.91 * cos(a), 32.61), 0.23))

    add("rubber", pin((0, -0.52, 32), (0, -0.52, NECK), 3.9))
    # Raised circuit traces on the convex cuirass.
    for s in [-1, 1]:
        for k in range(3):
            a = 1.1 + k * 1.15
            p = [
                (s * a, -6.41 + 0.047 * a * a, 29.73 - k * 0.95),
                (s * (a + 0.91), -6.44 + 0.047 * (a + 0.91) ** 2, 30.58 - k * 0.95),
                (s * (a + 1.88), -6.4 + 0.047 * (a + 1.88) ** 2, 30.58 - k * 0.95),
            ]
            add("brass", line(p, 0.21) + ball(p[-1], 0.32))
        add("iron", pin((s * 5, 0, 29.53), (s * SIDE, 0, 29.53), 3.1))
    add(
        "brass",
        plate(
            (0, -5.83, 28.72),
            [
                (0, 2),
                (1.71, 0.94),
                (1.68, -0.85),
                (0, -2.05),
                (-1.68, -0.85),
                (-1.71, 0.94),
            ],
            0.92,
        ),
    )
    add(
        "iron",
        plate(
            (0, -6.69, 28.72),
            [
                (0, 1.5),
                (1.31, 0.68),
                (1.31, -0.7),
                (0, -1.53),
                (-1.31, -0.7),
                (-1.31, 0.68),
            ],
            0.32,
        ),
    )
    add("orange", emblem(2.18).translate((0, -6.53, 28.72)))
    add("steel", block((0, 4.02, 28.71), (8.2, 2.26, 7.82), 0.4))
    m = join(t) ^ block((0, BACK - 15, 25), (SIDE * 2, 30, 25), 0)
    return m


def helm(i):
    c = ["armour", "bone", "orange"][i]
    t = []

    def add(color, m):
        t.append(col(color, m))

    add("iron", pin((0, 0, 0), (0, 0, 1.94), 2.7, 2.97))
    add(c, ball((0, 0.04, 3.41), (3.36, 3.65, 3.51), 44))
    add("iron", ball((0, -1.6, 3.1), (3.24, 2.35, 2.15)))
    add(c, ball((0, -0.44, 4.52), (3.47, 3.58, 2.37), 44).trim_by_plane(D, 4.38))
    add(
        "brass" if i == 1 else "steel", block((0, -0.49, 6.42), (1.16, 4.81, 1.02), 0.4)
    )
    for s in [-1, 1]:

        def mask(color, pts, y, t):
            add(
                color,
                plate((0, y, 0), [(s * x, z) for x, z in pts], t)
                .rotate((0, 0, 16 * s))
                .translate((-0.95 * s, 0, 0)),
            )

        mask(
            "shadow",
            [(0.14, 4.04), (2.7, 4.85), (2.45, 3.44), (0.68, 2.99)],
            -2.8,
            1.43,
        )
        mask(
            "glass",
            [(0.51, 3.83), (2.48, 4.42), (2.05, 3.79), (0.68, 3.42)],
            -4.04,
            0.37,
        )
        mask(c, [(0.07, 4.03), (2.79, 4.74), (2.28, 5.43), (0.2, 5.49)], -2.1, 2.21)
        mask(c, [(0.5, 3.01), (2.66, 3.63), (2.63, 1.4), (1.35, 0.41)], -1.44, 2.56)
        add("iron", pin((s * 2.47, -0.18, 2.94), (s * 3.61, -0.18, 2.94), 1.91))
        add("steel", pin((s * 3.5, -0.18, 2.94), (s * 3.92, -0.18, 2.94), 1.41))
        add("brass", pin((s * 3.85, -0.18, 2.94), (s * 4.03, -0.18, 2.94), 0.78, n=8))
        add(
            "steel",
            line(
                [
                    (s * 3.15, -0.82, 2.3),
                    (s * 2.97, -1.63, 1.35),
                    (s * 1.69, -3.6, 0.95),
                ],
                0.43,
            ),
        )
        add("iron", pin((s * 1.65, -2.43, 1.21), (s * 1.65, -4.43, 1.21), 0.76))
        add("steel", pin((s * 1.65, -4.31, 1.21), (s * 1.65, -4.72, 1.21), 0.59))
    add(
        c,
        plate(
            (0, -3.33, 0),
            [
                (-0.6, 4.85),
                (0.6, 4.85),
                (0.29, 3.15),
                (1.46, 1.13),
                (-1.46, 1.13),
                (-0.29, 3.15),
            ],
            1.16,
        ),
    )
    add(
        "iron",
        plate(
            (0, -3.38, 0),
            [(-1.37, 0.38), (1.37, 0.38), (0.91, 2.74), (0, 3.17), (-0.91, 2.74)],
            1.61,
        ),
    )
    for j in range(-2, 3):
        add(
            "steel",
            block(
                (j * 0.456, -5, 1.58 - 0.094 * abs(j)),
                (0.245, 0.34, 1.81 - abs(j) * 0.41),
                0.08,
            ),
        )
    return join(t).rotate((0, 0, [7, 35, -18][i])).translate((0, -0.52, NECK))


def pack(i):
    t = []

    def add(c, m):
        t.append(col(c, m))

    add("iron", block((0, 7.51, 29.52), (9.6, 4.72, 12.95), 0.7))
    add("armour", block((0, 8.45, 31.22), (10.44, 4.84, 10.97), 0.85))
    add("steel", pin((0, 9.4, 31.83), (0, 11.51, 31.83), 3.52))
    add("iron", pin((0, 10.93, 31.83), (0, 11.81, 31.83), 2.94))
    for k in range(6):
        add("steel", block((0, 11.82, 29.95 + 0.74 * k), (4.33, 0.39, 0.35), 0.14))
    for s in [-1, 1]:
        x = s * 6.17
        add("iron", pin((x, 8, 27), (x, 8, 34.66), 1.98))
        add("armour", pin((x, 8, 31.37), (x, 8, 35.41), 2.44))
        add("armour", block((x, 7.81, 35.62), (5.2, 4.82, 3.7), 0.64))
        add("steel", block((x, 5.47, 35.61), (4.81, 0.53, 3.32), 0.24))
        add("rubber", block((x, 5.31, 35.61), (4.02, 0.33, 2.47), 0.12))
        for j in range(3):
            add("steel", block((x, 5.14, 34.96 + 0.67 * j), (3.83, 0.34, 0.29), 0.08))
        for j in range(3):
            add("steel", pin((x, 8, 27.13 + j * 1.24), (x, 8, 27.6 + j * 1.24), 2.17))
    if i == 2:
        add("brass", pin((5.66, 7.7, 37), (5.66, 7.7, 39.46), 1.12))
        add("iron", pin((5.66, 7.7, 39), (5.66, 7.7, 44), 0.69, 0.5))
        add("orange", ball((5.66, 7.7, 44), 0.64))
    if i == 1:
        # Drape a corrugated ribbon with a sweeping asymmetric hem.
        count = 64
        rings = []
        for j in range(22):
            u = j / 21
            loop = []
            for side in [1, -1]:
                for k in range(count):
                    v = (k if side == 1 else count - 1 - k) / (count - 1) * 2 - 1
                    x = v * (13.2 - 8.8 * u) - 11.2 * (1 - u) ** 1.5
                    y = (
                        10
                        - 3.1 * u
                        - 2.36 * v * v * (1 - u)
                        + 5.6 * (1 - u) ** 1.7
                        + (1.55 - 1.17 * u) * cos(14 * v + u + 1.15 * (1 - u) ** 2)
                        + side * 0.83
                    )
                    z = (
                        6.2
                        + 23.9 * u
                        + (1 - u)
                        * (
                            1.8 * sin(7 * v)
                            + 2.35 * v * v
                            - 2.9 * v
                            + 1.6
                            + 0.72 * sin(18 * v)
                        )
                    )
                    loop.append([x, y, z])
            rings.append(loop)
        cloak = skin(rings)
        add("orange", cloak)
        for k in [0, count - 1]:
            add("brass", line([row[k] for row in rings], 0.37))
    return join(t).trim_by_plane((0, 1, 0), BACK)


def skin(loops):
    faces = []
    w = len(loops[0])
    end = (len(loops) - 1) * w
    for j in range(len(loops) - 1):
        for k in range(w):
            a = j * w + k
            b = j * w + (k + 1) % w
            faces.extend([[a, b, b + w], [a, b + w, a + w]])
    for k in range(w // 2 - 1):
        a, b, c, d = k, k + 1, w - k - 2, w - k - 1
        faces.extend(
            [
                [a, c, b],
                [a, d, c],
                [end + a, end + b, end + c],
                [end + a, end + c, end + d],
            ]
        )
    v = V(loops).reshape(-1, 3)
    t = tm.Trimesh(v, faces, process=False)
    if t.volume < 0:
        t.invert()
    return M(md.Mesh64(v, t.faces.astype("uint64")))


def shoulder(s, i):
    # Bell-shaped guard with a raised rolled edge and relief clipped to its curve.
    profile = [
        (0, 4.86),
        (0.44, 5.06),
        (1.8, 5.01),
        (3.34, 4.86),
        (4.71, 4.61),
        (5.88, 4.16),
        (6.92, 3.58),
        (7.72, 2.71),
        (8.2, 1.71),
        (8.41, 0.57),
    ]
    guard = turn(profile, 1.13)
    t = [col("orange", guard)]
    t.append(
        col(
            "brass",
            turn([(-0.24, 4.93), (-0.11, 5.31), (0.75, 5.32), (0.93, 5.02)], 1.13),
        )
    )
    t.append(col("steel", turn([(-0.53, 4.71), (-0.37, 5.01), (0, 5.06)], 1.13)))
    raised = turn([(z, r + 0.35) for z, r in profile], 1.13)
    for a in [-53, 53, 138]:
        trim = block((0, -4.8, 4.39), (0.57, 4, 7.52), 0).rotate((0, 0, a))
        t.append(col("brass", raised ^ trim))
        for z, r in [(0.44, 5.31), (1.75, 5.29), (4.61, 4.96), (6.34, 4.27)]:
            t.append(stud((sin(radians(a)) * r, -cos(radians(a)) * r * 1.12, z), 0.32))
    shape = (
        emblem(5.89)
        .scale((1, 3.63, 1))
        .translate((0, -4.71, 4.04))
        .rotate((0, 0, s * 9))
    )
    t.append(col("bone", shape ^ raised))
    for a in [-25, 1, 27]:
        t.append(stud((5.29 * sin(radians(a)), -5.96 * cos(radians(a)), 0.33), 0.25))
    return join(t).rotate((0, s * (-11), s * 6)).translate((s * 10.94, -0.06, 27.61))


def glove(p, point=False, turning=0):
    t = [col("armour", block((0, 0, 0.0), (3.92, 3.94, 3.88), 0.92))]
    for j in range(4):
        z = 1.32 - j * 0.87
        if point and j == 0:
            t.append(
                col(
                    "iron",
                    line(
                        [
                            (0.32, -1.1, z),
                            (2.03, -1.23, z + 0.32),
                            (5.19, -1.16, z + 0.62),
                        ],
                        0.675,
                    ),
                )
            )
            t.append(
                col("steel", block((2.23, -1.2, z + 0.41), (0.39, 1.48, 1.41), 0.15))
            )
        else:
            t.append(col("iron", block((0.47, -1.65, z), (3.08, 1.5, 0.82), 0.37)))
            t.append(col("steel", block((1.35, -2.22, z), (1.26, 0.57, 0.72), 0.21)))
    t.append(
        col(
            "armour",
            block((-1.1, -1.59, 0.59), (1.66, 1.65, 2.51), 0.52).rotate((0, -25, 0)),
        )
    )
    return join(t).rotate((0, 0, turning)).translate(p)


def arm(s, i):
    t = [shoulder(s, i)]
    start = V((s * 10, 0, 29.53))
    elbow = V((s * 11, -1.66, 23.35))
    wrist = V((s * 10.86, -5.28, 18.89))
    hand = V((s * 10.45, -6.48, 17.76))
    standard_hand = i == 1 and s == -1
    if standard_hand:
        elbow = V((-11.6, -2.35, 24.1))
        wrist = V((-11.18, -6.62, 19.58))
        hand = V((*POLE_XY, 18.08))
    pointing = i == 1 and s == 1
    if pointing:
        elbow = V((15.44, -2.56, 29.31))
        wrist = V((20.61, -5.52, 31.01))
        hand = V((22.35, -6.12, 31.32))
    elif i == 2 and s == 1:
        elbow = V((13.45, -4.03, 24.71))
        wrist = V((10.4, -8.43, 30.48))
        hand = V((9.36, -8.39, 32.24))
    elif i == 0:
        elbow = V((s * 11.22, -2.86, 23.11))
        wrist = V((s * 9.23, -8.4, 21))
        hand = V((s * 8.16, -10, 20.8))
    d = wrist - elbow
    h = np.linalg.norm(d)

    def add(c, m):
        t.append(col(c, m))

    add("iron", pin((s * SIDE, 0, 29.53), start, 2.99))
    add("armour", pin(start, elbow, 2.99, 2.41))
    add("rubber", ball(elbow, 2.58))
    add("armour", ball(elbow + [s * 1.29, 0.32, -0.09], (1.89, 2.83, 2.79)))
    for k in range(3):
        add(
            "steel",
            place(
                turn([(1.3 + k * 0.61, 2.61), (1.63 + k * 0.61, 2.61)]),
                elbow,
                start - elbow,
            ),
        )

    def cuff(c, profile):
        add(c, place(turn(profile), elbow, d, X))

    cuff(
        "armour",
        [(0.47, 2.04), (1.42, 2.78), (2.39, 2.85), (h - 0.51, 2.17), (h, 2.01)],
    )
    cuff("steel", [(1.17, 2.72), (1.68, 2.91)])
    cuff("brass", [(h - 1.22, 2.39), (h - 0.74, 2.37)])
    add("rubber", pin(wrist - 0.9 * unit(d), hand, 1.97))
    t.append(glove(hand, pointing, -14 if pointing else s * 16))
    limb = join(t).trim_by_plane((s, 0, 0), SIDE)
    if standard_hand:
        limb -= pole_path(10, 24)
    return limb


def coffer():
    case = [
        col("orange", block((0, -10.34, 20.82), (2 * SIDE, 6.54, 9.94), 0.82)),
        col("iron", block((0, -10.34, 23.16), (2 * SIDE, 6.61, 0.59))),
        col("brass", block((0, -13.58, 24.14), (3.31, 0.81, 2.37))),
        col("armour", block((0, -14, 24.21), (2.03, 0.47, 1.15))),
        col("bone", emblem(6.1).translate((0, -13.35, 19.86))),
    ]
    for s in (-1, 1):
        for z in (17.02, 24.64):
            case += [
                col("iron", block((s * 5.96, -10.34, z), (2.66, 7.61, 2.58), 0.32)),
                stud((s * 6.03, -14.15, z), 0.36),
            ]
        case.append(col("brass", block((s * 4.23, -13.62, 20.82), (0.64, 0.55, 9.74))))
    return join(case)


def rotary_sculpt():
    """One solid, static sci-fi miniature accessory. All six tips are sealed."""
    forms = []

    def add(paint, obj):
        forms.append(col(paint, obj))

    # Broad layered armour and a recessed-looking paint field.
    add("armour", block((0, 0, 0), (11.2, 9.7, 9.3), 1.42))
    add("iron", block((0, 0, 0.1), (9.53, 10.24, 6.96), 0.72))
    add("orange", block((0.23, -5.1, 0.19), (7.9, 0.96, 6.38), 0.47))
    add("bone", emblem(5.32).translate((0.23, -5.17, 0.18)))
    for sign in (-1, 1):
        for z in (-2.17, 2.46):
            forms.append(stud((0.23 + sign * 3.2, -5.63, z), 0.28))
    add("steel", block((-0.2, -0.05, 4.47), (8.59, 5.25, 1.33), 0.38))
    for j in range(5):
        add("rubber", block((-3.1 + 1.48 * j, -0.2, 5.14), (0.83, 3.63, 0.38), 0.15))
    add("iron", block((4.82, -0.22, 0), (3.35, 8.85, 8.21), 0.94))
    add("brass", block((5.12, -0.22, 0), (0.83, 9.14, 8.42), 0.4))

    # A single fluted silhouette with raised bands and painted end dots.
    def disc_x(x0, x1, r, c, n=24):
        add(c, pin((x0, 0, 0), (x1, 0, 0), r, n=n))

    disc_x(-22.87, -3.8, 2.86, "iron")
    for j in range(6):
        a = pi * j / 3
        y, z = 3.26 * cos(a), 3.26 * sin(a)
        for shade, x0, x1, r in [
            ("steel", -22.55, -4.2, 1.36),
            ("armour", -23.44, -22.34, 1.43),
            ("brass", -23.68, -23.39, 1.26),
            ("shadow", -23.81, -23.59, 0.98),
            ("black", -23.86, -23.76, 0.55),
        ]:
            add(shade, pin((x0, y, z), (x1, y, z), r, n=20))
    for shade, x0, x1, r in [
        ("iron", -8.01, -4.41, 5.53),
        ("steel", -8.43, -7.34, 5.31),
        ("orange", -7.28, -5.24, 5.72),
        ("brass", -9.24, -8.25, 4.83),
        ("iron", -15.38, -13.55, 4.99),
        ("steel", -14.92, -14.06, 5.19),
        ("armour", -22.56, -19.61, 5.22),
        ("orange", -21.89, -20.51, 5.42),
        ("steel", -22.82, -22.33, 5.28),
        ("brass", -23.19, -22.75, 1.53),
        ("iron", -23.48, -23.01, 1.09),
    ]:
        disc_x(x0, x1, r, shade)
    for j in range(12):
        a = (j + 0.5) * pi / 6
        forms.append(stud((-22.81, 4.66 * cos(a), 4.66 * sin(a)), 0.32))
    sculpt = join(forms).rotate((0, -7, 34)).translate((0, -16.35, 19.74))
    # Keep the same two flat mitten contacts as the original coffer.
    sculpt = (
        sculpt
        - block((SIDE + 15, 1.6, 20), (30, 30, 30), 0)
        - block((-SIDE - 15, 1.6, 20), (30, 30, 30), 0)
    )
    contacts = [col("iron", block((0, -11.54, 20.84), (2 * SIDE, 5.14, 3.3), 0.52))]
    for sign in (-1, 1):
        contacts.append(
            col(
                "steel",
                block((sign * (SIDE - 0.65), -10.41, 20.87), (1.3, 4.61, 3.59), 0.27),
            )
        )
    return join([sculpt, *contacts])


def build(i, *, carrying=False):
    core = join(terrain(i) + leg(-1, i) + leg(1, i) + [torso(i)])
    pieces = {}

    def attach(key, m, p, d, r):
        nonlocal core
        p = V(p)
        d = V(d)
        peg = pin(p - 0.17 * d, p + 1.39 * d, r, r - 0.09)
        core -= pin(p - 0.1 * d, p + 1.64 * d, r + SLACK)
        pieces[key] = m + col("iron", peg)

    attach("Helmet", helm(i).trim_by_plane(D, NECK), (0, -0.52, NECK), (0, 0, -1), 1.46)
    attach("Pack", pack(i), (0, BACK, 29.36), F, 1.68)
    for s in [-1, 1]:
        attach(
            "Arm-A" if s == -1 else "Arm-B",
            arm(s, 0 if carrying else i),
            (s * SIDE, 0, 29.53),
            (-s, 0, 0),
            1.49,
        )
    if i == 0:
        pieces["Coffer"] = coffer().translate((0, -0.63, 0))
    if i == 1:
        core -= pole_path(POLE_FLOOR, 7)
    pieces["Body"] = core
    if i == 1:
        rod = pole_path(POLE_FLOOR, POLE_FLOOR + POLE_LENGTH, POLE_RADIUS)
        for part, shape in pieces.items():
            gap = shape.min_gap(rod, 5)
            print("Hal pole", part, "gap", round(gap, 4), flush=True)
            assert (rod ^ shape).volume() < 1e-7
            if part != "Body":
                assert gap > 0.19
    return pieces


def export(i, name):
    group = build(i, carrying=i == 2)
    path = OUT / name
    path.mkdir(parents=True, exist_ok=True)
    for a, b in itertools.combinations(group, 2):
        v = (group[a] ^ group[b]).volume()
        assert v < 1e-6, (a, b, v)
    for label, m in group.items():
        save_piece(m, path, name, label)
    print("Height", max(m.bounding_box()[5] for m in group.values()))


def save_piece(m, path, name, label):
    bits = m.decompose()
    assert len(bits) == 1, (label, [b.volume() for b in bits])
    mesh = m.to_mesh64()
    colour = []
    for a, b, k in zip(mesh.run_index, mesh.run_index[1:], mesh.run_original_id):
        colour.extend([PAINT.get(k, "iron")] * ((b - a) // 3))
    assert len(colour) == len(mesh.tri_verts)
    np.savez(
        CACHE / (name + "-" + label + ".npz"),
        p=mesh.vert_properties,
        f=mesh.tri_verts,
        c=colour,
    )
    # Remove hairline boolean fragments before moving from double to float32 STL.
    mesh = m.as_original().simplify(0.004).to_mesh64()
    stl = tm.Trimesh(mesh.vert_properties, mesh.tri_verts, process=False)
    fname = path / (label + ".stl")
    stl.export(fname)
    check = tm.load(fname)
    print(
        name,
        label,
        check.is_volume,
        check.body_count,
        len(check.faces),
        round(check.volume, 2),
        flush=True,
    )
    assert (
        check.is_volume
        and check.body_count == 1
        and abs(check.volume - m.volume()) < m.volume() * 0.003
    )


def relay_option():
    model = rotary_sculpt()
    parts = build(2, carrying=True)
    for a, b in itertools.combinations(parts, 2):
        assert (parts[a] ^ parts[b]).volume() < 1e-6, (a, b)
    for key, piece in parts.items():
        overlap = (piece ^ model).volume()
        gap = model.min_gap(piece, 10)
        print(key, "overlap", round(overlap, 6), "gap", round(gap, 5))
        assert overlap < 1e-6, (key, overlap)
        if key.startswith("Arm"):
            assert gap < 1e-6
    path = OUT / "Relay"
    path.mkdir(parents=True, exist_ok=True)
    save_piece(model, path, "Relay", "Gatling")


if __name__ == "__main__":
    for i, n in enumerate(["Vault", "Hal", "Relay"]):
        if len(sys.argv) == 1 or n in sys.argv:
            export(i, n)

    if len(sys.argv) == 1 or "Gatling" in sys.argv:
        relay_option()
