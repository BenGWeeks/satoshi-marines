"""Produce an eight-page A5 assembly guide, duplex A4 spreads and loose flag card."""

from html import escape
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from banner import ROOT, strip

ink = "#1b2230"
orange = "#e35610"
grey = "#414b59"


def t(x, y, size, value, weight=400, colour=ink, anchor="start"):
    return f'<text x="{x}" y="{y}" font-weight="{weight}" font-size="{size}" fill="{colour}" text-anchor="{anchor}">{escape(value)}</text>'


def rect(x, y, w, h, c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'


def img(name, y, h):
    return f'<image x="9" y="{y}" width="130" height="{h}" xlink:href="{name}.png"/>'


def head(n, category, title):
    return (
        rect(9, 9, 4, 4, orange)
        + t(16, 12.35, 3.4, "SATOSHI MARINES   /   " + category, 900)
        + t(139, 12.35, 3.6, n, 900, orange, "end")
        + t(9, 24.8, 8.25, title, 900)
    )


def foot(tip):
    return rect(9, 190, 130, 0.5, orange) + t(9, 197, 3.35, tip, 700, grey)


def lines(y, items, step=5.4, x=9):
    return "".join(
        t(x, y + i * step, 3.8, text, 400, grey) for i, text in enumerate(items)
    )


def row(y, num, title, description):
    return (
        rect(9, y - 3.8, 6, 5.4, ink)
        + t(12, y + 0.1, 3.4, num, 900, "white", "middle")
        + t(18, y, 3.95, title, 900)
        + t(18, y + 5.1, 3.62, description, 400, grey)
    )


def detail(n, category, title, page, items, tip):
    # Reuse the CAD view and its numbered points from the full-size sheets.
    svg = (ROOT / "renders" / f"genesis-{page}.svg").read_text()
    picture = svg[svg.index("<image") : svg.index('<circle cx="213"')]
    group = (
        f'<g transform="translate(9 29) scale(.6701) translate(-10 -35)">{picture}</g>'
    )
    return (
        head(str(n).zfill(2), category, title)
        + group
        + "".join(
            row(123 + i * (58 / (len(items) - 1)), str(i + 1), a, b)
            for i, (a, b) in enumerate(items)
        )
        + foot(tip)
    )


def flagcard():
    return (
        head("01 / 01", "CUT-OUT SHEET", "The Genesis standard")
        + lines(
            35,
            [
                "Print one side at actual size on 80–100 gsm paper. Check the scale",
                "before cutting. Each strip makes one double-sided flag.",
            ],
        )
        + t(9, 55, 4, "01    /    GENESIS ORANGE", 900)
        + t(79, 55, 4, "02    /    NIGHT WATCH", 900)
        + "".join(strip(x, y, i == 1) for i, x in enumerate((17, 87)) for y in (63, 91))
        + t(9, 121, 4, "03    /    CUT ONE 60 MM POLE", 900)
        + rect(9, 129, 60, 0.35, ink)
        + rect(9, 127, 0.25, 4, ink)
        + rect(68.75, 127, 0.25, 4, ink)
        + rect(107, 128.4, 20, 1.5, ink)
        + t(117, 135, 3.3, "20 mm check", 700, grey, "middle")
        + lines(
            145,
            [
                "Have an adult cut a 1.5 mm solid brass rod and smooth both ends.",
                "Cut around one whole strip. Keep the gold centre attached.",
                "Wrap the gold band around the pole, 1 mm down from the top.",
                "Curve each panel over a pencil. Keep the gold sleeve free of glue.",
                "Glue the panels together. Hold the wave as the glue dries.",
                "When dry, slide the flag off and on. Pinch the sleeve if it slips.",
                "Slide the pole through the fist into the base. Leave both unglued.",
            ],
            6.6,
        )
        + foot(
            "SERGEANT HAL    /    Keep one spare in the box. Store the standard flat."
        )
    )


def book():
    return [
        rect(9, 9, 130, 39, ink)
        + rect(9, 9, 3, 39, orange)
        + t(17, 19, 4, "SATOSHI MARINES     /     MK II", 900, "#ff903e")
        + t(16, 33, 10.7, "Operation Genesis", 900, "#fff0d6")
        + t(17, 42, 4.3, "CONSTRUCTION GUIDE", 700, "white")
        + img("outpost", 52, 89)
        + t(9, 153, 6.2, "Cold Wallet II and the Genesis squad", 900)
        + lines(
            164,
            [
                "Build the carrier, assemble three marines and raise the standard.",
                "The numbered drawings show the parts before they come together.",
            ],
        )
        + foot("01    /    SATOSHI MARINES    •    GENESIS II"),
        head("02", "INVENTORY", "Before you start")
        + img("names", 30, 44)
        + t(9, 82, 4, "MATCH THE ENGRAVED BASES TO THE PARTS", 900, orange)
        + row(
            92,
            "A",
            "Carrier   /   11 pieces and one separate tray",
            "Two hull halves, two tracks, two badges, prow, deck, crown, stand and dish.",
        )
        + row(
            108,
            "B",
            "Squad   /   16 pieces, or 17 for the Heavy set",
            "Each figure has a body with base, helmet, pack and two arms.",
        )
        + lines(
            119,
            [
                "Vault also carries a case. The Heavy set adds one prop for Relay.",
                "Keep the parts for each character together.",
            ],
        )
        + row(
            139,
            "C",
            "Standard   /   optional",
            "One 1.5 mm brass rod, a paper flag from the loose sheet and paper glue.",
        )
        + row(
            156,
            "D",
            "Tools and adhesive",
            "Use fine snips, a small file and glue suitable for your printed materials.",
        )
        + lines(
            169,
            [
                "Remove the brim from the carrier parts. Use cleaned, cured resin parts.",
                "Try every joint without glue first. Keep paint off all mating faces.",
                "An adult should handle cutting, filing and instant glue.",
            ],
        )
        + foot("Small parts. Protect the pointing hand, aerial and dish as you work."),
        detail(
            3,
            "CARRIER    /    REAR",
            "Join the hull",
            2,
            [
                (
                    "Near half",
                    "Place the rear doors towards you. The left door is part of this half.",
                ),
                (
                    "Far half",
                    "Match the sills and join the centre faces on a level surface.",
                ),
                (
                    "Fixed doors",
                    "The seam between the handles forms the door gap. Leave it visible.",
                ),
                (
                    "Tracks",
                    "Set both tracks level, vents aft. Prop the hull floor 6 mm above the table.",
                ),
                (
                    "Dish mount",
                    "Set the dish aside for now. Fit the stand after the deck on page 4.",
                ),
            ],
            "Check that both tracks touch the table before the glue sets.",
        ),
        detail(
            4,
            "CARRIER    /    FRONT",
            "Finish the carrier",
            1,
            [
                (
                    "Prow",
                    "Face both banks of three headlights forward at the lower edge.",
                ),
                (
                    "Hull",
                    "Check the join behind the prow and the alignment of the tracks.",
                ),
                (
                    "Deck",
                    "Face the tab towards the nose. Line up the stripe with the prow.",
                ),
                ("Crown", "Centre it on the large pad, turned 12° as shown."),
                (
                    "Dish",
                    "Fit the stand on the small pad. Rest the dish against the sloped face.",
                ),
                (
                    "Badges",
                    "Test each plaque in its recess before gluing. Keep the four tabs outside.",
                ),
            ],
            "The three-seat tray stays separate. Each 32 mm base lifts out for play.",
        ),
        detail(
            5,
            "SQUAD    /    COMMAND",
            "Sergeant Hal",
            3,
            [
                (
                    "Pack and mantle",
                    "Fit the pack peg into the back. Check the mantle clears the base.",
                ),
                ("Helmet", "Paint the lenses and seat the helmet in the collar."),
                (
                    "Arm A   /   closed fist",
                    "On your left, align the fist with the base using the bare pole on page 6.",
                ),
                (
                    "Arm B   /   pointing hand",
                    "Seat the shoulder flat. Hold the shoulder while the glue sets.",
                ),
                (
                    "Body",
                    "The torso, legs and base form one piece. Keep the socket by the foot clear.",
                ),
            ],
            "Glue the shoulder joint only when the pole slides through freely.",
        ),
        head("06", "SQUAD    /    STANDARD", "Raise the flag")
        + img("squad-heavy", 29, 71.5)
        + t(
            9,
            111,
            4,
            "BRASS ROD     /     1.5 MM DIAMETER     /     ACTUAL LENGTH",
            900,
        )
        + rect(9, 117, 60, 1.5, "#b18342")
        + t(73, 119, 3.65, "60 mm", 900)
        + row(
            130,
            "1",
            "Prepare the pole",
            "Ask an adult to cut it to length and smooth both ends. Check with a ruler.",
        )
        + row(
            145,
            "2",
            "Align the fist",
            "Slide the bare pole through the fist into the blind socket beside the boot.",
        )
        + lines(
            155,
            [
                "Glue the shoulder. Steady the arm and lift the pole out before the glue sets."
            ],
        )
        + row(
            166,
            "3",
            "Wrap one flag from the loose sheet",
            "Glue the panels together. Leave the gold sleeve free to slide on the pole.",
        )
        + row(
            181,
            "4",
            "Slide the dry standard into place",
            "Leave the fist and base unglued. Lift the standard out for transport.",
        )
        + foot("Swap colours by sliding the paper sleeve off the top of the pole."),
        head("07", "SQUAD    /    ESCORT", "Vault and Relay")
        + img("resin", 29, 64)
        + t(9, 101, 3.6, "VAULT    /    LEFT", 900, orange)
        + t(139, 101, 3.6, "RELAY    /    RIGHT", 900, orange, "end")
        + row(
            113,
            "1",
            "Start with the body",
            "Match each helmet and pack to its base. Relay has the tall aerial.",
        )
        + row(
            129,
            "2",
            "Vault   /   both editions",
            "Place the case between the hands. Test both arm pegs at the same time.",
        )
        + lines(
            140, ["When the case sits square, glue the shoulders and hand contacts."]
        )
        + row(
            152,
            "3",
            "Relay   /   original edition",
            "Use the two arms labelled Relay. Leave the hands free as shown above.",
        )
        + row(
            168,
            "4",
            "Relay   /   Heavy edition",
            "Use the second pair of carrying arms and the single solid display prop.",
        )
        + lines(
            179, ["Check both hands together before gluing. See the pose on page 6."]
        )
        + foot(
            "Keep the aerial clear when turning the model over or placing it in the tray."
        ),
        head("08", "FINISHING", "Paint and pack")
        + img("deck", 30, 89)
        + t(9, 129, 4.2, "FIELD COLOURS", 900)
        + "".join(
            rect(9 + 26 * i, 134, 24, 6, c)
            for i, c in enumerate(
                ["#303846", "#b48759", "#ff6608", "#ffe5bb", "#428caf"]
            )
        )
        + lines(
            150,
            [
                "Start with charcoal armour. Pick out edges in brass, then add orange",
                "stripes, an ivory helmet for Hal and blue lenses. A dark wash helps",
                "the doors stand out. Leave the tiny date above them in the hull colour.",
            ],
        )
        + lines(
            173,
            [
                "Let the finish dry. Lift out the flag, wrap each figure and support the",
                "carrier from below. Keep padding clear of the aerial and the dish.",
            ],
        )
        + foot("SATOSHI MARINES     /     github.com/BenGWeeks/satoshi-marines"),
    ]


def pdf(pages, target, width=148):
    with TemporaryDirectory(dir=ROOT / "renders") as tmp:
        paths = []
        for n, body in enumerate(pages):
            # librsvg resolves relative references inside the SVG's directory.
            path = Path(tmp) / f"{n}.svg"
            for image in (ROOT / "renders").glob("*.png"):
                if f'"{image.name}"' in body:
                    from base64 import b64encode

                    body = body.replace(
                        f'"{image.name}"',
                        '"data:image/png;base64,'
                        + b64encode(image.read_bytes()).decode()
                        + '"',
                    )
            path.write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}mm" height="210mm" viewBox="0 0 {width} 210" font-family="Lato">{body}</svg>'
            )
            paths.append(path)
        run(["rsvg-convert", "-f", "pdf", "-o", target, *paths], check=True)


if __name__ == "__main__":
    pages = book()
    pdf(pages, ROOT / "Genesis-Guide-A5.pdf")
    spreads = [
        f'<g transform="translate(.25 0)">{pages[left - 1]}</g><g transform="translate(148.75 0)">{pages[right - 1]}</g>'
        for left, right in [(8, 1), (2, 7), (6, 3), (4, 5)]
    ]
    pdf(spreads, ROOT / "Genesis-Booklet-A4.pdf", 297)
    pdf(
        [
            f'<g transform="translate(.25 0)">{flagcard()}</g><g transform="translate(148.75 0)">{flagcard()}</g>'
            + rect(148.4, 5, 0.2, 200, "#bbbbbb")
        ],
        ROOT / "resin" / "Genesis-Banner.pdf",
        297,
    )
