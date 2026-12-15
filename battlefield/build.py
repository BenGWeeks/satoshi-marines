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
NODES = [(61, 175), (291, 132), (439, 325), (197, 409)]
SIDES = [("blackout", "BLACKOUT"), ("relay", "FROST RELAY")]
# Coordinates measured on the 508 mm ground images, relative to the 500 mm artwork.
MARKS = [(87.15, 353.1, 11), (451.1, 410.5, 11)]
SERIAL = [(87.15, 379, 0), (36, 26, 0)]


def label(x, y, size, value, color, family="IBM Plex Mono", tracking=0):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{family}" font-size="{size}" font-weight="900" fill="{color}" letter-spacing="{tracking}">{value}</text>'


def ring(r, w, color, extra=""):
    return f'<circle r="{r}" stroke="{color}" stroke-width="{w}" fill="none" {extra}/>'


def worn_paint(seed, x, y, angle, colour, alpha, paint, width=24):
    """Clip flecks out of the paint, revealing the terrain beneath it."""
    rng = Random(seed)
    half = width
    holes = [f"M{-half} {-half}h{2 * half}v{2 * half}h{-2 * half}Z"]
    for _ in range(round(0.8 * width**2)):
        a, b = (rng.uniform(-half + 0.6, half - 0.6) for _ in range(2))
        length = rng.uniform(0.14, 1.7)
        drop = rng.uniform(0.1, 0.7)
        holes.append(f"M{a:.2f} {b:.2f}l{length:.2f} -.23 -.19 {drop:.2f}Z")
    return f"""<g transform="translate({x} {y}) rotate({angle})">
    <defs><clipPath id="wear{seed}"><path clip-rule="evenodd" d="{"".join(holes)}"/></clipPath></defs>
    <g clip-path="url(#wear{seed})" opacity="{alpha}" fill="{colour}">{paint}</g></g>"""


def pad(x, y, i, ice):
    """A dry, broken paint ring. A 32 mm base leaves a narrow gap to the paint."""
    assert min(x, y, 500 - x, 500 - y, abs(250 - x), abs(250 - y)) > 30
    colour = "#a14d1c" if ice else "#e5a340"
    strokes = ring(19, 2.55, colour, 'stroke-dasharray="10.4 4.5226"')
    digits = label(0, 4, 11.6, f"0{i}", colour, "IBM Plex Sans Condensed", 0.45)
    return worn_paint(210 + i, x, y, 0, colour, 0.60 if ice else 0.68, strokes + digits)


def access_mark(x, y, angle, ice):
    # The street and ice apron share the date moulded above the carrier doors.
    colour = "#c4824c" if ice else "#ed983c"
    mark = label(0, 3.5, 11.5, "₿", colour, "DejaVu Sans")
    for i in range(21):
        mark += f'<path transform="rotate({360 * i / 21:.3f})" d="M-.34-9.4h.68v1.6h-.68Z"/>'
    return worn_paint(109, x, y, angle, colour, 0.76, mark, 11)


def markings(side):
    assert len(set(NODES)) == 4
    for x, y in NODES:
        assert all(hypot(x - a, y - b) > 70 for a, b in NODES if (a, b) != (x, y))
    art = [pad(x, y, i, side) for i, (x, y) in enumerate(NODES, 1)]
    x, y, angle = MARKS[side]
    art.append(access_mark(x, y, angle, side))
    a, b, turn = SERIAL[side]
    col = "#f7efe2" if side else "#e9b775"
    mark = label(0, 1.2, 3.7, "03·01·2009", col, tracking=0.33)
    art.append(worn_paint(2009, a, b, turn, col, 0.72, mark, 16))
    return "".join(art)


def face(side):
    key, title = SIDES[side]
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
    file = OUT / ("B-Frost-Relay.pdf" if side else "A-Blackout.pdf")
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
    for idx, (y, offset, x0, y0) in enumerate([(42, 3, 10, 324), (149, 24, 316, 379)]):
        line(15, y - 3, ("A     /     BLACKOUT", "B     /     FROST RELAY")[idx], 10)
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
