"""Diagrams and service bureau package for the second edition."""

from functools import partial
from zipfile import ZipFile, ZIP_DEFLATED
from subprocess import run
from guide import sheet, root, pages

page = partial(sheet, prefix="genesis")
page(
    1,
    "Cold Wallet II",
    "11 PARTS   /   104 × 72 × 63.4 MM",
    "parts",
    [
        (62, 422, 289, 578),
        (399, 684, 582, 567),
        (734, 480, 603, 380),
        (215, 129, 452, 238),
        (749, 94, 596, 139),
        (881, 907, 746, 813),
    ],
    [
        ("Prow", "Fit the headlights low on the front slope."),
        (
            "Hull",
            "Join the two halves as shown on page 2.",
            "Keep their flat sides against the tracks.",
        ),
        (
            "Deck",
            "Point the orange tab towards the nose.",
            "Match the stripe on the prow.",
        ),
        (
            "Crown",
            "Centre the flat underside on the large pad.",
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
        "PRINT THE VEHICLE AND TRAY TOGETHER",
        "Open Cold-Wallet-II-MK3S.3mf as a project. Remove the brim and test the joints before painting or gluing.",
    ),
)
page(
    2,
    "Closing the hull",
    "REAR VIEW   /   TWO LENGTHWISE HALVES",
    "rear-parts",
    [
        (279, 333, 423, 684),
        (593, 390, 641, 651),
        (571, 925, 624, 732),
        (878, 809, 801, 686),
        (835, 117, 638, 305),
    ],
    [
        (
            "Near half",
            "The left door is part of the hull.",
            "The broad outer wall prints face down.",
        ),
        (
            "Far half",
            "The right door mirrors the left.",
            "Match the centre edges on a flat surface.",
        ),
        (
            "Fixed doors",
            "Paint the slits blue and the handles steel.",
            "Wash the door edges with dark paint.",
            "Keep the date in the hull colour.",
        ),
        (
            "Track backs",
            "Rest the tracks level and prop the hull",
            "floor 6 mm above the table as the glue sets.",
        ),
        (
            "Dish mount",
            "The stand and dish print separately.",
            "Set the flat back of the dish against the",
            "sloping top of the stand.",
        ),
    ],
    (
        "CHECK THE CENTRE SEAM",
        "Line up the sills below the doors before gluing the hull halves. The centre seam forms the gap between the closed doors.",
    ),
)
page(
    3,
    "Sergeant Hal",
    "5 RESIN PIECES   /   32 MM BASE",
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
            "The closed fist goes on the left as viewed",
            "from the front. Highlight the raised badge.",
        ),
        (
            "Arm B",
            "Seat the shoulder against the flat joint.",
            "Support the pointing hand during cleanup.",
        ),
        (
            "Body",
            "The torso, legs, rubble and base are one",
            "piece. Dry-fit all four joints before gluing.",
        ),
    ],
    (
        "VAULT AND RELAY",
        "Vault carries the coffer in both sets. In the Heavy set, Relay holds the fixed Gatling prop. Dry-fit the hands before gluing.",
    ),
)
run(["rsvg-convert", "-f", "pdf", "-o", root / "Genesis-II.pdf", *pages], check=True)
files = sorted((root / "resin").glob("*/*.stl"))
assert len(files) == 16
standard = {path.parent.name + "-" + path.name: path for path in files}
heavy = standard.copy()
for side in ("A", "B"):
    heavy[f"Relay-Arm-{side}.stl"] = standard[f"Vault-Arm-{side}.stl"]
heavy["Relay-Gatling.stl"] = root / "resin" / "options" / "Relay" / "Gatling.stl"
for edition, members in (("Genesis-Squad", standard), ("Genesis-Squad-Heavy", heavy)):
    with ZipFile(root / "resin" / (edition + ".zip"), "w", ZIP_DEFLATED) as z:
        for name, path in members.items():
            z.write(path, name)
