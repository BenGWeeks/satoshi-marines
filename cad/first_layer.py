"""Draw the Mk II PLA contact areas from PrusaSlicer's text G-code with relative E."""

import re
import sys
from pathlib import Path
from subprocess import run

root = Path(__file__).resolve().parents[1]
full = "--full" in sys.argv
boxed = "--boxed" in sys.argv
title = "OPERATION GENESIS" if full else "COLD WALLET II"
output = "mk3s-first-layer.png" if full else "carrier-first-layer.png"
extra = '<text x="76" y="236" fill="#72bbfb">Organic supports</text>' if full else ""
colours = {
    "Skirt/Brim": "#65cca3",
    "External perimeter": "#ff9c47",
    "Perimeter": "#ffb864",
    "Solid infill": "#e76323",
}
if full:
    colours["Support material"] = "#72bbfb"
    colours["Support material interface"] = "#72bbfb"
paths = {}
x = y = 0
layer = 0
kind = None
width = 0.42
with open(sys.argv[1]) as stream:
    for line in stream:
        if line.startswith(";LAYER_CHANGE"):
            layer += 1
            if layer > 1:
                break
        if line.startswith(";TYPE:"):
            kind = line[6:].strip()
        if line.startswith(";WIDTH:"):
            width = float(line[7:])
        if not line.startswith("G1 "):
            continue
        v = {
            key: float(s)
            for key, s in re.findall(r"([XYE])([-0-9.]+)", line.split(";")[0])
        }
        a, b = v.get("X", x), v.get("Y", y)
        if layer == 1 and v.get("E", 0) > 0 and (a, b) != (x, y):
            assert 0 <= a <= 250 and 0 <= b <= 210
            paths.setdefault((colours[kind], width), []).append(f"M{x} {y}L{a} {b}")
        x, y = a, b
assert layer == 2 and set(colours.values()) == {key[0] for key in paths}
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 270 242" width="1890" height="1694" font-family="Lato"><rect width="270" height="242" fill="#151b23"/>',
    f'<g fill="#ffeacd" font-size="5" font-weight="900"><text x="10" y="11">{title}   /   FIRST LAYER</text><text x="260" y="11" text-anchor="end">MK3S+   /   0.20 mm</text></g>',
    '<g transform="translate(10 227) scale(1 -1)" stroke="#394350" fill="none" stroke-width=".2">',
]
for i in range(0, 251, 10):
    svg.append(f'<path d="M{i} 0v210"/>')
for i in range(0, 211, 10):
    svg.append(f'<path d="M0 {i}h250"/>')
for (colour, w), segments in paths.items():
    svg.append(
        f'<path fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round" d="{"".join(segments)}"/>'
    )
svg.append(
    f'</g><g font-size="4.6" font-weight="700"><text x="10" y="236" fill="#ff994a">Parts</text><text x="30" y="236" fill="#65cca3">{"Skirt" if boxed else "Brims and skirt"}</text>{extra}<text x="260" y="236" text-anchor="end" fill="#fff1d8">250 × 210 mm   /   FRONT</text></g></svg>'
)
run(
    ["rsvg-convert", "-o", root / ("boxed" if boxed else "renders") / output],
    input="".join(svg).encode(),
    check=True,
)
