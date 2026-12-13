"""Compose the A4 assembly notes from the actual CAD renders."""

from html import escape
from pathlib import Path
from subprocess import run

root = Path(__file__).resolve().parents[1]
out = root / "cad" / "cache"
out.mkdir(exist_ok=True)
# librsvg allows references within the document directory.
pages = []


def sheet(number, heading, slug, image, points, items, footer, prefix="guide"):
    folder = root / "prototype" if prefix == "guide" else root
    file = folder / "renders" / f"{prefix}-{number}.svg"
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


if __name__ == "__main__":
    sheet(
        1,
        "Cold Wallet Mk I",
        "7 parts    /    104 × 71.9 × 47 mm",
        "exploded",
        [
            (380, 555, 399, 467),
            (113, 748, 211, 562),
            (186, 187, 321, 317),
            (745, 102, 631, 184),
            (893, 560, 811, 642),
            (915, 834, 750, 802),
        ],
        [
            ("Hull", "Open side up. The short grille", "sits below the sloping front."),
            (
                "Prow",
                "Centre on the front slope with",
                "the headlights at the lower edge.",
            ),
            (
                "Far track",
                "Place the vent at the rear. The",
                "flat face goes against the hull.",
            ),
            (
                "Roof hatch",
                "Line up the orange stripe with",
                "the prow. Vents face the rear.",
            ),
            (
                "Near track",
                "Stand both tracks level. Allow",
                "6 mm under the hull floor.",
            ),
            (
                "Two vault doors",
                "Centre a badge between the",
                "hinges on each side, relief out.",
            ),
        ],
        (
            "DRY-FIT BEFORE GLUING",
            "Leave mating faces unpainted. Check both tracks sit level on a flat surface before fixing them in place.",
        ),
    )
    sheet(
        2,
        "Genesis Squad",
        "3 one-piece figures    /    1 display tray",
        "lift",
        [
            (110, 152, 218, 313),
            (416, 104, 485, 294),
            (823, 88, 733, 238),
            (920, 785, 853, 702),
        ],
        [
            ("Vault", "Dark helmet and orange", "shoulders. Height 41 mm."),
            ("Sergeant Hal", "Ivory helmet, raised foot and", "cape. Height 41.28 mm."),
            ("Relay", "Orange helmet and a small", "pack extension. Height 41 mm."),
            (
                "Squad tray",
                "Each 32 mm base sits in a",
                "32.8 mm recess. The figures",
                "lift out for play.",
            ),
        ],
        (
            "CHECK FIT BEFORE PRIMING",
            "Leave the base rims and tray recesses bare until you have checked all three fits. The tray is separate from the carrier.",
        ),
    )
    sheet(
        3,
        "Sergeant Hal",
        "Exploded design study    /    one printable piece",
        "cutaway",
        [
            (401, 126, 505, 177),
            (813, 134, 707, 202),
            (204, 282, 342, 379),
            (411, 464, 495, 431),
            (59, 643, 175, 526),
            (905, 551, 784, 578),
            (339, 707, 484, 659),
            (687, 893, 559, 839),
        ],
        [
            ("Helmet and collar", "Ivory with pale blue lenses."),
            ("Power pack", "Dry-brush the raised edges."),
            ("Shoulder plates", "Pick out the raised ₿ in ivory."),
            ("Torso", "Use charcoal over a dark wash."),
            ("Mantle", "Orange folds behind the legs."),
            ("Gauntlets", "Highlight the knuckle ridges."),
            ("Legs and boots", "Keep the knee accent bright."),
            ("Round base", "Finish the rim in matt black."),
        ],
        (
            "PAINTING REFERENCE",
            "The sculpt is separated here to show the armour layers. Print Hal upright as one figure with the base attached.",
        ),
    )
    run(
        ["rsvg-convert", "-f", "pdf", "-o", root / "prototype" / "Model-guide.pdf", *pages],
        check=True,
    )
