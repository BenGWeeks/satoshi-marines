"""Check a loose Heavy kit in Hayman's Size 5 box with part-aligned bounds."""

import sys
from pathlib import Path

import trimesh

out = Path(__file__).resolve().parent
root = out.parents[1]
boxed = "--boxed" in sys.argv
places = []
heights = {}


def place(name, x, y, side=False):
    if name in ("Crown-A", "Crown-B"):
        path = root / "boxed" / f"{name}.stl"
    elif "/" in name:
        path = root / "resin" / f"{name}.stl"
    else:
        path = root / "carrier-ii" / f"{name}.stl"
    w, h, z = trimesh.load(path).extents
    if side:
        w, z = z, w
    assert w + x <= 255 and h + y <= 255 and z <= 40, name
    for label, a, b, c, d in places:
        assert max(x - a - c, a - x - w, y - b - d, b - y - h) >= 2, (label, name)
    heights[name] = z
    places.append((name, x, y, w, h))


place("Tray", 6, 6)
place("Deck", 137, 6)
place("Prow", 211, 6)
for name, y in zip(["Port", "Starboard", "Hull-Near", "Hull-Far"], [60, 108, 156, 197]):
    place(name, 6, y)
if boxed:
    place("Crown-A", 119, 60)
    place("Crown-B", 141, 60)
else:
    place("Crown", 119, 60, True)
place("Dish", 176, 60)
place("Stand", 200, 60)
place("Badge-Port", 222, 44)
place("Badge-Starboard", 222, 69)
for i, name in enumerate(["Vault", "Hal", "Relay"]):
    x = 120 + 44 * i
    for label, y in zip(
        ["Body", "Pack", "Helmet", "Arm-A", "Arm-B"], [97, 136, 161, 179, 205]
    ):
        place(name + "/" + label, x, y)
place("Vault/Coffer", 120, 231)
place("Doors", 148, 227)
place("Date", 197, 228)
place("Front-skid", 6, 235)
place("Rear-skid", 52, 235)
place("Relay/Gatling", 223, 159)
assert len(places) == len(heights) == (34 if boxed else 33)
tallest = max(heights.values())
assert round(tallest, 2) == 34.65, "Update the packing notes for the new part height."
print(
    f"{len(places)} loose pieces, {tallest:.2f} mm high, {50 - tallest:.2f} mm left for board, papers and padding."
)
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="258mm" height="258mm" viewBox="0 0 258 258" font-family="Lato"><rect width="258" height="258" fill="#111923"/>'
]
for name, x, y, w, h in places:
    fill = "#863e15" if "/" not in name else "#274351"
    short = (
        name.replace("Badge-Starboard", "Badge S")
        .replace("Badge-Port", "Badge P")
        .replace("Crown", "Crown" if boxed else "Crown on side")
    )
    fs = min(4.2, 1.6 * w / len(short))
    svg.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1" fill="{fill}" stroke="#dbc9ad" stroke-width=".3"/><text x="{x + w / 2}" y="{y + h / 2 + fs * 0.32}" font-size="{fs}" font-weight="700" text-anchor="middle" fill="#fff">{short}</text>'
    )
svg.append(
    '<text x="6" y="254" font-size="3.9" fill="#ffbd82">SIZE 5    /    HEAVY EDITION    /    LOOSE PARTS    /    258 × 258 × 50 mm</text></svg>'
)
if boxed:
    svg[-1] = svg[-1].replace("HEAVY EDITION", "34 PIECES")
    out = root / "boxed"
(out / "packing.svg").write_text("".join(svg))
