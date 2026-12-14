"""Diagrams and service bureau package for the second edition."""

from functools import partial
from zipfile import ZipFile, ZIP_DEFLATED
from subprocess import run
from guide import sheet, root, pages

page = partial(sheet, prefix="genesis")
page(
    1,
    "Cold Wallet II",
    "15 PARTS   /   104 × 72 × 63.4 MM",
    "parts",
    [
        (62, 422, 289, 578),
        (62, 850, 205, 799),
        (734, 480, 603, 380),
        (215, 129, 452, 238),
        (749, 94, 596, 139),
        (881, 907, 746, 813),
    ],
    [
        ("Prow", "Fit both rows of three lights low and forward."),
        (
            "Front skid",
            "Glue the flat back to the slope below",
            "the prow. Keep the steel edge at the top.",
        ),
        (
            "Deck",
            "Point the orange tab towards the nose.",
            "Match the stripe on the prow.",
        ),
        (
            "Crown",
            "Centre it on the pad at the angle shown.",
            "The end caps are a single solid decoration.",
        ),
        (
            "Dish",
            "Fit the stand to the smaller pad.",
            "Tilt the dish towards the front corner.",
        ),
        (
            "Side badges",
            "Dry-fit each badge in its shallow pocket.",
            "The four tabs sit outside the frame.",
        ),
    ],
    (
        "PRINT THE FULL KIT OR JUST THE CARRIER AND TRAY",
        "Use Genesis-MK3S.3mf for all 33 pieces or Cold-Wallet-II-MK3S.3mf for the 16-piece vehicle and tray print.",
    ),
)
page(
    2,
    "Closing the hull",
    "REAR VIEW   /   TWO LENGTHWISE HALVES",
    "rear-parts",
    [
        (280, 350, 440, 670),
        (903, 781, 786, 610),
        (740, 868, 590, 701),
        (840, 174, 604, 438),
        (420, 915, 600, 879),
    ],
    [
        (
            "Hull halves",
            "Join the centre faces on a level surface.",
            "Align the floor and both sloping ends.",
        ),
        (
            "Tracks",
            "Set both tracks level with the vents aft.",
            "Prop the hull floor 6 mm above the table",
            "while the glue sets.",
        ),
        (
            "Door panel",
            "Glue the single panel across the rear seam.",
            "The two closed doors share one backing.",
            "Paint the slits blue and the handles steel.",
        ),
        (
            "Date plate",
            "Centre one strip across the sloped header",
            "above the doors. Keep it in the hull colour.",
        ),
        (
            "Rear skid",
            "Glue it to the slope below the doors.",
            "Keep the steel edge uppermost.",
        ),
    ],
    (
        "CHECK THE CENTRE SEAM",
        "Let the hull joint set before fitting the panels. The vertical line between the two doors is moulded into the panel.",
    ),
)
page(
    3,
    "Sergeant Hal",
    "5 PIECES   /   32 MM BASE",
    "resin-parts",
    [
        (171, 155, 339, 233),
        (618, 96, 493, 238),
        (96, 594, 291, 499),
        (840, 235, 705, 470),
        (770, 843, 530, 701),
    ],
    [
        (
            "Pack and mantle",
            "These print together. Keep the locating",
            "peg free of paint.",
        ),
        (
            "Helmet",
            "Paint the lenses before seating the head.",
            "The round peg fits into the collar.",
        ),
        (
            "Arm A",
            "Feed a loose 1.5 mm brass rod through",
            "the fist and into the socket in the base.",
        ),
        (
            "Arm B",
            "Seat the shoulder against the flat joint.",
            "Support the pointing hand during cleanup.",
        ),
        (
            "Body",
            "Glue the arm at the shoulder only.",
            "Lift the pole out before the glue sets.",
        ),
    ],
    (
        "VAULT AND RELAY",
        "Vault carries the coffer. Relay holds the solid Gatling prop. Match the helmets to the engraved bases.",
    ),
)
run(["rsvg-convert", "-f", "pdf", "-o", root / "Genesis-II.pdf", *pages], check=True)
files = sorted((root / "resin").glob("*/*.stl"))
assert len(files) == 17
with ZipFile(root / "resin" / "Genesis-Squad-Heavy.zip", "w", ZIP_DEFLATED) as z:
    for path in files:
        z.write(path, path.parent.name + "-" + path.name)
