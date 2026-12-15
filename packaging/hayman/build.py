"""Make Size 5 artwork and inspection proofs from the supplier's 455 mm templates."""

from base64 import b64encode
from html import escape
from pathlib import Path
from subprocess import run

import pymupdf as pdf
import qrcode

GUIDE = "https://github.com/BenGWeeks/satoshi-marines/blob/main/Genesis-Guide-A5.pdf"

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
CACHE = ROOT / "cad/cache/hayman"
CACHE.mkdir(parents=True, exist_ok=True)
S = 72 / 25.4
ink = "#101219"
orange = "#fd7529"
ivory = "#f7dfba"
muted = "#c0b9b1"


def text(
    x, y, pt, value, col=ivory, space=0.4, anchor="middle", family="Lato", weight=900
):
    return f'<text x="{x}" y="{y}" font-family="{family}" font-weight="{weight}" font-size="{pt}" fill="{col}" text-anchor="{anchor}" letter-spacing="{space}">{escape(value)}</text>'


def rect(x, y, w, h, c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'


def line(x, y, x2, y2, colour=orange, w=0.45):
    return f'<path d="M{x} {y}L{x2} {y2}" fill="none" stroke="{colour}" stroke-width="{w}"/>'


def photo(path, x, y, w, h):
    data = b64encode((ROOT / path).read_bytes()).decode()
    mime = "image/jpeg" if path.endswith(".jpg") else "image/png"
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:{mime};base64,{data}"/>'


def title(x, y, k):
    return (
        f'<g transform="translate({x} {y}) scale({k})">'
        + text(
            0,
            1.1,
            16.0,
            "SATOSHI MARINES",
            "#853d21",
            0.3,
            family="DejaVu Serif",
            weight=700,
        )
        + text(
            0, 0, 16.0, "SATOSHI MARINES", ivory, 0.3, family="DejaVu Serif", weight=700
        )
        + "</g>"
    )


def frame(w, h, d):
    path = f"M{d + 6} {d}H{w - d - 6}l6 6V{h - d - 6}l-6 6H{d + 6}l-6 -6V{d + 6}Z"
    return (
        f'<path d="{path}" fill="none" stroke="#d5834c" stroke-width=".46"/>'
        + "".join(
            f'<circle cx="{x}" cy="{y}" r="1.1" fill="#af784c"/>'
            for x in (d + 4, w - d - 4)
            for y in (d + 4, h - d - 4)
        )
    )


def badge(x, y, k):
    return (
        f'<g transform="translate({x} {y}) scale({k})"><path d="M-15 -9L-10 -14H10L15 -9V9L10 14H-10L-15 9Z" fill="#ce4b13" stroke="#ffb365" stroke-width=".65"/>'
        + text(0.3, 4.2, 11.9, "XXI", ivory, 0.06)
        + "</g>"
    )


def stripes(x, y):
    return "".join(
        f'<path d="M{x + i * 4} {y}l2 -4h2l-2 4Z" fill="{orange}"/>' for i in range(3)
    )


def lid(w, h, compact=False):
    m = w / 2
    if compact:
        return (
            rect(0, 0, w, h, ink)
            + photo("packaging/genesis-weathered.png", 2, 10, 216, 144)
            + title(m, 20, 0.86)
            + text(m, 29, 4.9, "OPERATION GENESIS", orange, 2.4)
            + text(
                m,
                151,
                3.6,
                "THREE MARINES    /    ONE CARRIER    /    MK II",
                ivory,
                0.8,
            )
            + frame(w, h, 4)
        )
    return (
        rect(0, 0, w, h, ink)
        + photo("packaging/genesis-weathered.png", 6.15, 46, 254, 169.333)
        + frame(w, h, 6)
        + frame(w, h, 8)
        + text(m, 21, 4.2, "FIELD KIT     /     SERIES  01", orange, 1.4)
        + line(18, 19, 86, 19)
        + line(w - 86, 19, w - 18, 19)
        + title(m, 47, 1.086)
        + text(m, 63, 7.1, "OPERATION GENESIS", orange, 2.65)
        + line(18, 218, w - 18, 218)
        + badge(34, 239, 0.91)
        + text(57, 235, 7.8, "THE GENESIS SQUAD", ivory, 0.85, "start")
        + text(
            57,
            246,
            4.1,
            "3 MINIATURES     +     1 TRACKED CARRIER",
            muted,
            0.42,
            "start",
        )
        + text(w - 20, 235, 7.8, "MK II", orange, 0.95, "end")
        + text(w - 20, 246, 4.1, "MODEL KIT", ivory, 0.5, "end")
    )


def guide_code(x, y, size):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=4)
    qr.add_data(GUIDE)
    qr.make(fit=True)
    grid = qr.get_matrix()
    # Draw contiguous black runs as vectors. Preserve four clear modules all round.
    paths = []
    for j, row in enumerate(grid):
        start = None
        for i, on in enumerate(row + [False]):
            if on and start is None:
                start = i
            if not on and start is not None:
                paths.append(f"M{start} {j}H{i}v1H{start}Z")
                start = None
    return (
        rect(x, y, size, size, "#ffffff")
        + f'<path transform="translate({x} {y}) scale({size / len(grid)})" '
        + f'fill="#000000" d="{"".join(paths)}"/>'
    )


def base(w, h):
    s = (
        rect(0, 0, w, h, ink)
        + frame(w, h, 6)
        + text(16, 21, 4.3, "OPERATION GENESIS", orange, 0.98, "start")
        + text(w - 16, 21, 4.3, "ASSEMBLY  /  PAINTING", muted, 0.7, "end")
    )
    s += text(16, 38, 11, "Recover the Genesis Block", ivory, 0, "start") + line(
        16, 45, w - 16, 45
    )
    s += photo("battlefield/blackout-detail.jpg", 15, 52, 148, 91.76)
    s += text(16, 152, 3.6, "BLACKOUT   /   COLD WALLET II", orange, 0.32, "start")
    s += photo("battlefield/relay-squad.jpg", 168, 52, 78, 48.36)
    s += text(168, 108, 3.4, "FROST RELAY   /   THE SQUAD", orange, 0.22, "start")
    s += photo("renders/names.png", 168, 117.24, 78, 26.52)
    s += text(168, 152, 3.4, "ENGRAVED BASES   /   32 mm", orange, 0.22, "start")
    s += text(
        16, 162, 4.1, "Burning Ore shoulder pads and Night Sky armour on the optional double-sided battlefield.",
        muted, 0.08, "start", weight=500,
    ) + line(16, 169, w - 16, 169)
    for x, heading, lines in [
        (
            16,
            "COLD WALLET II",
            [
                "Build the carrier from 16 pieces.",
                "Paint the six lights warm white. Find",
                "the date above the rear doors.",
            ],
        ),
        (
            136,
            "THE SQUAD",
            [
                "Assemble Vault, Hal and Relay.",
                "Slide Hal’s flag onto the brass pole.",
                "Find the names under their bases.",
            ],
        ),
    ]:
        s += text(x, 182, 5.5, heading, orange, 0.5, "start")
        for i, v in enumerate(lines):
            s += text(x, 192 + i * 6, 4.3, v, ivory, 0.04, "start", weight=500)
    s += line(16, 214, w - 16, 214) + text(
        16, 225, 4.3, "MODELS SUPPLIED UNPAINTED", ivory, 0.55, "start"
    )
    s += text(
        16,
        234,
        3.75,
        "Small parts. Adult help needed for cutting and gluing. Paints and glue required.",
        muted,
        0,
        "start",
        weight=500,
    )
    s += text(
        16, 246, 3.45, "GITHUB.COM / BENGWEEKS / SATOSHI-MARINES", orange, 0.5, "start"
    )
    s += guide_code(215, 218, 30)
    s += text(210, 231, 3.5, "BUILD", ivory, 0.3, "end")
    s += text(210, 236, 3.5, "GUIDE", ivory, 0.3, "end")
    return s


def wall(w, k, top):
    y = 24.5
    s = rect(0, 0, w, 49, ink) + line(9, 5, w - 9, 5) + line(9, 44, w - 9, 44)
    if top:
        s += (
            badge(28, y, 0.91)
            + title(w / 2, 24, 0.625)
            + text(w / 2, 36, 4.1, "OPERATION GENESIS", orange, 1.65)
            + text(w - 27, 25, 6.3, "MK II", orange, 0.3)
            + stripes(w - 33, 35)
        )
    else:
        s += text(15, 21, 6, "SATOSHI MARINES", ivory, 0.95, "start") + text(
            15, 32, 4.1, "OPERATION GENESIS", orange, 0.98, "start"
        )
        s += text(
            w - 15,
            21,
            5,
            "COLD WALLET II" if k % 2 else "GENESIS SQUAD",
            ivory,
            0.55,
            "end",
        ) + text(
            w - 15,
            32,
            4,
            "TRACKED CARRIER" if k % 2 else "VAULT   /   HAL   /   RELAY",
            muted,
            0.32,
            "end",
        )
    # The base opens upwards. Its outside walls fold in the opposite
    # direction to the lid, so their type must face the outer edge.
    if not top:
        return f'<g transform="translate({w} 50.7) rotate(180)">{s}</g>'
    return s


def render(data, w, h, file):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">{data}</svg>'
    run(["rsvg-convert", "-f", "pdf", "-o", file], input=svg.encode(), check=True)


def wrap(part):
    template = pdf.open(CACHE / (part + ".pdf"))
    page = template[0]
    assert (
        abs(page.rect.width / S - 455) < 0.1 and abs(page.rect.height / S - 455) < 0.1
    )
    guides = page.get_drawings()
    dots = [
        g["rect"]
        for g in guides
        if g["type"] == "f"
        and abs(g["rect"].width / S - 3) < 0.02
        and abs(g["rect"].height / S - 3) < 0.02
    ]
    assert len(dots) == 5
    is_lid = part == "Lid"
    w = 266.3 if is_lid else 261.2
    off = (455 - w) / 2
    # Extend beyond every flap and corner tab. Leave the registration margins white.
    art = rect(19, off - 14, 417, w + 28, ink) + rect(off - 14, 19, w + 28, 417, ink)
    art += (
        f'<g transform="translate({off} {off})">'
        + (lid(w, w) if is_lid else base(w, w))
        + "</g>"
    )
    for i in range(4):
        art += (
            f'<g transform="rotate({i * 90} 227.5 227.5) translate({off} {off + w})">'
            + wall(w, i, is_lid)
            + "</g>"
        )
    src = CACHE / (part + "-art.pdf")
    render(art, 455, 455, src)
    doc = pdf.open(src)
    doc.set_metadata({"title": f"Satoshi Marines | Size 5 | {part} | Print"})
    out = doc[0]
    # Give the printer a defined source colour space for the RGB artwork.
    profile = Path("/usr/share/color/icc/ghostscript/srgb.icc").read_bytes()
    icc = doc.get_new_xref()
    doc.update_object(icc, "<< /N 3 /Alternate /DeviceRGB >>")
    doc.update_stream(icc, profile)
    resources = int(doc.xref_get_key(out.xref, "Resources")[1].split()[0])
    doc.xref_set_key(resources, "ColorSpace/DefaultRGB", f"[/ICCBased {icc} 0 R]")
    for r in dots:
        out.draw_circle((r.tl + r.br) / 2, r.width / 2, color=None, fill=(0, 0, 0))
    doc.save(OUT / (part + "-print.pdf"), garbage=4, deflate=True)
    # A pale backing makes the supplier's black template labels readable
    # on dark artwork. The registration dots and template stay in place.
    doc.set_metadata({"title": f"Satoshi Marines | Size 5 | {part} | Guides only"})
    for block in page.get_text("blocks"):
        area = pdf.Rect(block[:4])
        if area.x0 > 20 * S and area.y0 > 20 * S and area.y1 < 435 * S:
            out.draw_rect(
                area + (-2, -2, 2, 2), color=None, fill=(1, 1, 1), fill_opacity=0.8
            )
    out.show_pdf_page(out.rect, template, 0, overlay=True)
    doc.save(OUT / (part + "-guides.pdf"), garbage=4, deflate=True)


if __name__ == "__main__":
    for part in ("Lid", "Base"):
        wrap(part)
    render(lid(220, 160, True), 220, 160, OUT / "Custom-cover-proof.pdf")
