"""Produce a linked A5 order sheet from the UK supplier rows of the BOM."""

import re
from decimal import Decimal
from io import BytesIO
from pathlib import Path

import pymupdf as pdf
import qrcode
from army_painter import PAINTS, SWATCHES

ROOT = Path(__file__).resolve().parents[1]
BOM = (ROOT / "BOM.md").read_text()
SOURCE = "https://github.com/BenGWeeks/satoshi-marines/blob/main/BOM.md#army-painter-for-the-box-art"
OUT = ROOT / "Genesis-Paint-Shopping-A5.pdf"
ROWS = re.findall(
    r"^\| \[([^]]+)\]\((https://www\.thegamersemporium\.co\.uk/[^)]+)\) \| ((?:WP|TL)\d+) \| £([.\d]+) \|",
    BOM,
    re.MULTILINE,
)
assert len(ROWS) == 10
# Use the same screen approximations as the painting card.
USES = {
    "WP3098": "Shoulders, cloak, case, panels",
    "WP3013": "Armour and hull",
    "WP3001": "Joints and base rims",
    "WP3011": "Helmet, lights and symbols",
    "WP3193": "Tracks, dish and worn edges",
    "WP3186": "Trim, emblems and hubs",
    "WP3030": "Lenses and front windows",
}
EXTRAS = {
    "WP3175": ("A9B1B7", "If you need primer"),
    "WP3200": ("5E4934", "Optional shading"),
    "TL5044": (None, "Three brushes"),
}
ink = (0.09, 0.14, 0.20)
muted = (0.27, 0.34, 0.41)
orange = (0.89, 0.31, 0.06)
white = (1, 1, 1)
doc = pdf.open()
doc.set_metadata(
    {"title": "Satoshi Marines | Paint shopping list", "author": "Operation Genesis"}
)
page = doc.new_page(width=148 * 72 / 25.4, height=210 * 72 / 25.4)
fonts = {}
for weight in ("Regular", "Heavy"):
    path = f"/usr/share/fonts/truetype/lato/Lato-{weight}.ttf"
    page.insert_font(fontname=weight, fontfile=path)
    fonts[weight] = pdf.Font(fontfile=path)


def text(x, y, value, size=10, colour=ink, bold=False, right=False, limit=None):
    weight = "Heavy" if bold else "Regular"
    width = fonts[weight].text_length(value, fontsize=size)
    if right:
        x -= width
    assert x >= 20 and x + width <= (limit or 398), value
    page.insert_text((x, y), value, fontname=weight, fontsize=size, color=colour)


def link(box, url):
    page.insert_link({"kind": pdf.LINK_URI, "from": pdf.Rect(box), "uri": url})


def bar(y, title, caption):
    page.draw_rect((24, y, 395, y + 21), fill=ink, color=None)
    text(32, y + 14, title, 9, white, True)
    text(388, y + 14, caption, 9, (1, 0.72, 0.45), True, True)


page.draw_rect((24, 23, 34, 33), color=None, fill=orange)
text(41, 32, "SATOSHI MARINES    /    OPERATION GENESIS", 9, ink, True)
text(24, 62, "Paint shopping list", 23, ink, True)
text(24, 80, "The Gamers Emporium", 12, muted, True)
text(24, 95, "Tap a row to open the listing or scan for the full list.", 9.5, muted)
qr = qrcode.make(SOURCE, box_size=6, border=4)
png = BytesIO()
qr.save(png, format="PNG")
page.insert_image((315, 17, 395, 97), stream=png.getvalue())
link((315, 17, 395, 97), SOURCE)
bar(109, "THE ARMY PAINTER    /    WARPAINTS FANATIC", "1 × 18 ml each")
for i, (name, url, code, price) in enumerate(ROWS):
    y = 130 + 25 * i
    if i == 7:
        bar(y + 10, "EXTRAS", "Check your supplies first")
    if i >= 7:
        y += 31
    if code in PAINTS:
        assert name == PAINTS[code][0]
        chip, use = SWATCHES[name], USES[code]
    else:
        chip, use = EXTRAS[code]
    page.draw_rect((26, y + 8, 35, y + 17), color=muted, width=0.7)
    if chip:
        colour = tuple(v / 255 for v in bytes.fromhex(chip))
        page.draw_circle((48, y + 12.5), 5, fill=colour, color=muted, width=0.3)
    text(60, y + 16, name, 9.6, ink, True, limit=168)
    text(171, y + 16, code, 8.4, muted, limit=212)
    text(214, y + 16, use, 8.9, muted, limit=358)
    text(392, y + 16, "£" + price, 10, ink, True, True)
    page.draw_line((24, y + 25), (395, y + 25), color=(0.83, 0.86, 0.88), width=0.5)
    link((24, y, 395, y + 25), url)


def total(n):
    return sum(Decimal(row[3]) for row in ROWS[:n])


postage = Decimal(re.search(r"\[£([.\d]+) Royal Mail Tracked 48", BOM)[1])
text(24, 439, "Seven colours", 11, ink, True)
text(392, 439, f"£{total(7):.2f}", 12, ink, True, True)
text(24, 458, "Seven colours with primer", 10, muted)
text(392, 458, f"£{total(8):.2f}", 10, muted, False, True)
text(24, 477, "All ten items including brushes", 10, muted)
text(392, 477, f"£{total(10):.2f}", 10, muted, False, True)
page.draw_rect((24, 489, 395, 520), fill=(1, 0.935, 0.87), color=None)
text(32, 509, f"All ten with £{postage:g} Royal Mail Tracked 48", 11, ink, True)
text(388, 509, f"£{total(10) + postage:.2f}", 14, ink, True, True)
link((24, 489, 395, 520), "https://www.thegamersemporium.co.uk/delivery.irs")
text(
    24,
    541,
    "Colour dots are approximate. Test Burning Ore over Brainmatter Beige.",
    9.2,
    muted,
)
text(
    24,
    558,
    "UK prices checked on 15 December 2026. Check stock and postage at checkout.",
    9.2,
    muted,
)
doc.subset_fonts()
doc.save(OUT, garbage=4, deflate=True)
