"""Produce an eight-page A5 assembly guide, duplex A4 spreads and loose flag card."""

from html import escape
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from army_painter import SWATCHES
from banner import ROOT, face, strip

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


def sleeve_diagram():
    # The strip and finished face use the actual cut-out artwork. Enlarge the
    # tube and rod in the two detail views so the clearance remains visible.
    return (
        rect(0, 0, 130, 74, "#f5f3ee")
        + rect(72, 0, 58, 74, "#e8ecf0")
        + t(4, 6, 3.65, "A    Cut one complete strip", 900)
        + f'<g transform="translate(8.76 9) scale(1.2)">{strip(0, 0)}</g>'
        + t(36, 35, 3.35, "Keep the gold band attached.", 700, grey, "middle")
        + rect(4, 39, 64, 0.3, "#cac9c6")
        + t(4, 45, 3.65, "B    Wrap the band around the rod", 900)
        + t(4, 50, 2.9, "VIEW FROM ABOVE", 900, grey)
        + """<circle cx="16" cy="59" r="5.1" fill="url(#rod)" stroke="#875722" stroke-width=".35"/>
        <path d="M27 57.7 C23 57.7 23 51.8 16 51.8 A7.2 7.2 0 1 0 16 66.2 C23 66.2 23 60.3 27 60.3"
              fill="none" stroke="#b48348" stroke-width="1.45"/>
        <path d="M27 57.7H65 M27 60.3H65" stroke="#f26512" stroke-width="1.45"/>
        <path d="M30 59H64" stroke="#1b7886" stroke-width="1" stroke-dasharray="2 1"/>
        <path d="M46 55.8V57" stroke="#1b7886" stroke-width=".6"/>"""
        + t(46, 54.5, 3.3, "Glue the backs", 900, "#136572", "middle")
        + t(16, 71, 3.3, "No glue", 900, ink, "middle")
        + t(46, 66, 3.3, "Print faces out", 700, grey, "middle")
        + t(76, 6, 3.65, "C    Slide the dry flag on", 900)
        + f'<g transform="translate(89 12) scale(1.75)">{face(True)}</g>'
        + """<defs><linearGradient id="rod">
        <stop stop-color="#945721"/><stop offset=".4" stop-color="#ffdc8a"/>
        <stop offset="1" stop-color="#a2682e"/></linearGradient></defs>
        <path d="M81 12V41.75A5 2 0 0 0 91 41.75V12Z" fill="url(#rod)"/>
        <ellipse cx="86" cy="12" rx="5" ry="2" fill="#ffda93" stroke="#935b25" stroke-width=".3"/>
        <ellipse cx="86" cy="12" rx="4" ry="1.45" fill="#322315"/>
        <path d="M86 44V55" stroke="#68707e" stroke-width=".5" stroke-dasharray="1.2 1"/>
        <path d="M83 72V55A3 1.2 0 0 1 89 55V72Z" fill="url(#rod)"/>
        <ellipse cx="86" cy="55" rx="3" ry="1.2" fill="#ffe1a2" stroke="#915b28" stroke-width=".25"/>
        <path d="M76.6 32h2.2v14h2.2l-3.3 5.5-3.3-5.5h2.2Z" fill="#e35610"/>
        <path d="M89 42L95 48H99 M89 63H99" stroke="#414b59" fill="none" stroke-width=".45"/>"""
        + t(100, 49, 3.35, "Paper sleeve", 900)
        + t(100, 53.4, 3.12, "Open both ends", 400, grey)
        + t(100, 64, 3.35, "Brass pole", 900)
        + t(100, 68.4, 3.12, "1.5 mm across", 400, grey)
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
                "Glue the white backs together. Keep both ends of the tube open.",
                "When dry, slide the flag off and on. Pinch the sleeve if it slips.",
                "Slide the pole through the fist into the base. Leave both unglued.",
            ],
            6.6,
        )
        + foot("See the sleeve diagram on page 6 of the construction guide.")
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
            "Carrier   /   16 pieces on the larger frame",
            "Hull pair, tracks, badges, prow, deck, split crown, stand, dish and trim.",
        )
        + row(
            108,
            "B",
            "Squad   /   17 pieces",
            "Each figure has a body with base, helmet, pack and two arms.",
        )
        + lines(
            119,
            [
                "Vault carries a case. Relay carries the solid Gatling prop.",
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
                "Clip the tabs and trim off supports. Clean and cure any resin parts.",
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
                    "Hull halves",
                    "Join the centre faces on a level surface. Align the floor and slopes.",
                ),
                (
                    "Tracks",
                    "Set both tracks level, vents aft. Prop the hull floor 6 mm above the table.",
                ),
                (
                    "Door panel",
                    "Glue the single panel with both doors across the rear seam.",
                ),
                (
                    "Date plate",
                    "Centre the strip across the sloping header above the doors.",
                ),
                (
                    "Rear skid",
                    "Glue it to the slope below the doors with the steel edge uppermost.",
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
                    "Front skid",
                    "Glue it to the slope below the prow with the steel edge uppermost.",
                ),
                (
                    "Deck",
                    "Face the tab towards the nose. Line up the stripe with the prow.",
                ),
                (
                    "Crown",
                    "Join A and B first. Centre the pair on the large pad at 12°.",
                ),
                (
                    "Dish",
                    "Fit the stand on the small pad. Rest the dish against the sloped face.",
                ),
                (
                    "Badges",
                    "Test each plaque in its recess before gluing. Keep the four tabs outside.",
                ),
            ],
            "Each marine stands on a 32 mm base. Look underneath for the name.",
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
        + f'<g transform="translate(9 29)">{sleeve_diagram()}</g>'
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
            "Make a paper sleeve as shown above",
            "Glue only the white backs of the flag faces. Once dry, slide the flag off.",
        )
        + row(
            181,
            "4",
            "Seat the pole in the fist and base without glue",
            "Slide the sleeve over the top, leaving 1 mm of brass above the flag.",
        )
        + foot(
            "If the flag slips down, slide it off and gently pinch the sleeve to tighten it."
        ),
        head("07", "SQUAD    /    ESCORT", "Vault and Relay")
        + '<image x="9" y="29" width="88" height="64" xlink:href="resin.png"/>'
        + '<image x="99" y="29" width="40" height="64" xlink:href="relay-heavy.png"/>'
        + t(9, 94, 3.4, "RELAY    /    HAL    /    VAULT", 900, orange)
        + t(139, 94, 3.4, "RELAY   /   HEAVY", 900, orange, "end")
        + row(
            113,
            "1",
            "Start with the body",
            "Match each helmet and pack to its base. Relay has the tall aerial.",
        )
        + row(
            129,
            "2",
            "Vault   /   coffer",
            "Place the case between the hands. Test both arm pegs at the same time.",
        )
        + lines(
            140, ["When the case sits square, glue the shoulders and hand contacts."]
        )
        + row(
            152,
            "3",
            "Relay   /   Gatling prop",
            "Check both hands together before gluing. See the pose at top right.",
        )
        + row(
            168,
            "4",
            "Paint details",
            "Paint the end faces matte black on Relay and the carrier.",
        )
        + lines(
            179,
            ["Pick out the shoulder badges and helmet lenses before final assembly."],
        )
        + foot("Hold the base when moving the model to protect the aerial."),
        head("08", "FINISHING", "Paint and pack")
        + img("deck", 30, 89)
        + t(9, 129, 4.2, "THE ARMY PAINTER    /    WARPAINTS FANATIC", 900)
        + "".join(
            rect(9 + 18.8 * i, 134, 17, 6, "#" + SWATCHES[name])
            for i, name in enumerate(
                (
                    "Night Sky",
                    "Matt Black",
                    "Brainmatter Beige",
                    "Burning Ore",
                    "True Brass",
                    "Gun Metal",
                    "Bright Sapphire",
                )
            )
        )
        + lines(
            150,
            [
                "Use Night Sky on the armour and Matt Black on the joints and rims.",
                "Apply Brainmatter Beige under two thin coats of Burning Ore on the",
                "shoulder pads, cloak, case and side panels. Leave the raised marks,",
                "Hal’s helmet and lights beige. Add True Brass trim, drybrush tracks",
                "with Gun Metal and finish the lenses and windows in Bright Sapphire.",
            ],
        )
        + lines(
            179,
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
    diagram = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="888" '
        f'viewBox="0 0 130 74" font-family="Lato">{sleeve_diagram()}</svg>'
    )
    run(
        ["rsvg-convert", "-o", ROOT / "renders" / "flag-sleeve.png"],
        input=diagram.encode(),
        check=True,
    )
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
