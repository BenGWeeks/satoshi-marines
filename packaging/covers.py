"""Adapt the approved Mk II artwork to the three optional gift-box lid sizes."""

from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cover(width, height, filename, label=False):
    # Fit the 3:2 illustration inside the frame without cropping the miniatures.
    margin = 7
    art_w = width - 2 * margin
    art_h = art_w * 2 / 3
    y = (height - art_h) / 2
    s = width / 235
    m = width / 2
    body = [
        f'<rect width="{width}" height="{height}" fill="#101219"/>',
        f'<image x="{margin}" y="{y}" width="{art_w}" height="{art_h}" xlink:href="genesis-weathered.png"/>',
        f'<path d="M10 4H{width - 10}l6 6V{height - 10}l-6 6H10l-6-6V10Z" stroke="#d5834c" stroke-width=".5" fill="none"/>',
    ]

    def title(text, baseline, size, colour, tracking, font="Lato"):
        body.append(
            f'<text x="{m}" y="{baseline}" fill="{colour}" font-size="{size * s}" letter-spacing="{tracking * s}" font-family="{font}" font-weight="bold" text-anchor="middle">{escape(text)}</text>'
        )

    title("SATOSHI MARINES", 21 * s, 14, "#f7dfba", 0.42, "DejaVu Serif")
    title("OPERATION GENESIS", 30 * s, 5.5, "#fd7529", 2.3)
    title(
        "XXI    /    3 MINIATURES    +    1 TRACKED CARRIER    /    MK II",
        height - 5.9 * s,
        3.4,
        "#f7dfba",
        0.45,
    )
    if label:
        width, height = 297, 210
        marks = """<g fill="none" stroke="#222" stroke-width=".24">
<path d="M29 23.617H34 M36 16.617V21.617 M263 23.617H268 M261 16.617V21.617 M29 186.383H34 M36 188.383V193.383 M263 186.383H268 M261 188.383V193.383"/>
<path d="M241 196h20m0 -1.5v3m-20 -3v3"/>
</g>
<g fill="#222" font-size="3.2">
<text x="36" y="197">SATOSHI MARINES    /    225 × 162.8 mm    /    Print at actual size and trim to the corner marks.</text>
<text x="226" y="197">20 mm</text>
</g>"""
        body = [
            '<g transform="translate(36 23.617) scale(.95744681)">',
            *body,
            "</g>",
            marks,
        ]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}mm" height="{height}mm" viewBox="0 0 {width} {height}">'
    (HERE / filename).write_text("\n".join([svg, *body, "</svg>", ""]))


cover(235, 170, "medium-cover.svg")
cover(235, 170, "label-a4.svg", label=True)
cover(300, 220, "td-prints.svg")
