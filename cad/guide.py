"""Compose the A4 assembly notes from the actual CAD renders."""

from html import escape
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / "cad" / "cache"
out.mkdir(exist_ok=True)
# librsvg allows references within the document directory.
pages = []


def sheet(number, heading, slug, image, points, items, footer, prefix="genesis"):
    file = root / "renders" / f"{prefix}-{number}.svg"
    pages.append(file)
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="297mm" height="210mm" viewBox="0 0 297 210" font-family="Lato"><rect width="297" height="210" fill="#161a20"/>'
    ]

    def text(x, y, size, value, colour="#f4eada", bold=400, align="start"):
        svg.append(
            f'<text x="{x}" y="{y}" text-anchor="{align}" font-weight="{bold}" font-size="{size}" fill="{colour}">{escape(value)}</text>'
        )

    def dot(x, y, n):
        svg.append(
            f'<circle cx="{x}" cy="{y}" r="3.45" stroke="#181d22" stroke-width=".4" fill="#ff842c"/>'
        )
        text(x, y + 1.24, 3.6, str(n), "#171b21", 900, "middle")

    text(10, 12, 3.45, "SATOSHI MARINES    /    OPERATION GENESIS", "#ff842c", 900)
    text(
        287,
        12,
        3.45,
        f"MODEL GUIDE     /     0{number}    OF    03",
        "#ff842c",
        900,
        "end",
    )
    text(10, 27, 10, heading, "#fff1d9", 900)
    text(287, 26, 3.8, slug, "#d4d9e0", 700, "end")
    svg.append(
        f'<image x="10" y="35" width="194" height="133" xlink:href="{image}.png"/>'
    )
    for i, (x, y, ax, ay) in enumerate(points, 1):
        x, y, ax, ay = 10 + x * 0.194, 35 + y * 0.133, 10 + ax * 0.194, 35 + ay * 0.133
        svg.append(
            f'<path d="M{x} {y}L{ax} {ay}" stroke="#fff0ce" stroke-width=".43"/><circle cx="{ax}" cy="{ay}" r=".9" fill="#ff842c"/>'
        )
        dot(x, y, i)
    for i, (label, *lines) in enumerate(items):
        y = 41 + i * (132 / len(items))
        dot(213, y - 1, i + 1)
        text(219, y, 4.15, label, "#fff1d9", 900)
        for j, line_text in enumerate(lines):
            text(219, y + 5.4 + j * 4.45, 3.36, line_text, "#d1d6df")
    svg.append('<path d="M10 176H287" stroke="#ff842c" stroke-width=".52"/>')
    text(10, 186, 4.2, footer[0], "#ff842c", 900)
    text(10, 195, 3.8, footer[1])
    svg.append("</svg>")
    file.write_text("".join(svg))
