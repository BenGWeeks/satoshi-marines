# Satoshi Marines — Operation Genesis

![The Cold Wallet and three marines at the outpost, rendered from the model geometry](renders/outpost.png)

[MK3S+ tank and tray](carrier-ii/Cold-Wallet-II-MK3S.3mf) · [Multipart miniatures](resin/) · [Illustrated Mk II guide](Genesis-II.pdf) · [Where to print the box](#where-to-print-the-box)

## Cold Wallet II and the multipart squad

The figures and vehicle are modelled in millimetres. The scene shows a suggested paint scheme. The landscape is scenery for the render. All fits and print estimates are digital checks. This version is awaiting a physical test.

### Print the tank on a Prusa MK3S+

Open the [3MF as a project](carrier-ii/Cold-Wallet-II-MK3S.3mf) at 100%. Its 12 pieces are the 11 tank parts and the squad tray. PrusaSlicer 2.9.4 estimates **10 h 3 min and 96 g of PLA** in normal mode. The project uses a 0.4 mm nozzle, a 0.20 mm first layer, 0.15 mm layers after that, two perimeters, 10% infill, a 3 mm brim and no generated supports. The brim helps the upright crown and the dish stand adhere. Remove it before dry-fitting.

[Assembled tank](renders/deck.png) · [Exploded front view](renders/parts.png) · [Exploded rear view](renders/rear-parts.png) · [Lower front](renders/chin.png) · [Rear doors](renders/rear.png)

- The [two hull halves](carrier-ii/Split-hull.sc) print on the flat sides hidden by the tracks. Join them down the centre, aligning the door sills and the two vertical edges between the handles. Each closed rear door is moulded into its hull half, including the hinges, handle and four louvres. The doors stay fixed. A dark wash around the door edges helps define the seam.
- Set the floor 6 mm above the table with both tracks level. Install the side pieces with their vents towards the back. The two new tracks have 0.60 mm deep pockets for the 22 × 18 mm plaques. Allow 0.25 mm per side. Dry-fit and clear any first-layer lip before gluing. Leave the contact faces unpainted.
- Fit the [original prow](stl/Prow.stl) with its lights low and the deck with its orange mark forward. Centre the one-piece decorative crown on the large pad and the dish stand on the small one. The two blue end caps are solid. The [original tray](stl/Tray.stl) is unchanged. All other individual files are in [carrier-ii](carrier-ii/).
- [SolidCraft assembly](carrier-ii/Cold-Wallet-II.sc) and [STEP](carrier-ii/Cold-Wallet-II.step) contain 11 closed solids. The assembly is a STEP import. Use [Split-hull.sc](carrier-ii/Split-hull.sc) for the editable hull features.

<details>
<summary>Find the Bitcoin references</summary>

Look above the two doors for the small **03·01 2009** mark. Leave it in the hull colour for a subtle finish. The date comes from the [newspaper headline recorded in the genesis block](https://github.com/bitcoin/bitcoin/blob/master/src/kernel/chainparams.cpp). Count the dish rivets and compare them with the Roman numerals on the tracks. Both point to 21. The ten front slots and eight rear louvres make another pair of clues.

</details>

### Print the figures in resin

![Relay with the rotary cannon, Hal pointing and Vault carrying the case](renders/squad-heavy.png)

[Heavy squad · 17 parts](resin/Genesis-Squad-Heavy.zip) · [Original squad · 16 parts](resin/Genesis-Squad.zip) · [Original poses](renders/resin.png) · [Exploded Hal](renders/resin-parts.png) · [Studio view with the carrier](renders/resin-kit.png)

| Figure | Parts | Height including base |
|---|---|---|
| [Vault](resin/Vault/) | Body, head, pack, two arms and the Bitcoin coffer | 40.28 mm |
| [Sergeant Hal](resin/Hal/) | Body, head, pack with cape and two arms | 40.28 mm |
| [Relay](resin/Relay/) | Body, head, pack with aerial, two arms and optional rotary cannon | 44.64 mm |

Each body includes the 32 mm base, legs and torso. Each arm includes its shoulder guard and raised ₿. Looking at the front of the figure, Arm A goes on the left of the picture. Dry-fit both of Vault’s arms with the case between the hands before gluing. The round locating pegs have 0.18 mm nominal radial clearance and 0.25 mm depth allowance. They are glue joints. Keep paint out of the sockets.

The STLs share their assembly coordinates. Give a print service the individual parts at 100% in millimetres and ask for detailed resin printing with orientation and supports prepared by the service. Protect the pointing finger, aerial and faces. [Foundation.sc](resin/Foundation.sc) is the SolidCraft base. The sculpted figures are generated as meshes by [resin.py](cad/resin.py).

#### Relay with the rotary cannon

[Close-up of Relay](renders/relay-heavy.png) · [Heavy squad ZIP](resin/Genesis-Squad-Heavy.zip) · [Solid miniature prop only](resin/options/Relay/Gatling.stl)

Vault keeps the case in both editions. The **Heavy** ZIP includes the case, the fixed Gatling prop and separate pairs of carrying arms for Vault and Relay. Print every file once, including the two identical pairs of arms. For a conversion from loose parts, print another pair of [Vault’s arms](resin/Vault/) for Relay along with the prop. Keep Relay’s orange helmet, body and aerial pack. Dry-fit the hands before gluing.

The prop extends about 21 mm beyond Relay’s base. Leave room in front of the figure when packing it. This version has been checked digitally and still needs a physical test.

## Where to print the box

For a single UK gift, start with the rigid game box if you want a separate lift-off lid. These options were checked on 13 December 2026. Confirm delivery to your postcode before paying, especially for Christmas.

| Supplier | Best use | What to request |
|---|---|---|
| [Hayman Creative, Nottingham](https://www.haymancreative.co.uk/custom-game-board-printing/custom_game_board_printing.php) | Closest to a retail game box | In the game box section, request one custom rigid greyboard lid and base with a matt laminated wrap. Ask for **220 × 160 × 80 mm usable inside**, supplied assembled. The listed £30 custom-size origination charge is extra. Their standard 38 and 50 mm depths are too shallow for the assembled vehicle. |
| [The Card Zoo medium size example](https://thecardzoo.com/our-photo-cake-rings-personalised-wedding-day-keepsake-hamper-gift-memory-box/) | Folding cardboard gift box with a magnetic lid | The medium measures 235 × 170 × 100 mm outside and 220 × 160 × 95 mm inside. The example is £17.95 and uses a wedding design. [Ask first](https://thecardzoo.com/contact-us/) whether they can replace the whole lid design with [our PNG](Satoshi-Marines-Medium.png) and omit the bow. Full-lid custom printing is unconfirmed. Expect to fold it into shape. |
| [Packly online printing](https://www.pack.ly/en/print-boxes) | Online quote and 3D preview for one box | Configure a lid-and-bottom box, confirm the inside measurements and [use their dieline and preview](https://www.pack.ly/en/help-center/post/how-does-packly-work). Choose the board and check whether assembly is required. Their fastest advertised production time of 48 hours excludes transit. |

**Packing check.** The assembled Mk II is about 104 × 72 × 63.4 mm. At 80 mm inside depth, allow about 8 mm of padding above and below. Pack the 126 × 46 mm tray alongside the carrier with the figures supported individually. Avoid loading the dish or aerial. Check the actual foam layout before cutting. The [medium PNG](Satoshi-Marines-Medium.png) is a lid image at 1645 × 1190 pixels. Ask for a proof and use the supplier’s own cutting and bleed template for a full wrap. The [older size guide](Box-size-guide.pdf) assumes the original 47 mm carrier.

## Original single-plate prototype

The original files below keep the simpler one-piece figures, flat badge mounts and lower hatch for a single FDM print. Use the Mk II files above for recessed badges and the split hull.

![CAD render showing all three figures with the Cold Wallet](renders/kit.png)

**First printable prototype** · [PrusaSlicer project](Genesis-MK3S.3mf) · [Illustrated assembly and painting guide](Model-guide.pdf) · [Individual STLs](stl/)

Sergeant Hal, Vault and Relay recover the Genesis Block in the Cold Wallet, a compact tracked carrier. This first set has 11 parts and fits on a single Original Prusa MK3S+ plate. The renders show the intended paint scheme. The print project uses a single PLA filament. The kit has been checked digitally and has yet to be printed and assembled.

### Print the original kit

Open the 3MF **as a project** in PrusaSlicer. Keep the supplied orientations at 100%. Confirm the printer and material before slicing. The plate is grouped to preserve the layout. Use the separate STLs for individual tests.

| Print | Normal mode estimate | PLA |
|---|---:|---:|
| [Whole kit](Genesis-MK3S.3mf) | 11 h 12 min | 106 g |
| [Carrier and tray](stl/Carrier-plate.stl) | 8 h 41 min | 89 g |
| [Earlier emblem test](print-test/Bitcoin-relief.stl) | 7 min | 1 g |

These estimates use PrusaSlicer 2.9.4, a 0.4 mm nozzle, 0.20 mm first layer, 0.15 mm subsequent layers, two perimeters, 10% infill and no generated supports. The full slice spans X 5.81–222.19 mm and Y 5.81–194.19 mm at extrusion centre lines, including the skirt. The printer's purge line is separate.

**Try [Vault](stl/Marine-Vault.stl) first.** Inspect the shoulder symbols, visor, underarms and the bridge between the thighs. Some relief is close to a single extrusion wide. Try a light coat of primer before committing to all three. Watch the intake and rear vent bridges on the hull. If necessary, use small painted support regions where the trial shows sagging.

### Edit the original kit in SolidCraft

The five SolidCraft 0.61 documents contain editable sketches and solid features. They include caches so they open more quickly. The coloured views here use Blender materials.

| Model | Size in mm | Notes |
|---|---|---|
| [Cold Wallet](Cold-Wallet.sc) · [STEP](Cold-Wallet.step) | 104 × 71.9 × 47 | Seven solids. The Wall parameter controls side thickness. EmblemRise sets the height of the raised Bitcoin relief. |
| [Vault](Vault.sc) | 41 tall | Dark helmet, left position |
| [Sergeant Hal](Hal.sc) | 41.28 tall | Ivory helmet, mantle and raised boot |
| [Relay](Relay.sc) | 41 tall | Orange helmet and pack extension |
| [Squad tray](Squad-Tray.sc) | 126 × 46 × 4 | BaseDiameter, RadialPlay and Floor control the three seats. |

![Exploded seven-piece carrier](renders/exploded.png)

Dry-fit the flat track backs against the hull sides with the vents towards the rear. Stand the tracks on a level surface and shim the hull 6 mm above it. Centre the prow on the slope, with the lights at the bottom. Align the roof's stripe with the prow. Test the badge positions between the hinges before gluing. Keep the mating faces free of paint.

![Three one-piece figures lifting off their display tray](renders/lift.png)

The 32 mm bases sit in 32.8 mm diameter seats on 42 mm centres. Each marine prints upright as a single piece. The [exploded armour view](renders/cutaway.png) separates Hal's design features to show where to apply each colour. The tray is a separate display stand.

### Original packaging studies

[Box mock-up](compact-box.png) · [Flat lid artwork](packaging/compact.png) · [Medium cardboard box artwork](Satoshi-Marines-Medium.png) · [Size comparison](Box-size-guide.pdf)

The concept artwork predates the models. Use the CAD renders above for actual proportions and poses. The medium artwork is for a 235 × 170 mm lid. Verify the supplier's printable area and internal depth before ordering.

[Paper prototype](Operation-Genesis.pdf) prints on A4 at actual size. Pages 1–3 form the box. The last two pages show the early scale study and proposed layout. Use the 3MF for the current bed layout. Regenerate the paper template with `sh packaging/build.sh` using Node.js, rsvg-convert, Lato, DejaVu Serif and Noto Sans.

[CAD generation and verification](cad/README.md)
