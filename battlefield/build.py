"""Genesis Battlefield. All coordinates, including the board markings, are mm."""

from base64 import b64encode
from math import hypot
from pathlib import Path
from random import Random
from subprocess import run
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf as pdf

OUT = Path(__file__).resolve().parent
CACHE = OUT.parent / "cad/cache/board"
CACHE.mkdir(parents=True, exist_ok=True)
S = 72 / 25.4
DARK = "#131d25"
ORANGE = "#ff842d"
MILK = "#ffeac2"
SIDES = [
    (
        "foundry",
        "HASH FOUNDRY",
        "000 000",
        [(84, 180), (333, 82), (416, 320), (167, 418)],
    ),
    ("relay", "FROST RELAY", "840 000", [(83, 198), (303, 91), (417, 302), (197, 409)]),
]


def label(x, y, size, value, color=MILK, family="IBM Plex Mono", tracking=0):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{family}" font-size="{size}" font-weight="900" fill="{color}" letter-spacing="{tracking}">{value}</text>'


def ring(r, w, color, extra=""):
    return f'<circle r="{r}" stroke="{color}" stroke-width="{w}" fill="none" {extra}/>'


def pad(x, y, i, ice):
    """Recessed service point with space inside the rim for one 32 mm base."""
    assert min(x, y, 500 - x, 500 - y, abs(250 - x), abs(250 - y)) > 38
    accent = "#ffa342" if ice else "#ffb644"
    parts = [
        f'<g transform="translate({x} {y})">',
        '<circle r="25.6" cy=".8" fill="#08121a" opacity=".45"/>',
        '<circle r="25" fill="url(#alloy)" stroke="#1c2527" stroke-width="1.2"/>',
        ring(23.9, 0.5, "#cbd2c8"),
        ring(20.9, 4.6, DARK),
        ring(20.9, 3.1, accent, 'stroke-dasharray="4.6 1.653"'),
        '<circle r="18.2" fill="url(#plate)" stroke="#0b131c" stroke-width=".9"/>',
        ring(16.7, 0.45, "#a8aba4"),
        ring(27.8, 1.6, DARK, 'stroke-dasharray="27 16.668"'),
        ring(27.8, 0.95, MILK, 'stroke-dasharray="27 16.668"'),
    ]
    for a in range(0, 360, 90):
        parts.append(
            f'<g transform="rotate({a})"><path d="M-6-25L-4-19H4L6-25Z" fill="#202a30" stroke="#0b1216" stroke-width=".55"/><path fill="{accent}" d="M-2.6-24H2.6L0-21Z"/><path fill="{DARK}" d="M-2.8-34H2.8L0-29Z"/></g>'
        )
        parts.append(
            f'<g transform="rotate({a + 45})"><circle cy="-21.1" r="1.65" fill="#222a31"/><circle cy="-21.1" r=".88" fill="#a3b0b2"/><path d="M-.7-21.1H.7" stroke="#283540" stroke-width=".4"/></g>'
        )
    parts.extend(
        [
            label(0, -9.8, 2.7, "NODE", accent, tracking=0.7),
            label(0, 6, 18, f"0{i}", MILK, "IBM Plex Sans Condensed", -0.6),
            '<path d="M-6 9H6" stroke="#87959c" stroke-width=".45"/>',
            label(0, 12.6, 2.65, "₿  XXI", accent, "DejaVu Sans"),
        ]
    )
    rng = Random(2100 + i)
    for _ in range(110):
        parts.append(
            f'<path transform="rotate({rng.randrange(360)})" d="M{rng.uniform(-8, 8):.2f} {rng.uniform(-21, 21):.2f}l{rng.random() * 3:.2f} -.45" stroke="{rng.choice([DARK, MILK])}" opacity=".24" stroke-width=".16"/>'
        )
    return "".join(parts) + "</g>"


def markings(side):
    key, title, block, nodes = SIDES[side]
    for x, y in nodes:
        assert all(hypot(x - a, y - b) > 70 for a, b in nodes if (a, b) != (x, y))
    art = [pad(x, y, i, side) for i, (x, y) in enumerate(nodes, 1)]
    # Two identical corners, legible from opposite sides.
    for turn in (0, 180):
        art.append(f'<g transform="rotate({turn} 250 250)">')
        art.extend(
            [
                '<g transform="translate(8 471)">',
                '<path d="M0 0H106L112 6V20H0Z" fill="#0f171f" stroke="#778487" stroke-width=".6"/>',
                '<path d="M1 1H19V19H1Z" fill="#ed731c"/>',
                label(10, 15, 14, "₿", MILK, "DejaVu Sans"),
                label(
                    51,
                    6.4,
                    3.1,
                    "GENESIS   /   " + ("B" if side else "A"),
                    ORANGE,
                    tracking=0.9,
                ),
                label(51, 15.5, 7.7, title, MILK, "IBM Plex Sans Condensed", 0.28),
                '<path d="M81 3V17" stroke="#697981" stroke-width=".45"/>',
                label(96, 8.4, 3.1, "BLOCK", ORANGE, tracking=0.6),
                label(96, 14.2, 4.3, block),
                "</g>",
            ]
        )
        # A road stencil just inside each end of the lane.
        x, y, angle = (68, 74, 38) if side else (69, 425, -33)
        art.append(f'<g transform="translate({x} {y}) rotate({angle})" opacity=".66">')
        for k in (-1, 1):
            art.append(
                f'<g transform="scale(1 {k})"><path d="M-38 25V32H-12M38 25V32H12" fill="none" stroke="{DARK}" stroke-width="3.4"/><path d="M-38 25V32H-12M38 25V32H12" fill="none" stroke="{MILK}" stroke-width="2.4"/><path d="M-8 32H8" stroke="{ORANGE}" stroke-width="3"/></g>'
            )
        for dx in (-8, 1, 10):
            art.append(
                f'<path transform="translate({dx} 0)" d="M-6-12L1 0L-6 12" stroke="{DARK}" stroke-width="6.2" fill="none"/><path transform="translate({dx} 0)" d="M-6-12L1 0L-6 12" stroke="{ORANGE}" stroke-width="4.4" fill="none"/>'
            )
        art.append("</g></g>")
    return "".join(art)


def face(side):
    key, title, _, _ = SIDES[side]
    # 500 mm face coordinates are shared by the desktop print and the luxury board.
    margin = 24 if side else 3
    size = 500 + 2 * margin
    ground = b64encode((OUT / "art" / f"{key}.png").read_bytes()).decode()
    edge = (
        '<path fill="#17222a" fill-rule="evenodd" d="M-24-24H524V524H-24Z M-4-4H504V504H-4Z"/>'
        if side
        else ""
    )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{size}mm" height="{size}mm" viewBox="{-margin} {-margin} {size} {size}">
    <defs>
    <linearGradient id="alloy" x2=".35" y2="1"><stop stop-color="#edf1df"/><stop offset=".42" stop-color="#596269"/><stop offset=".82" stop-color="#20292d"/><stop offset="1" stop-color="#97a3a1"/></linearGradient>
    <linearGradient id="plate" x2=".2" y2="1"><stop stop-color="#161d23"/><stop offset="1" stop-color="#49555b"/></linearGradient>
    </defs>
    <image x="-4" y="-4" width="508" height="508" xlink:href="data:image/png;base64,{ground}"/>
    {edge}{markings(side)}</svg>'''
    src = CACHE / f"{key}.pdf"
    run(
        ["rsvg-convert", "--format=pdf", "-o", str(src)], input=svg.encode(), check=True
    )
    doc = pdf.open(src)
    p = doc[0]
    assert abs(p.rect.width / S - size) < 0.01
    trim = 20 if side else 3
    p.set_bleedbox(p.rect)
    p.set_trimbox(pdf.Rect(trim * S, trim * S, (size - trim) * S, (size - trim) * S))
    doc.set_metadata(
        {"title": f"Genesis Battlefield | {title} | " + ("Back" if side else "Front")}
    )
    icc = doc.get_new_xref()
    doc.update_object(icc, "<< /N 3 /Alternate /DeviceRGB >>")
    doc.update_stream(
        icc, Path("/usr/share/color/icc/ghostscript/srgb.icc").read_bytes()
    )
    resources = int(doc.xref_get_key(p.xref, "Resources")[1].split()[0])
    doc.xref_set_key(resources, "ColorSpace/DefaultRGB", f"[/ICCBased {icc} 0 R]")
    file = OUT / ("B-Frost-Relay.pdf" if side else "A-Hash-Foundry.pdf")
    doc.save(file, deflate=True, garbage=4)
    doc.close()
    with pdf.open(file) as d:
        p = d[0]
        assert abs(p.trimbox.width / S - (508 if side else 500)) < 0.01
        assert all(d.extract_font(f[0])[3] for f in p.get_fonts())
        print(
            file.name,
            "Page",
            round(p.rect.width / S),
            "Trim",
            round(p.trimbox.width / S),
        )
        clip = pdf.Rect(
            margin * S, margin * S, (size - margin) * S, (size - margin) * S
        )
        p.get_pixmap(
            clip=clip, matrix=pdf.Matrix(1800 / (500 * S), 1800 / (500 * S))
        ).save(OUT / f"{key}.jpg", jpg_quality=95)
        tiles(d, margin, title, key)
    return file


def tiles(d, offset, title, key):
    """Three columns by two rows. Up to 4 mm of spare image outside each trim."""
    out = pdf.open()
    w, h = 500 / 3, 250
    x, y = (210 - w) / 2, (297 - h) / 2
    for row in range(2):
        for col in range(3):
            p = out.new_page(width=210 * S, height=297 * S)
            a, b = col * w, row * h
            left, top = min(a, 4), min(b, 4)
            right, bottom = min(500 - a - w, 4), min(500 - b - h, 4)
            src = (
                pdf.Rect(
                    offset + a - left,
                    offset + b - top,
                    offset + a + w + right,
                    offset + b + h + bottom,
                )
                * S
            )
            dst = pdf.Rect(x - left, y - top, x + w + right, y + h + bottom) * S
            p.show_pdf_page(dst, d, 0, clip=src)
            for i in (-1, 1):
                for j in (-1, 1):
                    u, v = 105 + i * w / 2, 148.5 + j * h / 2
                    for dx, dy in [(i, 0), (0, j)]:
                        p.draw_line(
                            ((u + 5 * dx) * S, (v + 5 * dy) * S),
                            ((u + 9 * dx) * S, (v + 9 * dy) * S),
                            width=0.5,
                        )
            p.insert_text(
                (x * S, 12 * S),
                f"GENESIS    /    {title}      +      ROW {row + 1} OF 2     /     COLUMN {col + 1} OF 3",
                fontname="hebo",
                fontsize=9,
            )
            p.insert_text(
                (x * S, 286 * S),
                "A4     /     PRINT AT 100%     /     TRIM AT MARKS",
                fontsize=8,
            )
            p.insert_text((134 * S, 286 * S), "50 mm", fontsize=8)
            for u in (143, 193):
                p.draw_line((u * S, 284 * S), (u * S, 287 * S), width=0.6)
            p.draw_line((143 * S, 285.5 * S), (193 * S, 285.5 * S), width=0.6)
    assert len(out) == 6
    out.save(OUT / f"{key}-A4.pdf", garbage=4, deflate=True)


def proof(files):
    """One sheet at 1:1 for judging the art, contrast and scale before ordering."""
    d = pdf.open()
    p = d.new_page(width=210 * S, height=297 * S)

    def line(x, y, text, size=9, col=(0.1, 0.14, 0.18), font="hebo"):
        p.insert_text((x * S, y * S), text, fontsize=size, fontname=font, color=col)

    red = (0.84, 0.28, 0.05)
    line(15, 17, "SATOSHI MARINES      /      OPERATION GENESIS", 9, red)
    line(15, 28, "Genesis Battlefield", 23)
    line(142, 27, "A4     /     PRINT AT 100%", 10)
    for idx, (y, offset, x0, y0) in enumerate([(42, 3, 6, 124), (149, 24, 126, 356)]):
        line(
            15, y - 3, ("A     /     HASH FOUNDRY", "B     /     FROST RELAY")[idx], 10
        )
        line(157, y - 3, "180 x 94 mm sample", 9, font="helv")
        with pdf.open(files[idx]) as src:
            box = (
                pdf.Rect(x0 + offset, y0 + offset, x0 + offset + 180, y0 + offset + 94)
                * S
            )
            p.show_pdf_page(pdf.Rect(15, y, 195, y + 94) * S, src, 0, clip=box)
    p.draw_circle((32 * S, 267 * S), 16 * S, color=(0.15, 0.18, 0.23), width=1)
    line(25, 268, "32 mm", 11)
    line(56, 258, "Check the scale", 12, red)
    line(56, 265, "The line on the right should measure 50 mm.", 10, font="helv")
    line(56, 271, "Place a marine on the circle to check its base.", 10, font="helv")
    line(56, 277, "Check shadow detail and lettering in both scenes.", 10, font="helv")
    for x in range(145, 196, 5):
        p.draw_line(
            (x * S, 271 * S), (x * S, (267 if x % 10 == 5 else 269) * S), width=1
        )
    p.draw_line((145 * S, 271 * S), (195 * S, 271 * S), width=1)
    line(164, 264, "50 mm", 10)
    d.save(OUT / "Scale-test-A4.pdf", garbage=4, deflate=True)


if __name__ == "__main__":
    files = [face(s) for s in (0, 1)]
    proof(files)
    with ZipFile(OUT / "Genesis-Battlefield-Hayman.zip", "w", ZIP_DEFLATED) as pack:
        for f in files + [OUT / "Job-note.txt"]:
            pack.write(f, f.name)
